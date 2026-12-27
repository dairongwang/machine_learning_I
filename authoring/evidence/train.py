"""One instantaneous model, fitted using only Bird 1 trial 1."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='1'
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
from scipy.linalg import solve

def fit(x,y,seed,mode='coupled',ridge=.1):
    # A shorter stride period changes velocity at the same fascicle excursion.
    # The active contribution scales less than excitation. Treat the baseline separately.
    rng=np.random.default_rng(seed)
    u=x[::30].copy()
    g=y[::30].copy()
    factor=rng.uniform(1,np.sqrt(4.5/1.8),len(u))
    high=u.copy()
    if mode!='activation-only':
        high[:,1]*=factor
    if mode!='velocity-only':
        high[:,2]*=factor
    if mode=='strain':
        high[:,0]-=.1*(factor-1)*np.minimum(u[:,2]/.6,1.)
    exponent={'proportional':1.,'constant':0.}.get(mode,.5)
    yp=.01+(g-.01)*factor**exponent
    if mode=='none':high=u;yp=g
    design=(np.concatenate([u,high])-[1,0,0])/[.14,2,.35]
    Y=np.r_[g,yp]
    centers=KMeans(160,n_init=1,random_state=seed).fit(design).cluster_centers_
    width=.6
    B=np.exp(-cdist(design,centers,'sqeuclidean')/(2*width**2))
    w=solve(B.T@B+ridge*np.eye(len(centers)),B.T@(Y-.01),assume_a='pos')
    return dict(centers=centers,width=width,w=w)

def predict(x,d):
    z=(x-[1,0,0])/[.14,2,.35]
    B=np.exp(-cdist(z,d['centers'],'sqeuclidean')/(2*d['width']**2))
    return .01+B@d['w']

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('data',type=Path)
    p.add_argument('dest',type=Path)
    p.add_argument('--start',type=int,default=10)
    args=p.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    data=np.load(args.data/'train.npz')
    for j in range(10):
        d=fit(data['x'],data['y'],args.start+j)
        np.savez(args.dest/f'fit{j}.npz',**d)
