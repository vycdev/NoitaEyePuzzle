#!/usr/bin/env python3
"""Artificial scores through serialized reduction, tables and report rebuild."""
import hashlib,json
from pathlib import Path
from controls import BASE,NAMES,configs,reduce
P=Path(__file__).resolve().parent/'generated'
def enc(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def digest(x):return hashlib.sha256(enc(x).encode()).hexdigest()
def fixtures():
 out=[]
 for i,n in enumerate(NAMES):
  for d in (-1,0,1):
   v=dict(zip(NAMES,[x+10 for x in BASE]));v[n]=BASE[i]+d;v.update(closure_status='EXACT',triangle_failures=0)
   out.append({'id':368000000+3*i+d+1,'kind':'artificial_score_not_physical','values':v})
 return out
def export(path,rows):path.write_text(''.join(enc({'row':r,'sha256':digest(r)})+'\n' for r in rows))
def reload(path,reference):
 out=[];seen=set();ref={q['id']:q for q in reference}
 for line in path.read_text().splitlines():
  obj=json.loads(line);q=obj['row'];i=q['id']
  if i in seen or i not in ref or digest(q)!=obj['sha256'] or q!=ref[i]:raise ValueError('corrupt row')
  seen.add(i);out.append(q)
 if seen!=set(ref):raise ValueError('missing')
 return out
def report(rows):
 out={}
 for name,t in configs():
  results=[reduce(q['values'],t) for q in rows]
  out[name]={'floor_hits':{n:sum(h[n] is True for h,j in results) for n in NAMES},'joint_hits':sum(j is True for h,j in results),'unknowns':sum(j is None for h,j in results)}
 return out
def main():
 ref=fixtures();f=P/'score_artificial.jsonl';clean=P/'score_artificial_clean.jsonl';export(f,ref);rows=reload(f,ref);r=report(rows);export(clean,json.loads(json.dumps(ref)));assert f.read_bytes()==clean.read_bytes() and report(reload(clean,ref))==r
 for i,n in enumerate(NAMES):
  for d in (-1,0,1):
   q=ref[3*i+d+1];h,j=reduce(q['values'],BASE);assert h[n]==(d>=0) and j==(d>=0)
  assert r[n+'_minus']['joint_hits']>=r['base']['joint_hits']>=r[n+'_plus']['joint_hits']
 x=json.loads(json.dumps(ref));x[0]['values']['passages']+=1;export(clean,x)
 try:reload(clean,ref)
 except ValueError:pass
 else:raise AssertionError('rehashed count accepted')
 (P/'score_artificial_report.json').write_text(enc(r)+'\n')
 print(enc({'artificial_only':True,'fixtures':len(ref),'configurations':len(r),'export_reload_report_clean_rebuild':True,'crossings_monotonic':True,'rehashed_count_rejected':True}))
if __name__=='__main__':main()
