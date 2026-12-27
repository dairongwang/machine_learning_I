"""Conventional public validation search and export with new fitting seeds."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
from sklearn.neural_network import MLPRegressor
from sklearn.exceptions import ConvergenceWarning
from pathlib import Path
from itertools import product
import json,sys,warnings
warnings.filterwarnings('ignore',category=ConvergenceWarning)
data,dest=map(Path,sys.argv[1:])
dest.mkdir(exist_ok=True,parents=True)
x,y=(np.load(data/'train.npz')[k] for k in ('x','y'))
mu,sd=x.mean(0),x.std(0)
offset,scale=y.mean(),y.std()
X=(x[::20]-mu)/sd
Y=(y[::20]-offset)/scale
d=np.load(data/'dev.npz')
D=(d['x']-mu)/sd
V=(d['y']-offset)/scale
def fit(cfg,seed):
    layers,act,reg=cfg
    return MLPRegressor(hidden_layer_sizes=layers,activation=act,solver='lbfgs',
                        max_iter=220,alpha=reg,random_state=seed).fit(X,Y)
def dev_score(m):
    return 100*(1-((m.predict(D)-V)**2).sum()/((V-V.mean())**2).sum())
grid=list(product([(32,),(48,24)],['relu','tanh'],[.01,1.]))
scores=np.array([[dev_score(fit(c,i)) for i in (0,1,2)] for c in grid])
best=int(np.argmax(np.median(scores,axis=1)))
cfg=grid[best]
print(json.dumps(dict(grid=grid,dev_seeds=[0,1,2],dev_scores=scores.round(4).tolist(),
                 selected=cfg,final_seeds=list(range(100,110))),indent=2),flush=True)
out=dict(mu=mu,sd=sd,offset=offset,scale=scale,act=cfg[1],depth=len(cfg[0])+1)
for i in range(10):
    m=fit(cfg,i+100)
    for j,(W,b) in enumerate(zip(m.coefs_,m.intercepts_)):
        out[f'w{i}_{j}']=W
        out[f'b{i}_{j}']=b
np.savez(dest/'model.npz',**out)
