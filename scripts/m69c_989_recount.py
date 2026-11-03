"""Independent receipts and physical puzzle replay; imports no native/sweep/controller."""
from m69c_989_common import *
import m69c_989_reference as V
import m69c_989_source as S
from m69c_989_nullcert import certificate

def jhash(s):
 code=s.encode('utf-16-be');h=0
 for a,b in zip(code[::2],code[1::2]):h=(h*31+a*256+b)%(2**32)
 return h-2**32 if h>=2**31 else h

def main():
 clock('stage6_before');fr=read(R/'FREEZE989.json');menu=(G/'NSM989.txt').read_text().splitlines();meta=read(R/'NSM989.json');assert len(menu)==len(set(menu))==meta['size']and sha(G/'NSM989.txt')==meta['sha256'];assert sorted(menu)==menu
 expected={str(i)for i in range(100000)};d=datetime.date(2010,1,1)
 while d<datetime.date(2021,1,1):
  expected.update(d.strftime(f)for f in meta['date_formats']);d+=datetime.timedelta(days=1)
 expected.update((ROOT/meta['wordlist']).read_text().splitlines());expected.update(meta['game_phrases']);assert sorted(expected)==menu;assert sha(ROOT/meta['wordlist'])==meta['wordlist_sha256']
 java=read(G/'JAVA_NEGATIVE989.json');neg=[(i,jhash(s))for i,s in enumerate(menu)if jhash(s)<0];entries=java['entries'];assert entries==[dict(menu_index=i,hashCode=h)for i,h in neg];assert len({e['hashCode']for e in entries})==len(entries)
 def effective(mode,s):return menu[s]if mode=='python'else entries[s]['hashCode']if mode=='java'else s
 rows=[];plants=[];nulls=[]
 for p in sorted((G/'outputs').glob('*.json')):
  inp=read(G/'inputs'/p.name);out=read(p);covered=0;ix=0;position=out['ranges'][0][0];seen=[]
  for row in out['rows']:
   while ix<len(out['ranges'])and position==out['ranges'][ix][1]:
    ix+=1
    if ix<len(out['ranges']):position=out['ranges'][ix][0]
   assert ix<len(out['ranges']);assert row['begin']==position and row['end']<=out['ranges'][ix][1];assert row['end']-row['begin']==row['seed_count'];assert sum(row['depth_histogram'].values())==row['seed_count'];assert row['hits']==sorted(set(row['hits']));assert all(row['begin']<=s<row['end']for s in row['hits']);assert row['depth_histogram'].get('1027',0)==len(row['hits']);covered+=row['seed_count'];position=row['end'];seen+=row['hits']
  assert seen==out['hits'];assert out['complete']==(covered==sum(b-a for a,b in out['ranges']));assert out['input_sha256']==digest(inp['ciphertext']);anspath=G/'answers'/p.name;expected_pt=None
  if anspath.exists():
   ans=read(anspath);seed=effective(inp.get('mode'),ans['seed']);src=ans['source'];assert V.provenance(src)==1027;tables=V.tables(inp['proposal'],seed);assert digest(tables)==ans['table_sha256'];assert V.codec(inp['proposal'],seed,src['plaintext'])==inp['ciphertext'];assert V.codec(inp['proposal'],seed,inp['ciphertext'],True)==src['plaintext'];facts=V.facts(inp['ciphertext'],src);assert facts['shifted_copies']==18 and facts['opening_forks']==36;expected_pt=src['plaintext'];plants.append(dict(name=p.stem,seed=ans['seed'],effective_seed=seed,table_sha256=digest(tables),all1027reencrypt=True,opening_forks=36,shifted_copies=18))
  replays=[]
  for s in seen:
   seed=effective(inp.get('mode'),s);pt=V.codec(inp['proposal'],seed,inp['ciphertext'],True);assert pt is not None and V.codec(inp['proposal'],seed,pt)==inp['ciphertext'];assert expected_pt is None or pt==expected_pt;replays.append(dict(index=s,all1027reencrypt=True,exact_planted=pt==expected_pt if expected_pt is not None else None))
  rows.append(dict(name=p.stem,covered_entries=covered,complete=out['complete'],hits=seen,replays=replays,sha256=sha(p),seconds=out['seconds']))
 for p in sorted(R.glob('*NULL_CERTIFICATES*.json')):
  for row in read(p)['rows']:
   parent=read(G/'inputs'/(row['plant']+'.json'))['ciphertext']if'plant'in row else read(G/'EYE_INPUT.json')['ciphertext'];child=read(G/'inputs'/(row['name']+'.json'))['ciphertext'];ind=certificate(parent,child,row['production']['permutation'],extra_pairs=row.get('pairs',[]));assert ind==row['independent']and ind['label']=='NULL_CERTIFIED';nulls.append(dict(name=row['name'],label=ind['label'],changed=ind['changed_positions']))
 seals=[]
 for p in sorted(R.glob('*SEAL*.json')):
  for row in read(p)['rows']:
   path=G/'outputs'/(row['name']+'.json');assert sha(path)==row['sha256'];seals.append(path.stem)
 assert sorted(seals)==sorted(r['name']for r in rows),'EVERY_OUTPUT_SEALED_EXACTLY_ONCE'
 controls=[]
 for m in read(R/'MENU_COST989.json')['rows']:
  src=S.packet('A27',4980,989020000+100*m['j']);seed=effective(m['mode'],m['control_seed_index']);tab=V.tables(m['j'],seed);assert digest(tab)==m['table_sha256'];ct=V.codec(m['j'],seed,src['plaintext']);assert V.codec(m['j'],seed,ct,True)==src['plaintext'];assert V.facts(ct,src)['shifted_copies']==18;controls.append(dict(id=m['id'],table_sha256=digest(tab),all1027reencrypt=True))
 gate=read(R/'GATE_RESULTS989.json')['rows'];eye=read(R/'EYE_RESULTS989.json')['rows']if(R/'EYE_RESULTS989.json').exists()else[]
 for e in eye:
  name=f'eye_{e["q"]:02d}';outpath=G/'outputs'/(name+'.json')
  if outpath.exists():
   out=read(outpath);assert e['covered_ranges']==[[r['begin'],r['end']]for r in out['rows']];assert e['covered_entries']==sum(r['seed_count']for r in out['rows']);assert out['ranges']==[e['domain']]
   if e['label']=='EYE_EMPTY':assert out['complete']and not out['hits']
 result=dict(label='PASS',outputs=rows,plants=plants,null_certificates=nulls,menu_price_controls=controls,menu_entries=len(menu),negative_java_entries=len(entries),all_ranges_recounted_without_gaps_or_overlap=True,all_physical_reencryptions_exact=True,sealed_outputs_checked=len(seals),total_entries=sum(r['covered_entries']for r in rows),eye_entries=sum(e['covered_entries']for e in eye),gate_count=len(gate),gate_passes=sum(g['label']=='GATED'for g in gate),independence='Imports only task common helpers, separately authored physical reference and independent null certifier/source builder. No native/sweep/controller import. Same executor; no independent human blinding.')
 write(R/'RECOUNT989.json',result);clock('stage6_checkpoint',outputs=len(rows),plants=len(plants),nulls=len(nulls),entries=result['total_entries'])
if __name__=='__main__':stage('recount',main)
