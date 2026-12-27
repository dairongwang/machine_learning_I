"""A small array builder for functions of a single three-channel observation."""
import base64
import json
import numpy as np

def pack(a):
    a=np.ascontiguousarray(a,dtype='<f8')
    if not np.isfinite(a).all():
        raise ValueError("nonfinite constant")
    return [list(a.shape),base64.b64encode(a.tobytes()).decode('ascii')]

class Signal:
    def __init__(self,program,index):
        self.program,self.index=program,index
    def _binary(self,op,rhs):
        q=self.program
        return q.emit(op,[self.index,q.cast(rhs).index])
    def __add__(self,b):return self._binary('add',b)
    def __sub__(self,b):return self._binary('sub',b)
    def __mul__(self,b):return self._binary('mul',b)
    def __truediv__(self,b):return self._binary('div',b)
    def __neg__(self):return self*(-1)
    __radd__=__add__
    __rmul__=__mul__
    def __rsub__(self,b):return self.program.cast(b)-self
    def __rtruediv__(self,b):return self.program.cast(b)/self
    def low(self,b):return self._binary('min',b)
    def high(self,b):return self._binary('max',b)
    def greater(self,b):return self._binary('gt',b)
    def __pow__(self,b):return self._binary('pow',b)
    def fn(self,op):return self.program.emit(op,[self.index])
    def col(self,*columns):return self.program.emit('select',[self.index],list(columns))
    def dense(self,W,b=0):
        """Linear map x @ W + b, with W of shape (n_in,n_out)."""
        return self.program.emit('dense',[self.index],[pack(W),pack(np.atleast_1d(b))])
    def rbf(self,centers,width):
        """One Gaussian per row of centers, width is a scalar standard deviation."""
        return self.program.emit('rbf',[self.index],[pack(centers),float(width)])

class Program:
    def __init__(self,path):
        with open(path) as f:
            assert json.load(f)=={"inputs":["length","velocity","activation"]}
        self.nodes=[]
        self.x=Signal(self,0)
    def emit(self,op,refs,arg=None):
        self.nodes.append([op,refs,arg])
        return Signal(self,len(self.nodes))
    def cast(self,a):
        if isinstance(a,Signal):
            if a.program is not self:raise ValueError("different programs")
            return a
        return self.emit('const',[],pack(np.atleast_1d(a)))
    def cat(self,*signals):
        return self.emit('cat',[self.cast(a).index for a in signals])
    def write(self,y,path):
        with open(path,'w') as f:
            json.dump([self.nodes,self.cast(y).index],f,separators=(',',':'),allow_nan=False)
