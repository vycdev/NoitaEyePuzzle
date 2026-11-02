"""Mandatory map-screen sensitivity pilot; fail closed before the main."""
from m61_common import *
from m61_models import encode,inverse
from m61_card import card,aggregate,FLOORS
from m61_nulls import null904,discover
from m61_legacy_screen import passage_details,pattern

def quotient_source(seed):
 # FORM is an allowlisted published coordinate/equality-clause summary only.
 # No Eye labels, chart maps or ciphertext arrays are present or consulted.
 form=read(ROOT/'results/crib_rung_20261102/FORM.json');rng=random.Random(seed);ids={}
 for i,group in enumerate(form['groups']):
  for t in group:ids[t]=i
 assert set(ids)==set(range(1027))
 forbidden=collections.defaultdict(set)
 for a,b,f in TREE:
  x,y=ids[OFF[a]+f],ids[OFF[b]+f];assert x!=y;forbidden[x].add(y);forbidden[y].add(x)
 values={}
 for i in range(len(form['groups'])):
  excluded={values[j] for j in forbidden[i] if j in values};values[i]=rng.choice([v for v in range(27) if v not in excluded])
 out=split([values[ids[t]] for t in range(1027)]);validate_framing(out)
 for h in form['passages']:assert out[h['i']][h['start']:h['end']]==out[h['j']][h['other_start']:h['other_end']]
 return out,form['passages']

def cert_again(parent,null,cert):
 assert parent!=null;validate_framing(parent);validate_framing(null);perm=cert['permutation'];assert sorted(perm)==list(range(83))
 for i in range(9):
  assert collections.Counter(parent[i])==collections.Counter(null[i]) and parent[i][:OPEN[i]+1]==null[i][:OPEN[i]+1]
  assert all(x!=y for x,y in zip(null[i],null[i][1:]))
 for h in cert['witnesses']:
  i,j=h['body_pair'];s,t=h['starts'];n=h['length'];a=null[i][s:s+n];b=null[j][t:t+n]
  assert pattern(a)==pattern(b) and n-len(set(a))==h['repeat_strength'] and sum(x==y for x,y in zip(a,b))==h['literal']
  for body,start in [(i,s),(j,t)]:assert null[body][start:start+n]==[perm[x] for x in parent[body][start:start+n]]
  for body,p in [(i,s-1),(i,s+n),(j,t-1),(j,t+n)]:
   if 0<=p<L[body]:assert null[body][p]==parent[body][p]
 return True

def freeze():
 checkpoint('stage3_before_sensitivity_freeze')
 src=ROOT/'results/c1k1_keygate_20261102/SCREEN_PROTOCOL.json';(R/'SCREEN_PROTOCOL_930.json').write_bytes(src.read_bytes())
 protocol=dict(before_pilot_or_main=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),n=16,positive='A4 dense bank-preserving rotation machine, uniform A27 quotient source on the pinned published FORM coordinate clauses. r=7,k=11,m=17,h=29 fixed. Positive is a synthetic instrument control, not a natural source or selected proposal screen.',positive_key=[7,11,17,29],source_seeds='940190000+i',null_seeds='940192000+i',main_seeds=dict(source='940100000+100*model_index+i',passage='940110000+100*model_index+i',key='940120000+100*model_index+i',null='940150000+100*model_index+i'),main_source_books=[46,74,76,1661],main_map_test='Original930 opening tree; two34-character copied blocks with group sizes3 and6, unchanged25–34 windows, strength>=3,literal<=.25,16 keys/model. Fresh corpus/seed bindings only.',C5_floors=FLOORS,screen_label_rule='Any double or zero rich pairs => MAP_POOR; otherwise any C5 floor hit in fewer than2/16 packets => FLOOR_MISS naming all floors; else SCREEN_SURVIVES. Descriptive counter ranges and paired-null tables always accompany any main.',pilot_endpoint='Full six-floor C5 joint indicator, no doubles, exact opening forks. A sensitivity PASS needs at least one positive joint and one-sided exact paired sign-test p<=.05 in the predeclared positive>null direction. No endpoint selection, reseeding, or strengthening after results.',matched_null='Byte-identical904/759 kernel on each synthetic parent; all discovered rich isomorph blocks and borders protected and independently certified before any counter comparisons.',stop_rule='If the planned n=16 sensitivity test does not separate, STOP SCREEN_TOO_WEAK: no main screen, no recovery pilot, no gates, no Eye packages.',pins={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'scripts/m61_models.py',ROOT/'scripts/m61_screen.py',ROOT/'scripts/m61_core751.cpp',ROOT/'scripts/m61_nulls.py',R/'PROPOSALS.md',R/'SCREEN_PROTOCOL_930.json',ROOT/'results/crib_rung_20261102/FORM.json']},null_binary_sha256=sha(G/'null904.dylib'))
 write(R/'SCREEN_FREEZE.json',protocol);checkpoint('stage3_sensitivity_frozen')

def pilot():
 checkpoint('stage3_before_sensitivity_pilot');started=time.monotonic();fr=read(R/'SCREEN_FREEZE.json');assert read(R/'CONTROLS.json')['label']=='PASS'
 for p,h in fr['pins'].items():assert sha(ROOT/p)==h
 assert sha(G/'null904.dylib')==fr['null_binary_sha256']
 packets=[];certs=[]
 # First build and certify ALL16 controls and nulls, without comparing counters.
 for i in range(fr['n']):
  pt,clauses=quotient_source(940190000+i);ct=encode('A4',fr['positive_key'],pt);assert inverse('A4',fr['positive_key'],ct)==pt;validate_framing(ct)
  null,cert=null904(ct,940192000+i);assert null is not None,('NULL_BUILD_BLOCKED',i,cert);cert_again(ct,null,cert);certs.append(dict(index=i,**cert));packets.append(dict(index=i,plaintext=pt,key=fr['positive_key'],ciphertext=ct,null=null,source_clauses=clauses))
 write(G/'screen_pilot_packets.json',packets);write(R/'SCREEN_PILOT_NULL_CERTIFICATES.json',dict(rows=certs,all_certified_before_comparison=True))
 write(R/'SCREEN_PILOT_INPUT_COMMITMENT.json',dict(packets_sha256=sha(G/'screen_pilot_packets.json'),null_certificates_sha256=sha(R/'SCREEN_PILOT_NULL_CERTIFICATES.json'),before_counter_comparison=True))
 rows=[];allH=[]
 for p in packets:
  a,ha=card(p['ciphertext']);b,hb=card(p['null']);a['joint'] &= a['doubles']==0;b['joint'] &= b['doubles']==0
  keys=list(FLOORS)+['triangle_failures','doubles','labels'];rows.append(dict(index=p['index'],positive=a,null=b,equal_counter_fields=[k for k in keys if a[k]==b[k]],changed_positions=sum(x!=y for aa,bb in zip(p['ciphertext'],p['null']) for x,y in zip(aa,bb))));allH.append(dict(index=p['index'],positive=ha,null=hb))
 write(G/'screen_pilot_maps.json',allH)
 w=sum(r['positive']['joint'] and not r['null']['joint'] for r in rows);l=sum(r['null']['joint'] and not r['positive']['joint'] for r in rows);n=w+l
 pvalue=sum(math.comb(n,j) for j in range(w,n+1))/2**n if n else 1.
 pos=aggregate([r['positive'] for r in rows]);nul=aggregate([r['null'] for r in rows]);passes=pos['joint']>=1 and pvalue<=.05
 result=dict(label='SCREEN_POWER_PASSES' if passes else 'SCREEN_TOO_WEAK',positive=pos,null=nul,positive_only=w,null_only=l,paired_exact_one_sided_p=pvalue,rows=rows,all_nulls_certified=True,readability_searches=0,no_proposal_main_screen=True,interpretation='This pilot tests the requested MAP-ONLY instrument, not cryptographic membership or language. The matched null protects the measured copy blocks; a readability/legality census would be a different endpoint and is not substituted after failure.')
 write(R/'SCREEN_PILOT.json',result)
 if not passes:
  write(R/'SCREEN.json',dict(label='SCREEN_TOO_WEAK',main_packets=0,proposals=[dict(model=m['model'],screen='NOT_RUN_SCREEN_TOO_WEAK',pilot='NOT_REACHED',gate='NOT_REACHED') for m in read(R/'PROPOSALS.json')['rows']],genuine_blocker='Owner task Stage3 explicitly forbids the main after a failed positive/matched-null sensitivity pilot.',no_eye_packages=True))
 charge('stage3_sensitivity_pilot',time.monotonic()-started);checkpoint('stage3_pilot_complete',label=result['label'],positive_joint=pos['joint'],null_joint=nul['joint'],positive_only=w,null_only=l,p=pvalue)

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','pilot']);args=p.parse_args();globals()[args.stage]()
