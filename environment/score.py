import sys
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'lib'))
from engine import Graph,measure,score
g=Graph(sys.argv[1])
for split in ['train','dev']:
    d=np.load(base/'data'/(split+'.npz'))
    r=measure(d['y'],g(d['x']))
    print(split,'score',format(score(r),'.4f'),'R2',round(float(np.median(r)),4))
