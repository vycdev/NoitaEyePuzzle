#!/Users/vycdev/eyeloop/venv/bin/python
import resource,subprocess,sys,pathlib,json,hashlib
p=pathlib.Path(__file__).resolve().parent;g=p/'generated';m=g/'memory_replay2';m.mkdir(exist_ok=False)
def run(args,out):
 with out.open('wb') as f:subprocess.run(args,stdout=f,check=True)
 return resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
high=run([str(g/'count494b'),'5','3',str(m/'K5_3')],m/'count.json')
assert (m/'K5_3.tsv').read_bytes()==(g/'K5_3.tsv').read_bytes()
high=max(high,run([sys.executable,str(p/'route494b.py'),'report',str(g)],m/'report.json'))
assert (m/'report.json').read_bytes()==(g/'report.json').read_bytes()
print(json.dumps({'rlimit_attempt':'unavailable in child on this macOS environment; peak RSS measured instead','max_child_rss_bytes':high,'count_and_report_replay_match':True}))
