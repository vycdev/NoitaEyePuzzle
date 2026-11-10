"""Use unchanged1249reproduce main with only its output directory redirected."""
from rx1254_replay import *
import ast,types

def main():
 clock('literal1249_reproduce');src=ROOT/'scripts/tw1249_reproduce.py';expected=next(x for x in read(R/'PINS1254.json')['pins'] if x['path']=='scripts/tw1249_reproduce.py');assert pin(src)==expected;node=next(x for x in ast.parse(src.read_text()).body if isinstance(x,ast.FunctionDef) and x.name=='main');outdir=G/'literal_reproduce1249';outdir.mkdir(exist_ok=True);ns=dict(globals(),R=ROOT/'results/tcwall_1249_20261110',G=outdir,sys=types.SimpleNamespace(argv=['reproduce1249']),dump=lambda n,x:write(outdir/(n+'.json'),x));old=model.corpus;model.corpus=original_corpus
 try:exec(compile(ast.Module(body=[node],type_ignores=[]),str(src),'exec'),ns);ns['main']()
 finally:model.corpus=old
 result=read(outdir/'PACKET_REPLAY1249.json');assert result['status']=='PASS';dump('LITERAL_REPRODUCE1254',dict(utc=utc(),status='PASS',source=pin(src),function_sha256=sha(ast.get_source_segment(src.read_text(),node).encode()),unchanged_function=True,packets=len(result['rows']),receipt=pin(outdir/'PACKET_REPLAY1249.json'),adapter='Only output G/dump redirected and exact pinned1249 corpus callback restored; no source fetch, solver call or historical answer file read.'))
if __name__=='__main__':main()
