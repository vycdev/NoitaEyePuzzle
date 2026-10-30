import pathlib,sys,json,hashlib,time
P=pathlib.Path(__file__).resolve().parent;BASE=P.parent;sys.path.insert(0,str(BASE));import anatomy672 as a
a.D=P;a.G=P/'generated'
import endpoint672

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def run():
 a.stamp('final_comparison_start');t=time.monotonic();paths=['all_intervals.jsonl','qualifying_intervals.json','traces.json','pilot_regenerated.jsonl','event_regenerated.jsonl'];checks=[]
 for name in paths:
  old=BASE/'generated'/name;new=P/'generated'/name;h1=sha(old);h2=sha(new);checks.append({'file':name,'first_bytes':old.stat().st_size,'repeat_bytes':new.stat().st_size,'sha256':h2,'identical':h1==h2 and old.stat().st_size==new.stat().st_size});assert checks[-1]['identical']
 endpoint672.run();assert json.loads((P/'ENDPOINTS.json').read_text())==json.loads((BASE/'ENDPOINTS.json').read_text());res={'status':'PASS','files':checks,'endpoint_state_checks':15,'endpoint_equal_to_first_run':True,'seconds':time.monotonic()-t};a.save(P/'COMPARISON.json',res);a.stamp('final_comparison_end',status='PASS');print(json.dumps(res))
if __name__=='__main__':run()
