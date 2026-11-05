"""Independent literal replay and receipt recount; never launches an Eye search."""
from bf1080_common import *
import numpy as np
def scalar_score(pt,table,a,order):
 offsets=[0]*(order+1);off=0
 for n in range(1,order+1):offsets[n]=off;off+=a**n
 score=0.
 for row in pt:
  for t in range(len(row)):
   n=min(order,t+1);ix=0
   for v in row[t-n+1:t+1]:ix=a*ix+v
   score+=float(table[offsets[n]+ix])
 return score
def literal(m,ct,solution,a,n,so):
 key=solution['key'];iv=solution['inverse'];assert sorted(iv)==list(range(n));k=n if m=='ROTATE7'else n-1;assert 0<=key[0]<k and 0<=key[1]<k and 0<=key[2]<n
 # Frozen literal list construction, independent of the optimized search's
 # inverse arithmetic and of its stored plaintext strings.
 rank=[[iv[y]for y in row]for row in ct];raw=literal_decode(m,key,rank,n=n,a=a);assert raw is not None;names=[iv.index(j)for j in range(n)];assert [[names[y]for y in row]for row in physical(m,key,raw,n=n)]==ct
 return [[so[x]for x in row]for row in raw]
def main():
 clock('stage6_recount_before');calls=[json.loads(line)for line in(G/'calls.jsonl').read_text().splitlines()];assert len(calls)==len({x['label']for x in calls});tables={};rows=[];characters=0;classes=0;hashcache={}
 for c in calls:
  for key in ['input','output','table','binary']:
   p=c[key];path=p['path']
   if path not in hashcache:hashcache[path]=sha(ROOT/path)
   assert hashcache[path]==p['sha256'],(c['label'],key)
  lines=(ROOT/c['input']['path']).read_text().splitlines();b=int(lines[0]);ct=[list(map(int,s.split()[1:]))for s in lines[1:b+1]];so=list(map(int,lines[b+1].split()));fixed=int(lines[b+2]);given=list(map(int,lines[b+3].split()))if fixed else None;out=read(ROOT/c['output']['path']);assert out['status']==c['status']and len(out['classes'])==c['classes']
  tablepath=c['table']['path']
  if tablepath not in tables:tables[tablepath]=np.memmap(ROOT/tablepath,dtype='<f8',mode='r')
  if out['status']=='EMPTY':assert not out['classes']and not out['frontier_nodes']and out['roots_complete']
  if out['status']=='CERTIFIED_TOPK':
   assert out['roots_complete']and out['classes']
   if out['frontier_nodes']:assert out['frontier_upper']<out['cutoff']
   if out.get('max_pruned_upper')is not None:assert out['cutoff']is not None and out['max_pruned_upper']<out['cutoff']
  if out.get('certificate')=='EXACT_PUBLIC_FRAMING_REJECT':assert list(map(len,ct))!=L or any(lcp(ct[i],ct[j])!=k for i,j,k in TREE)or[x==y for x,y in zip(ct[0][:49],ct[1][:49])]!=MASK
  else:
   k=c['n']if c['model']=='ROTATE7'else c['n']-1
   if out['status']in ['EMPTY','CERTIFIED_TOPK']:assert out['clock_visits']==k*k
  cores=set();keys=[]
  for z in out['classes']:
   assert z['core']not in cores;cores.add(z['core']);pt=literal(c['model'],ct,z['solution'],c['a'],c['n'],so);text=''.join(chr(97+x)for x in sum(pt,[]));assert text==z['text']and coreof(pt)==z['core'];val=scalar_score(pt,tables[tablepath],c['a'],c['order']);assert val==z['log_likelihood'],(c['label'],val,z['log_likelihood'])
   if given is not None:assert sum(pt,[])==given
   keys.append((-val,text,z['traversal_trace']));classes+=1;characters+=sum(map(len,pt))
  assert keys==sorted(keys);rows.append(dict(label=c['label'],status=c['status'],classes=len(cores),certificate_recounted=True,score_exact=True,all_reencrypted=True))
 families=[]
 if(G/'family_calls.jsonl').exists():
  for line in(G/'family_calls.jsonl').read_text().splitlines():
   c=json.loads(line);o=read(ROOT/c['output']['path']);assert sha(ROOT/c['input']['path'])==c['input']['sha256']and sha(ROOT/c['output']['path'])==c['output']['sha256'];packet=read(ROOT/c['input']['path']);ct=packet['ciphertext'];best={}
   for sub in c['subcalls']:
    oo=read(ROOT/sub['output']['path'])
    for z in oo['classes']:
     pt=literal('WEAVE3',ct,z['solution'],27,83,sub['source_order']);assert ''.join(chr(97+x)for x in sum(pt,[]))==z['text'];entry=(z['log_likelihood'],z['text'])
     if z['core']not in best or(-entry[0],entry[1])<(-best[z['core']][0],best[z['core']][1]):best[z['core']]=entry
   if o['status']=='CERTIFIED_TOPK':assert o['order_family_complete']and len(c['subcalls'])==o['family_size']and[(z['log_likelihood'],z['text'])for z in o['classes']]==sorted(best.values(),key=lambda z:(-z[0],z[1]))[:5]
   if o['status']=='EMPTY':assert not o['classes']and o['order_family_complete']and(any(s['status']=='EMPTY'for s in c['subcalls'])if packet['given_plaintext']is None else all(s['status']=='EMPTY'for s in c['subcalls'])and len(c['subcalls'])==o['family_size'])
   families.append(dict(label=c['label'],status=c['status'],classes=len(o['classes']),union_certificate=True))
 cohorts=[];seals=[]
 for ip in sorted(R.glob('*_INPUT1080_*.json')):
  phase=ip.name.split('_')[0];profile=ip.stem.split('INPUT1080_',1)[1];op=R/f'{phase}_OUTPUT1080_{profile}.json';gp=R/f'{phase}1080_{profile}.json'
  if not gp.exists():continue
  inputs=read(ip);outputs=read(op);grade=read(gp);correct=[];passes=[]
  for e in inputs['entries']:
   for key in ['input','null','certificate','answer']:assert sha(ROOT/e[key]['path'])==e[key]['sha256'],(profile,key,e['case'])
   truth=read(ROOT/e['answer']['path']);ct=read(ROOT/e['input']['path'])['ciphertext'];m=e['model'];a=e.get('a',27);so=truth.get('source_order',list(range(a)));inverse=[so.index(j)for j in range(a)];raw=[[inverse[v]for v in row]for row in truth['plaintext']];assert [[truth['naming'][y]for y in row]for row in physical(m,truth['key'],raw)]==ct
   own=next(z['call']for z in outputs['outputs']if(z['case'],z['kind'])==(e['case'],'input'));neg=next(z['call']for z in outputs['outputs']if(z['case'],z['kind'])==(e['case'],'null'));o=read(ROOT/own['output']['path']);pt=None
   if o['status']=='CERTIFIED_TOPK':
    z=o['classes'][0];pt=literal(m,ct,z['solution'],a,83,z.get('source_order',list(range(a))))
   count=sum(x==y for r,s in zip(pt,truth['plaintext'])for x,y in zip(r,s))if pt else 0;correct.append(count);orderok=bool(pt and o['classes'][0].get('source_order',list(range(a)))==so);passes.append(o['status']=='CERTIFIED_TOPK'and count>=1007 and e['facts']['pass']and neg['status']=='EMPTY'and(profile!='ORDER_WEAVE3'or orderok))
   g=next(z for z in grade['grades']if z['case']==e['case']);assert g['correct']==count and g['owner_pass']==passes[-1]
   if pt:
    eq=read(ROOT/g['equivalence']['path']);res=[dict(body=b,offset=t,planted=x,selected=y)for b,(r,s)in enumerate(zip(truth['plaintext'],pt))for t,(x,y)in enumerate(zip(r,s))if x!=y];assert eq['residuals']==res and eq['selected_plaintext']==pt and eq['planted_plaintext']==truth['plaintext']and eq['all_nine_reencrypted']
  assert grade['summary']['correct']==correct and grade['summary']['passes']==sum(passes);cohorts.append(dict(phase=phase,profile=profile,correct=correct,passes=sum(passes)))
  refs={}
  for key,p in [('inputs',ip),('outputs',op),('grades',gp)]:refs[key]=subprocess.check_output(['git','log','--format=%H','--reverse','--',str(p.relative_to(ROOT))],text=True).splitlines()[0]
  for x,y in [('inputs','outputs'),('outputs','grades')]:assert refs[x]!=refs[y]and subprocess.run(['git','merge-base','--is-ancestor',refs[x],refs[y]]).returncode==0
  seals.append(dict(profile=profile,phase=phase,commits=refs,ordered=True))
 eyes=[]
 for p in sorted(R.glob('EYE1080_*.json')):
  eye=read(p);profile=eye['profile'];assert read(R/f'GATE1080_{profile}.json')['summary']['passed'];seal=R/f'EYE_CLASS_SEAL1080_{profile}.json';assert eye['call']==read(seal)['call'];c=eye['call'];o=read(ROOT/c['output']['path']);assert len(o['classes'])==eye['classes'];assert c['label'].endswith('_parent');null=read(R/f'EYE_NULLS1080_{profile}.json');assert eye['null_emitting']==sum(z['call']['classes']>0 for z in null['rows']);eyes.append(dict(profile=profile,status=eye['status'],classes=eye['classes'],single_parent_call=True,null_emitting=eye['null_emitting']))
 owner=next(p for p in read(R/'PINS1080.json')['files']if p['path']=='AGENTS.md');assert sha(ROOT/'AGENTS.md')==owner['sha256']
 foreign=read(ROOT/read(R/'SOURCE_AUDIT1080.json')['audit']['inventory']['path']);foreign_ids=set(foreign['ids'])|set(read(R/'RESERVATIONS1080.json')['supplement_ids']);train=set(read(OLD/'SELECTOR1076.json')['training_ids'])|set(read(OLD/'finnish/SELECTOR1076.json')['training_ids']);sources={z['book']:z for z in read(R/'SOURCES1080.json')['rows']if z['status']=='PASS_PROSE_REVIEW'}
 if(R/'FINNISH_SOURCES1080.json').exists():sources.update({z['book']:z for z in read(R/'FINNISH_SOURCES1080.json')['books']})
 fresh=[];adopted=[]
 for ip in sorted(R.glob('*_INPUT1080_*.json')):
  for e in read(ip)['entries']:
   if e.get('adopted_ungraded1076'):adopted.append(e['book']);continue
   b=e['book'];assert b not in foreign_ids and b not in train;sr=sources[b]
   for field in ['raw','normalized']:assert sha(ROOT/sr[field]['path'])==sr[field]['sha256']and sr[field]['sha256']not in foreign['hashes']
   fresh.append(b)
 assert len(fresh)==len(set(fresh))and set(read(R/'RESERVATIONS1080.json')['used_ids'])==set(fresh)
 write(R/'FINAL_SOURCE_AUDIT1080.json',dict(status='PASS',used_ids=sorted(fresh),books=[dict(book=b,raw=sources[b]['raw'],normalized=sources[b]['normalized'])for b in sorted(fresh)],fresh_distinct_sources=len(fresh),adopted1076pilot_ids=adopted,all_fresh_ids_hashes_disjoint_from_foreign_reservations=True,training_ids_unchanged=sorted(train)))
 write(R/'RECOUNT1080.json',dict(status='PASS',native_calls=len(calls),native_statuses=dict(collections.Counter(c['status']for c in calls)),retained_native_classes=classes,literally_reencrypted_characters=characters,family_calls=len(families),family_statuses=dict(collections.Counter(c['status']for c in families)),family_rows=families,native_rows=rows,cohorts=cohorts,seals=seals,eyes=eyes,no_eye_search_during_recount=True,owner_rule_bytes_preserved=True))
 clock('stage6_recount_complete',native_calls=len(calls),retained_classes=classes,reencrypted_characters=characters)
if __name__=='__main__':main()
