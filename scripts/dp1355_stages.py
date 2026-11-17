from dp1355_common import *
def stage0():
 priority();clock('stage0_start');(G/'.gitignore').write_text('*\n')
 dump('START',dict(start_utc=START,hard_seconds=14400,workers=2,threads_per_worker=1,synthetic_only=True,scope='Named six dev plants and their six restart outputs; frozen1298/1348/1351 sources and receipts. EN_b/FI_b/null not read, hashed, or run.',discovery_note='Initial filename-only discovery enumerated results more broadly than intended; no unallowlisted content, private fixture or sealed case was opened/hashed. Subsequent reads use exact task paths.'))
 freeze=read(ROOT/'results/rowpool_1348_20261117/FREEZE.json');pins=[]
 for field,name in [('binary','search'),('recombination_binary','recombine')]:
  for base in ('generated/rp1348','generated/rw1351'):
   path=ROOT/base/name;v=pin(path);assert v['sha256']==freeze[field]['sha256'];pins.append(v)
  shutil.copy2(ROOT/f'generated/rp1348/{name}',G/name);(G/name).chmod(0o755)
 for lang in ('en','fi'):
  for ext in ('npz','bin'):shutil.copyfile(ROOT/f'generated/rp1348/lm_{lang}.{ext}',G/f'lm_{lang}.{ext}')
 rt=[]
 for tag in ALL:
  ip,ap,pool=paths(tag);p=read(ip);a=read(ap)
  assert legal(a['key'],29) and encrypt(a['plaintext'],a['key'],29)==p['ciphertext'] and decrypt(p['ciphertext'],a['key'],29)==a['plaintext'] and physical(a['plaintext'],a['key'],29)==p['ciphertext']
  rt.append(dict(tag=tag,characters=1027,messages=9,input=pin(ip),answer=pin(ap),pass_roundtrip=True))
 replay=grade('EN_a',paths('EN_a')[2][4]);old=read(ROOT/'results/rowgate_1351_20261117/GRADE_EN_a.json')['pool'][4]
 assert replay['correct']==old['correct']==483 and replay['objective']==old['objective'] and not replay['certified']
 p=read(paths('EN_a')[0]);out=read(paths('EN_a')[2][4]);pr=projection(p,out['key']);assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
 cov=[]
 for tag in ('EN_a','FI_a'):
  ip,ap,ps=paths(tag);p=read(ip);a=read(ap);union=set();curve=[];rowsets=[]
  for path in ps:
   rows=correct_rows(p,a,read(path)['key']);union.update(rows);curve.append(len(union));rowsets.append(rows)
  old=read(ROOT/f'results/rowgate_1351_20261117/GRADE_{tag}.json');assert curve==old['pool_coverage_curve'];assert len(union)==old['pool_union_coverage']
  cov.append(dict(tag=tag,coverage=len(union),curve=curve,rows=sorted(union),rowsets=rowsets))
 dump('STAGE0',dict(status='PASS',binary_pins=pins,roundtrips=rt,saved_restart=replay,coverage=cov,checkpoint_utc=utc()))
 clock('stage0_end');checkpoint('Stage 0 frozen binary pins, six roundtrips and receipt replay')

def oracle_input(tag,ps):
 ip,ap,_=paths(tag);p=read(ip);a=read(ap);nums=[29,27,9,*p['readers'],*a['key']['q'],*sum(a['key']['T'],[])]
 for pt,ct in zip(a['plaintext'],p['ciphertext']):nums += [len(pt),*pt,*ct]
 nums += [len(ps)]
 for op in ps:nums+=sum(read(op)['key']['T'],[])
 op=G/f'outputs/{tag}_diagnostic.in';op.write_text(' '.join(map(str,nums))+'\n');return op

def stage1():
 priority();start=clock('stage1_start')
 # Freeze the interpretation before computing or opening diagnostic tables.
 dump('DIAGNOSTIC_FREEZE',dict(frozen_utc=utc(),rare='Full uses <=10 or supplied uses <=3 favours FORCE; diagnostic only, FORCE selects rows solely by pool agreement.',near='Equivalent row reachable by <=2 legal position-transposition conjugations favours a future wider bank; this task retains unchanged1348 one-step bank.',confident_wrong='Modal fraction >=5/6 in an uncovered row favours TABOO.',variants='Both prescribed TABOO and FORCE run regardless of diagnostic; no answer-dependent letter choice, seed, penalty, or search configuration.',taboo_penalty=40,taboo_letters=13,force_letters=7,force_fraction=.25,force_selection='Lowest pairwise exact-row agreement; index tie break.'))
 run(['clang++','-O3','-std=c++17',ROOT/'scripts/dp1355_diagnostic.cpp','-o',G/'diagnostic'],'build_diagnostic')
 records=[]
 for tag in TAGS:
  ip,ap,ps=paths(tag);p=read(ip);a=read(ap);out=G/f'outputs/{tag}_diagnostic.json'
  with out.open('w') as fd:run([G/'diagnostic',oracle_input(tag,ps)],'diagnostic_'+tag,timeout=600,stdout=fd)
  v=read(out);keys=[read(path)['key'] for path in ps];full=collections.Counter(sum(a['plaintext'],[]));known=collections.Counter(x for r in p['crib'] for x in r if x is not None)
  for row in v['missing']:
   j=row['letter'];counts=collections.Counter(tuple(k['T'][j]) for k in keys);row.update(full_uses=full[j],known_uses=known[j],modal_count=max(counts.values()),pool_size=len(keys),pair_agreement=sum(c*(c-1)//2 for c in counts.values())/15)
  records.append(dict(tag=tag,**v))
 dump('STAGE1',dict(status='PASS',frozen_interpretation=pin(R/'DIAGNOSTIC_FREEZE.json'),rows=records,oracle_only=True,search_feedback=False))
 assert clock('stage1_end')-start<1500;checkpoint('Stage 1 two-transposition and pool-agreement diagnosis')
if __name__=='__main__':globals()[sys.argv[1]]()
