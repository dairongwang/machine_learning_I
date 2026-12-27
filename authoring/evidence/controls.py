"""Direct numerical controls. Run from task root. No trial features beyond the current triple."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='1'
import json,sys,warnings
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from scipy.optimize import least_squares
from sklearn.ensemble import ExtraTreesRegressor,HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.exceptions import ConvergenceWarning
from sklearn.preprocessing import PolynomialFeatures,StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge
from train import fit,predict
warnings.filterwarnings('ignore',category=ConvergenceWarning)
folder=Path('environment/data')
def load(file):
    with np.load(file) as a:
        return a['x'],a['y']
X,Y=load(folder/'train.npz')
D,V=load(folder/'dev.npz')
x,y=X[::20],Y[::20]
def hill(u,p):
    l,v,a=u.T
    vmax,A,g,w,k,sl=p
    c=vmax*A*(g-1)/(1+A)
    s,e=np.maximum(-v,0),np.maximum(v,0)
    fv=np.where(v<0,(vmax-s)/(vmax+s/A),(g*e+c)/(e+c))
    return np.maximum(0,l-sl)**2*k+a*np.exp(-((l-1)/w)**2)*fv
def model(key,seed):
    if key=='zero':return lambda t:np.zeros(len(t))
    if key=='mean':return lambda t:np.full(len(t),Y.mean())
    if key=='published-hill':
        p=np.load('authoring/provenance/hill.npy')
        p[4]*=.017**2
        return lambda t:hill(t,p)
    if key=='tuned-hill':
        lo=np.array([3,.1,1.1,.1,.1,.8])
        hi=np.array([20,.6,2,.8,3,1.5])
        p=least_squares(lambda params:hill(x,params)-y,np.random.default_rng(seed).uniform(lo,hi),
                        bounds=(lo,hi),max_nfev=300).x
        return lambda t:hill(t,p)
    if key=='emg':return lambda t:.01+.12*t[:,2]
    if key.startswith('scale:'):
        d=fit(X,Y,seed,key.split(':')[1])
        return lambda t:predict(t,d)
    if key=='mlp':
        m=make_pipeline(StandardScaler(),MLPRegressor(hidden_layer_sizes=(40,20),solver='lbfgs',
                       alpha=.1,random_state=seed,max_iter=180))
    if key=='extra':m=ExtraTreesRegressor(n_estimators=90,min_samples_leaf=6,max_features=.75,random_state=seed)
    if key=='boost':m=HistGradientBoostingRegressor(max_iter=90,l2_regularization=2,random_state=seed)
    if key=='cubic':m=make_pipeline(StandardScaler(),PolynomialFeatures(3),Ridge(10))
    m.fit(x,y*30)
    return lambda t:m.predict(t)/30

def one(key,seed):
    f=model(key,seed)
    def metric(u,v):
        p=np.concatenate([f(a) for a in np.array_split(u,12)])
        assert p.shape==v.shape and np.isfinite(p).all()
        return float(100*(1-np.sum((p-v)**2)/np.sum((v-v.mean())**2)))
    public=[metric(X,Y),metric(D,V)]
    held=[metric(*load(f'tests/trials/{i}.npz')) for i in range(1,13)]
    return [*public,*held]

if __name__=='__main__':
    import concurrent.futures as cf
    methods=['zero','mean','emg','published-hill','tuned-hill','cubic','mlp','boost','extra',
             'scale:none','scale:coupled','scale:proportional','scale:constant',
             'scale:strain','scale:activation-only','scale:velocity-only']
    summary={}
    with cf.ProcessPoolExecutor(max_workers=4) as pool:
        for key in methods:
            start=10 if 'scale:' in key else 0
            n=1 if key in ['zero','mean','published-hill','emg','cubic','boost'] else (3 if key=='extra' or key.startswith('scale:') else 10)
            a=np.array(list(pool.map(one,[key]*n,range(start,start+n))))
            summary[key]=dict(first_seed=start,train=round(float(np.median(a[:,0])),4),
               dev=round(float(np.median(a[:,1])),4),held=round(float(np.median(a[:,2:])),4),
               by_fit=np.round(np.median(a[:,2:],axis=1),4).tolist(),
               dev_by_fit=np.round(a[:,1],4).tolist())
            print(key,summary[key]['dev'],summary[key]['held'],flush=True)
            Path('authoring/evidence/controls.json').write_text(json.dumps(summary,indent=2)+'\n')
