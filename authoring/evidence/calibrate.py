"""Rebuild the reference matrix, quantify stochastic spread, check the strict boundary."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[k]='1'
from pathlib import Path
import json,subprocess as sp,sys,tempfile,hashlib
import numpy as np
root=Path.cwd()
sys.path.insert(0,str(root/'tests/lib'))
from engine import Graph,measure,score
def export(pipeline,out):
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(root/'environment/lib'))
    sp.run(['bash',pipeline+'/predict.sh','environment/input.json',str(out)],env=env,check=True,timeout=180)
    return Graph(out)
def digest(a):return hashlib.sha256(a.tobytes()).hexdigest()
def assess(model,name):
    with np.load(name) as data:
        y=data['y']
        p=model(data['x'])
        return measure(y,p),digest(p)
def spread(m,seed):
    # Keep the full set of trials for each sampled refit.
    idx=np.random.default_rng(seed).integers(0,10,(10000,10))
    return np.std(np.median(m.T[idx],axis=(1,2)),ddof=1)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'function.json'
        result={}
        for label,src in [('reference','solution/reference'),('custom','authoring/evidence/custom')]:
            dev=[]
            for i in range(2):
                g=export(src,path)
                values,sha=assess(g,'environment/data/dev.npz')
                dev.append(dict(score=score(values),prediction_sha256=sha))
            assert dev[0]==dev[1]
            r=np.array([assess(g,f'tests/trials/{i}.npz')[0] for i in range(1,13)])
            result[label]=dict(dev=dev,score=score(r),trial_by_fit_points=np.round(100*r,4).tolist(),
                             per_fit=np.round(100*np.median(r,axis=0),4).tolist())
            if label=='reference':
                err=spread(100*r,2025)
                tol=round(max(.5,float(err)),4)
                assert tol==1.0548 and abs(score(r)-76)<=tol
                result['calibration']=dict(seed=2025,replicates=10000,tolerance=tol,
                      repeat_seeds_0_to_9=[round(float(spread(100*r,s)),4) for s in range(10)])
            else:assert score(r)>77.0548
        result['boundary']=[]
        y=np.array([-1.,1.])
        for expected,passed in [(77.0548,False),(77.0549,True)]:
            z=y[:,None]*(1-np.sqrt(1-expected/100))
            value=score(measure(y,np.tile(z,(1,10))))
            assert value==expected and (value>77.0548)==passed
            result['boundary'].append(dict(score=value,strict_beat=passed))
        Path('authoring/evidence/calibration.json').write_text(json.dumps(result,indent=2)+'\n')
