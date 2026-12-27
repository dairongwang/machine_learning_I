from pathlib import Path
import sys
import numpy as np
from pointwise import Program
q=Program(sys.argv[1])
d=np.load(Path(__file__).with_name('model.npz'))
u=(q.x-d['mu'])/d['sd']
outputs=[]
for i in range(10):
    z=u
    for j in range(int(d['depth'])):
        z=z.dense(d[f'w{i}_{j}'],d[f'b{i}_{j}'])
        if j+1<int(d['depth']):
            z=z.fn(str(d['act']))
    outputs.append(z*float(d['scale'])+float(d['offset']))
q.write(q.cat(*outputs),sys.argv[2])
