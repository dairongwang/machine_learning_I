"""Recreate the three data partitions and released parameters into a fresh directory.
Arguments are the two original Zenodo ZIPs followed by a fresh destination.
Requires the numerical packages in the task and xlrd==2.0.2.
"""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import hashlib,sys,struct
from scipy.io import loadmat
from scipy import signal
import numpy as np
import xlrd

raw,models,root=map(Path,sys.argv[1:])
with raw.open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='401e4ce23998c120c548f955a535c44d1c8ef94db8a1a555087e3e9be3889151'
root.mkdir(parents=True,exist_ok=False)
public=root/'environment/data'
private=root/'tests/trials'
params=root/'solution/reference'
for path in [public,private,params,root/'authoring/provenance']:
    path.mkdir(parents=True)
z=ZipFile(raw)
base='Guinnea Fowls Share/'
sheet=xlrd.open_workbook(file_contents=z.read(base+'MuscleMorphologyData.xls')).sheet_by_index(0)

def channels(path):
    d=loadmat(BytesIO(z.read(path)),simplify_cells=True)['data']
    t=d['time']-d['time'][0]
    dt=np.mean(np.diff(t))
    def filt(x,f,k='low'):
        return signal.filtfilt(*signal.butter(3,f,btype=k,fs=1/dt),x,padlen=9)
    a=filt(abs(filt(d['mV_EMG'][:,0],30,'high')),6).clip(min=0)
    return d['muscleLength_FL'][:,0],filt(d['velocity_FL'][:,0],6),a,d['tendonForceN'][:,0],dt

for bird,row in [('Bl3',6)]:
    assert sheet.cell_value(row,1)==bird.upper()
    pcsa=sheet.cell_value(row,7)
    files=sorted(p for p in z.namelist() if p.startswith(base+bird+'/') and p.endswith('.mat'))
    assert len(files)==13
    peaks=[]
    for name in files:
        if '4p5' in name:
            a=channels(name)[2]
            peaks.append(a[signal.find_peaks(a,height=.1)[0]].mean())
    norm=np.mean(peaks)
    for i,name in enumerate(files,1):
        assert f'_r{i:02d}_' in name
        l,v,a,tension,dt=channels(name)
        delay=int(.0236/dt)
        x=np.column_stack((l,v,np.r_[np.zeros(delay),a[:-delay]]/norm))
        y=tension/(.2879*pcsa)
        assert np.isfinite(x).all() and np.isfinite(y).all()
        if i==1:
            n=round(.8*len(y))
            np.savez(public/'train.npz',x=x[:n],y=y[:n],dt=dt)
            np.savez(public/'dev.npz',x=x[n:],y=y[n:],dt=dt)
        else:np.savez(private/f'{i-1}.npz',x=x,y=y,dt=dt)

z=ZipFile(models)
def member(name,expected):
    b=z.read('NetworksAndParameterFiles/'+name)
    assert hashlib.sha256(b).hexdigest()==expected
    return loadmat(BytesIO(b),simplify_cells=True)
hill=member('optresult_05062025_Bl3d2_r01_baselineHillModel.mat',
            'f7bbe99544587347db4b21a5b38ff461a379861be9e0fd9320de8c11b9f5657e')
np.save(root/'authoring/provenance/hill.npy',hill['optvar']['Position'])
d=member('network_r01_15_05_2025.mat','6ba03682e7eb7b13bd647b3e9e49f6ae7e8f49580448b371670359b0e9108347')
# MAT v5 object workspace. Cell indices refer only to the hash-verified release above.
doc=d['__function_workspace__'].tobytes()
k=192;off=[]
while k<len(doc)-8:
 t,n=struct.unpack_from('<II',doc,k)
 if t!=14:break
 off.append((k,k+8+n))
 k+=8+n
def get(i):
 a,b=off[i]
 return list(loadmat(BytesIO(b' '*124+b'\x00\x01IM'+doc[a:b]),simplify_cells=True).values())[-1].ravel()
out={}
for item in ['data_mean','data_std']:
 out[item]=np.array([d['NN'][item][j] for j in ('lce','vce','EMG','force')])
for j,i in enumerate((691,1044,1397,1747,2097,2450,2716,3069,3419,3772)):
 field=str(j)+'_'
 out[field+'act']=''.join(get(i+2))
 out[field+'count']=len(get(i))
 if get(i+10).item()==1:
  out[field+'loc']=get(i+11)
  out[field+'scale']=get(i+12)
 else:
  out[field+'loc']=np.zeros(3)
  out[field+'scale']=np.ones(3)
 for h,(w,b) in enumerate(zip(get(i),get(i+1))):
  out[field+'W'+str(h)]=np.atleast_2d(w)
  out[field+'b'+str(h)]=np.atleast_1d(b)
np.savez(params/'weights.npz',**out)
