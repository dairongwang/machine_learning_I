"""Interpret a data-only scalar function in blocks. No row reductions or state."""
import base64
import json
import numpy as np
from scipy.special import expit
from scipy.spatial.distance import cdist
from pathlib import Path

LIMIT=32*1024**2
UNARY=dict(exp=np.exp,log=np.log,tanh=np.tanh,sigmoid=expit,abs=np.abs,
           sqrt=np.sqrt,sin=np.sin,cos=np.cos,relu=lambda x:np.maximum(x,0))
BINARY=dict(add=np.add,sub=np.subtract,mul=np.multiply,div=np.divide,
            pow=np.power,min=np.minimum,max=np.maximum,gt=np.greater)

def check(ok):
    if not ok:raise ValueError("invalid pointwise program")

def unpack(payload,rank):
    shape,txt=payload
    check(type(shape)==list and len(shape)==rank and
          all(type(v)==int and 1<=v<=4096 for v in shape))
    check(type(txt)==str)
    v=np.frombuffer(base64.b64decode(txt,validate=True),dtype='<f8').reshape(shape)
    check(np.isfinite(v).all())
    return v

class Graph:
    def __init__(self,path):
        check(Path(path).stat().st_size<=LIMIT)
        nodes,self.out=json.loads(Path(path).read_text('utf8'))
        check(type(nodes)==list and len(nodes)<=16384)
        self.steps=[]
        widths=[3]
        refs=0
        for op,idx,arg in nodes:
            check(type(op)==str and type(idx)==list and
                  all(type(i)==int and 0<=i<len(widths) for i in idx))
            refs+=len(idx)
            check(refs<=65536)
            w=[widths[i] for i in idx]
            if op=='const':
                check(not idx)
                arg=unpack(arg,1)
                size=arg.size
            elif op in UNARY:
                check(len(w)==1 and arg is None)
                size=w[0]
            elif op in BINARY:
                check(len(w)==2 and (w[0]==w[1] or min(w)==1) and arg is None)
                size=max(w)
            elif op=='cat':
                check(w and arg is None)
                size=sum(w)
            elif op=='select':
                check(len(w)==1 and type(arg)==list and
                      all(type(j)==int and 0<=j<w[0] for j in arg))
                size=len(arg)
            elif op=='dense':
                W,b=unpack(arg[0],2),unpack(arg[1],1)
                check(len(arg)==2 and w==[W.shape[0]] and b.size in (1,W.shape[1]))
                size=W.shape[1]
                arg=W,b
            elif op=='rbf':
                C,s=unpack(arg[0],2),arg[1]
                check(len(arg)==2 and w==[C.shape[1]] and type(s) in (float,int) and np.isfinite(s) and s>0)
                size=C.shape[0]
                arg=C,s
            else:
                raise ValueError("unknown operation")
            check(1<=size<=4096)
            self.steps.append((op,idx,arg))
            widths.append(size)
        check(sum(widths)<=131072 and type(self.out)==int and 0<=self.out<len(widths)
              and widths[self.out] in (1,10))
        self.block=min(4096,16777216//sum(widths))
    def block_eval(self,x):
        val=[x]
        for op,idx,arg in self.steps:
            a=[val[j] for j in idx]
            if op=='const':out=np.broadcast_to(arg,(len(x),len(arg)))
            elif op in UNARY:out=UNARY[op](a[0])
            elif op in BINARY:out=BINARY[op](*a)
            elif op=='cat':out=np.concatenate(a,axis=1)
            elif op=='select':out=a[0][:,arg]
            elif op=='dense':out=a[0]@arg[0]+arg[1]
            elif op=='rbf':out=np.exp(-cdist(a[0],arg[0],'sqeuclidean')/(2*arg[1]**2))
            out=np.asarray(out,dtype=np.float64)
            check(np.isfinite(out).all())
            val.append(out)
        return val[self.out].copy()
    def __call__(self,x):
        with np.errstate(all='ignore'):
            result=np.concatenate([self.block_eval(x[k:k+self.block]) for k in range(0,len(x),self.block)])
        return np.broadcast_to(result,(len(x),10))

def measure(y,p):
    with np.errstate(all='ignore'):
        r=1-((p-y[:,None])**2).sum(axis=0)/((y-y.mean())**2).sum()
    check(np.isfinite(r).all())
    return r

def score(r):
    check(np.isfinite(r).all())
    return round(max(0.,float(np.median(r))*100),4)
