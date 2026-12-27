import sys
from pathlib import Path
import numpy as np
from pointwise import Program
q=Program(sys.argv[1])
w=np.load(Path(__file__).with_name('fit.npy'))
q.write(q.x.dense(w[:3,None],w[3]),sys.argv[2])
