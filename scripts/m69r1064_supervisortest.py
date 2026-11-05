"""Exercise the actual frozen run/owned trace with a fake Engine only."""
from m69r1064_audit import *
import ast
import time
import types

def nested(path,parent,name):
    tree=ast.parse(path.read_text())
    outer=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==parent)
    return next(n for n in outer.body if isinstance(n,ast.FunctionDef) and n.name==name)

def main():
    runfile=ROOT/'scripts/m69r1064_longrun.py'
    tracefile=ROOT/'scripts/m69r1064_launch.py'
    run=nested(runfile,'main','run')
    trace=nested(tracefile,'main','trace')
    source=runfile.read_text().splitlines()
    while_line=next(i for i,s in enumerate(source,1) if 'while lo<hi' in s)
    final_line=next(i for i,s in enumerate(source,1) if "complete=sum(r['seed_count']" in s)
    root=G/'supervisor_fake_tests'
    assert not root.exists()
    root.mkdir()
    rows=[]
    for mode in ['empty','eye_key','null_key']:
        class Fake:
            calls=0
            def sweep(self,j,ct,lo,hi,seconds):
                self.calls+=1
                end=min(hi,lo+3)
                return dict(begin=lo,end=end,seed_count=end-lo,
                    hits=[] if mode=='empty' else [lo],seconds=0.,
                    requested_end=hi,complete=end==hi,depth_histogram={'0':end-lo})
        e=Fake()
        out=root/mode
        out.mkdir()
        def seal_nulls():
            raise RuntimeError('NULL_KEY')
        namespace=dict(time=time,e=e,q={'j':1},deadline=time.monotonic()+60,
            outdir=out,write=write,digest=digest,sys=sys,
            L=types.SimpleNamespace(__file__=str(runfile),main=lambda:None),
            sealed=True,barrier_line=-1,while_line=while_line,final_line=final_line,
            seal_nulls=seal_nulls)
        exec(compile(ast.Module(body=[run],type_ignores=[]),str(runfile),'exec'),namespace)
        exec(compile(ast.Module(body=[trace],type_ignores=[]),str(tracefile),'exec'),namespace)
        sys.settrace(namespace['trace'])
        result=None
        caught=False
        try:
            result=namespace['run']([[0]],[[10,20]],'null0' if mode=='null_key' else 'eye')
        except RuntimeError as exc:
            assert mode=='null_key' and str(exc)=='NULL_KEY'
            caught=True
        finally:
            sys.settrace(None)
        if mode=='empty':
            assert e.calls==4 and result['complete'] and not result['hits']
        elif mode=='eye_key':
            assert e.calls==1 and result['hits']==[10] and result['rows'][-1]['end']==13
            assert not result['complete']
        else:
            assert caught and e.calls==1 and read(out/'null0.json')['hits']==[10]
        rows.append(dict(test=mode,passed=True,fake_calls=e.calls))
    write(R/'SUPERVISOR_CONTROLS1064.json',dict(status='PASS',tests=rows,
        native_calls=0,actual_eye_reads=0,actual_frozen_run_body=True,actual_owned_trace=True,
        first_key_chunk_stops=True,null_key_stops=True,
        frozen_copy_sha256=sha(runfile),supervisor_sha256=sha(tracefile)))

if __name__=='__main__':
    main()
