from pathlib import Path
import numpy as np
import sys
from pointwise import Program
q=Program(sys.argv[1])
with np.load(Path(__file__).with_name('weights.npz'),allow_pickle=False) as f:
    d=dict(f)
u,s=d['data_mean'],d['data_std']
x=(q.x-[u[0],u[1],0])/[s[0],s[1],1]
outputs=[]
for i in range(10):
    k=str(i)+'_'
    z=(x-d[k+'loc'])/d[k+'scale']
    depth=int(d[k+'count'])
    for j in range(depth):
        z=z.dense(d[k+'W'+str(j)].T,d[k+'b'+str(j)])
        if j<depth-1:
            z=z.fn(str(d[k+'act']))
    outputs.append(z*s[3]+u[3])
q.write(q.cat(*outputs),sys.argv[2])
