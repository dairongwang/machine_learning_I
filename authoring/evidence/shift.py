"""Post-fit diagnostic. Match on the three measured signals within a common caliper."""
import json
import numpy as np
from scipy.spatial import cKDTree
from pathlib import Path
train=np.load('environment/data/train.npz')
X=train['x']
y=train['y']
lo,hi=X.min(0),X.max(0)
s=X.std(0)
tree=cKDTree(X/s)
def report(path):
    z=np.load(path)
    x=z['x']
    # The spacing is fixed to keep neighboring measurements from dominating this diagnostic.
    d,i=tree.query(x[::40]/s)
    keep=d<.1
    r=z['y'][::40][keep]-y[i[keep]]
    return dict(n=len(x),outside_pct=round(float(100*np.any((x<lo)|(x>hi),1).mean()),4),
                matched=int(keep.sum()),median_absolute_difference=round(float(np.median(abs(r))),4),
                mean_difference=round(float(np.mean(r)),4))
result=dict(dev=report('environment/data/dev.npz'))
for k in range(1,13):
    result[f'r{k+1:02d}']=report(f'tests/trials/{k}.npz')
Path('authoring/evidence/shift.json').write_text(json.dumps(result,indent=2)+'\n')
