"""Inspect parameter identifiability across ten constrained Hill fits on public data."""
from controls import *
from scipy.signal import find_peaks
from scipy.optimize import least_squares
if __name__=='__main__':
    result={}
    facts=[]
    for i in range(10):
        lo=np.array([3,.1,1.1,.1,.1,.8])
        hi=np.array([20,.6,2,.8,3,1.5])
        opt=least_squares(lambda params:hill(x,params)-y,np.random.default_rng(i).uniform(lo,hi),
                          bounds=(lo,hi),max_nfev=300)
        check=lambda u,v:round(float(100*(1-np.sum((v-hill(u,opt.x))**2)/np.sum((v-v.mean())**2))),4)
        facts.append(dict(seed=i,params=opt.x.round(4).tolist(),train=check(X,Y),dev=check(D,V)))
    result['hill_starts']=facts
    print(result)
    Path('authoring/evidence/sensitivity.json').write_text(json.dumps(result,indent=2)+'\n')
