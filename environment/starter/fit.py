"""Fit a trainable, instantaneous force model. Run this file before predict.sh."""
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
d=np.load('/app/data/train.npz')
x,y=d['x'],d['y']
A=np.column_stack([x,np.ones(len(x))])
w=np.linalg.lstsq(A,y,rcond=None)[0]
np.save(D/'fit.npy',w)
