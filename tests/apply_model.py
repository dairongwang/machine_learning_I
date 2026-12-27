"""Trusted isolated numeric worker. It receives the validated file and inputs, no labels."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent/'lib'))
from engine import Graph
graph=Graph(sys.argv[1])
for name in sys.argv[2:]:
    x=np.load(name,allow_pickle=False)
    result=graph(x)
    sys.stdout.buffer.write(result.astype('<f8',copy=False).tobytes())
