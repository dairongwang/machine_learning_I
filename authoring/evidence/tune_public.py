"""Public-only regularization search. No arguments for private data or test scores."""
from train import fit,predict
import json
import numpy as np
from pathlib import Path
import sys
data=Path(sys.argv[1])
out=Path(sys.argv[2])
out.mkdir(exist_ok=True,parents=True)
dev=np.load(data/'dev.npz')
src=np.load(data/'train.npz')
def train(seed,alpha):
    return fit(src['x'],src['y'],seed,ridge=alpha)
def assess(d):
    y=dev['y']
    p=predict(dev['x'],d)
    return 100*(1-(np.sum((y-p)**2)/np.sum((y-y.mean())**2)))
grid=[.05,.1,.2]
values=[np.median([assess(train(s,alpha)) for s in range(50,53)]) for alpha in grid]
choice=grid[int(np.argmax(values))]
for s in range(60,70):
    np.savez(out/f'fit{s-60}.npz',**train(s,choice))
print(json.dumps(dict(tuning_seeds=[50,51,52],ridge=grid,median_dev=list(np.round(values,4)),
                      selected=choice,final_seeds=list(range(60,70))),indent=2))
