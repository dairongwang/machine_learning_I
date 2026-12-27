"""Only the controller reads labels. Submitted shell code never shares a process with it."""
import ctypes
import json
import os
from pathlib import Path
import signal
import stat
import subprocess as sp
import sys
import tempfile
import time
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'lib'))
from engine import LIMIT,measure,score
ENTRY=Path('/app/submission/pipeline/predict.sh')
REPORT=Path('/logs/verifier/reward-details.json')
TOOLS=Path('/opt/force')
USER=65534
DROP=['setpriv','--reuid=65534','--regid=65534','--clear-groups',
      '--no-new-privs','--bounding-set=-all']
ENV_PATH='/usr/local/bin:/usr/bin:/bin'
EXPORT=180
INFERENCE=900
READ="""
import os,sys,stat
fd=os.open(sys.argv[1],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_NOCTTY)
info=os.fstat(fd)
if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or not 0<info.st_size<=int(sys.argv[2]):
    raise ValueError('output file')
with os.fdopen(fd,'rb') as f:
    data=f.read(info.st_size+1)
if len(data)!=info.st_size:raise ValueError('size')
sys.stdout.buffer.write(data)
"""

def reap():
    end=time.monotonic()+8
    while True:
        try:pid,_=os.waitpid(-1,os.WNOHANG)
        except ChildProcessError:return
        if pid:continue
        if time.monotonic()>end:raise RuntimeError('cleanup')
        for p in Path('/proc').glob('[0-9]*/stat'):
            try:
                fields=p.read_bytes().rsplit(b')',1)[1].split()
                if int(fields[1])==os.getpid():
                    os.kill(int(p.parent.name),signal.SIGKILL)
            except (FileNotFoundError,PermissionError,ProcessLookupError):
                pass
        time.sleep(.01)

def run(command,wd,timeout,capture=False):
    env=dict(HOME=str(wd),TMPDIR=str(wd),PATH=ENV_PATH,PYTHONPATH=str(TOOLS/'lib'),
             PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',
             OPENBLAS_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
    try:
        with sp.Popen(DROP+command,stdin=sp.DEVNULL,stdout=sp.PIPE if capture else sp.DEVNULL,
                      stderr=sp.DEVNULL,cwd=wd,env=env,start_new_session=True) as p:
            try:out,_=p.communicate(timeout=timeout)
            except sp.TimeoutExpired:
                p.kill()
                raise
            if p.returncode:raise ValueError('command failed')
            return out
    finally:reap()

def checkpoint(base):
    for path in [ENTRY.parents[1],ENTRY.parent]:
        if not stat.S_ISDIR(path.lstat().st_mode):raise ValueError('invalid directory')
    info=ENTRY.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or not info.st_size:
        raise ValueError('invalid entry')
    work=base/'export'
    work.mkdir(mode=0o700)
    os.chown(work,USER,USER)
    path=work/'function.json'
    run(['bash',str(ENTRY),str(TOOLS/'input.json'),str(path)],work,EXPORT)
    b=run([sys.executable,'-I','-B','-S','-c',READ,str(path),str(LIMIT)],base,15,True)
    model=base/'fixed.json'
    model.write_bytes(b)
    model.chmod(0o444)
    return model

def evaluate():
    if ctypes.CDLL(None).prctl(36,1,0,0,0)!=0:raise RuntimeError('subreaper')
    with tempfile.TemporaryDirectory(prefix='force-') as td:
        base=Path(td)
        base.chmod(0o711)
        model=checkpoint(base)
        truth=[]
        sources=[]
        for i in range(1,13):
            with np.load(HERE/'trials'/f'{i}.npz',allow_pickle=False) as d:
                x,y=d['x'],d['y']
            if x.shape!=(len(y),3) or not np.isfinite(x).all() or not np.isfinite(y).all():
                raise RuntimeError('invalid trial')
            path=base/f'{i}.npy'
            np.save(path,x)
            path.chmod(0o444)
            truth.append(y)
            sources.append(str(path))
        buf=run([sys.executable,'-I','-B',str(TOOLS/'apply_model.py'),str(model),*sources],
                base,INFERENCE,True)
        data=np.frombuffer(buf,dtype='<f8').reshape(sum(map(len,truth)),10)
        if not np.isfinite(data).all():raise ValueError('invalid output')
        offset=0
        metrics=[]
        for y in truth:
            metrics.append(measure(y,data[offset:offset+len(y)]))
            offset+=len(y)
        r=np.array(metrics)
        raw=dict(median_r2=round(float(np.median(r)),4),trials=len(truth),samples=offset,
                 variant_median_points=np.round(100*np.median(r,axis=0),4).tolist())
        return dict(valid=True,score=score(r),raw=raw)

def main():
    try:
        value=evaluate()
        payload=json.dumps(value,allow_nan=False)
    except Exception as exc:
        payload=json.dumps(dict(valid=False,score=0,raw={'error':type(exc).__name__}))
    temp=REPORT.with_suffix('.tmp')
    temp.write_text(payload+'\n')
    temp.replace(REPORT)
    print(payload,flush=True)

if __name__=='__main__':main()
