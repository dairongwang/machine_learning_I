from pathlib import Path
import sys
import numpy as np
from pointwise import Program
q=Program(sys.argv[1])
z=(q.x-[1,0,0])/[.14,2,.35]
ys=[]
for j in range(10):
    with np.load(Path(__file__).with_name('fit%d.npz'%j)) as d:
        ys.append(.01+z.rbf(d['centers'],float(d['width'])).dense(d['w'][:,None]))
q.write(q.cat(*ys),sys.argv[2])
