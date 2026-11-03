#!/usr/bin/env python3
"""Future offline slot: frozen946 program and caps, owned output root only."""
import argparse,os,sys,runpy
from pathlib import Path

def offline_guards():
    if os.environ.get('NOITA_EYE957_OFFLINE_TEST')!='1':return
    import socket,urllib.request,builtins
    oldsocket=socket.socket;oldopen=builtins.open;oldpathopen=Path.open
    forbidden=Path(__file__).resolve().parents[1]/'results/a27_speed_20261102/generated'
    def deny(*args,**kwargs):raise RuntimeError('PYTHON_NETWORK_DISABLED')
    class OfflineSocket(oldsocket):
        def connect(self,address):
            if self.family in (socket.AF_INET,socket.AF_INET6):deny()
            return oldsocket.connect(self,address)
        def connect_ex(self,address):
            if self.family in (socket.AF_INET,socket.AF_INET6):deny()
            return oldsocket.connect_ex(self,address)
    socket.socket=OfflineSocket;socket.create_connection=deny;socket.getaddrinfo=deny;urllib.request.urlopen=deny
    def opened(path,*args,**kwargs):
        if isinstance(path,(str,bytes,os.PathLike)):
            assert not Path(os.fsdecode(path)).resolve().is_relative_to(forbidden.resolve()),'HISTORICAL_GENERATED_CACHE_FORBIDDEN'
        return oldopen(path,*args,**kwargs)
    def pathopened(path,*args,**kwargs):
        assert not path.resolve().is_relative_to(forbidden.resolve()),'HISTORICAL_GENERATED_CACHE_FORBIDDEN'
        return oldpathopen(path,*args,**kwargs)
    builtins.open=opened;Path.open=pathopened

def bind_worker():
    offline_guards()
    import a27_eye957_slotcommon as common
    sys.modules['a27_speed946_common']=common
    import a27_eye957_v3collect as adapter
    sys.modules['a27_speed946_v3collect']=adapter
    return common

def bootstrap(rule,base):
    from a27_eye957_slot import bootstrap as prepare
    offline_guards()
    common=prepare(rule,base)
    import a27_eye957_v3collect as adapter
    sys.modules['a27_speed946_v3collect']=adapter
    return common

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',required=True)
    p.add_argument('--rule',required=True,choices=['H2','T1','H3','B2'])
    p.add_argument('--mode',required=True,choices=['all','prepare','run','collect'])
    p.add_argument('--resume',action='store_true')
    p.add_argument('--workers',type=int,choices=[1,2],default=2)
    p.add_argument('--stop-after',type=float,default=0)
    a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    base=Path(a.root).resolve()
    assert base.is_relative_to((root/'results/a27_eye_run_957_20261103/generated').resolve())
    common=bootstrap(a.rule,base)
    sys.argv=['a27_speed946_longjob.py','--rule',a.rule,'--mode',a.mode,'--workers',str(a.workers),'--stop-after',str(a.stop_after)]+(['--resume']if a.resume else[])
    # Keep this owned entry filename for spawn; execute every frozen source byte unchanged.
    source=root/'scripts/a27_speed946_longjob.py'
    exec(compile(source.read_bytes(),str(source),'exec'),globals())

if __name__=='__main__':main()
elif __name__=='__mp_main__':
    bind_worker()
    source=Path(__file__).resolve().parents[1]/'scripts/a27_speed946_longjob.py'
    exec(compile(source.read_bytes(),str(source),'exec'),globals())
