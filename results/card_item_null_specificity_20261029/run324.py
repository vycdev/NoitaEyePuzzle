from pipeline import *
import copy
clock('pre-freeze')
save(D/'PROTOCOL.json',{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':'304 pinned factories, 271 A+BE3, source EDIT_NAMESPACE 271000000, trial modulo 9 books','definition_salt':304000000,'null_salt':'step324-block-null-v1','namespaces':{'controls':324000000,'pilot':324012000,'main':324100000},'arms':ARMS,'items':TARGETS,'inference':'two-sided exact paired sign, exclude exact ties, Holm across all 40 at alpha .01; missing pairs excluded, infinities ordered; no tolerance','coverage':'nearest rank central 95%, target inclusion is cohort-level; four contiguous balanced 32-group partitions','pilot':'16 groups 8 EN 8 FI, 250 balanced whole-group resamples n=128; power >= .80 for at least one physical contrast; independent verification required; no arm/item selection','null':'2048 feasible transposition proposals with block, histogram, opening/fork and no-double conditioning; no stationary/mixing guarantee','no_eye_inputs':True})
seal=json.loads((ROOT/'results/lf_family_joint_card_20261029/STUDY_SEAL.json').read_text());pins=[]
for x in seal['pins']:
 p=ROOT/Path(x['path']).relative_to('/Users/vycdev/code/NoitaEyePuzzle');z=pin(p);assert z['sha256']==x['sha256'] and z['bytes']==x['bytes'];pins.append(z)
pins += [pin(D/x) for x in ['PROTOCOL.json','pipeline.py','run324.py','common.py','physical.py','worker.cjs','encoders.cjs','block_null.cjs','source.cjs','tc109.cjs','ACCESS.json']]
save(D/'PREPARATION_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pins':pins})
clock('freeze checkpoint')
if (G/'controls_packets.jsonl').exists():(G/'controls_packets.jsonl').rename(G/'controls_prior_barrier.jsonl')
generate('controls',324000000,2);trials=balanced(324000000,2);qs=records(G/'controls_packets.jsonl');scores,checks=finalized(qs,trials)
# Instrument stress cases exercise exactly the production finalizer on whole-shaped carriers.
tests={}
def broken(name,fn):
 z=copy.deepcopy(qs);fn(z)
 try:finalized(z,trials);tests[name]='NOT_CAUGHT'
 except (AssertionError,KeyError,ValueError,IndexError):tests[name]='PASS'
broken('missing',lambda z:z.pop())
broken('duplicate',lambda z:z.append(copy.deepcopy(z[0])))
broken('wrong_parent',lambda z:z[1].__setitem__('parent_id','TB3'))
def corrupt_hist(z):z[1]['S'][0][-1]=(z[1]['S'][0][-1]+1)%83
broken('corrupt_histogram',corrupt_hist)
def corrupt_block(z):
 p=z[0];n=z[1];h=p['H'][0];n['S'][h['i']][h['start']]=(n['S'][h['i']][h['start']]+1)%83
broken('protected_block',corrupt_block)
# Reconciliation on an artificial carrier and special degeneracies.
r=random.Random(324001);art=[[r.randrange(83) for _ in range(n)] for n in C.LENGTHS];v=scalar(art,[]);cv=C.scalar_count(art,[]);lc=C.lag_count(art);cv.update(zip(C.MARGINAL_NAMES,C.marginals(lc['counts'],lc['bin_opportunities'])));assert all(close(v[k],cv[k]) for k in NAMES)
assert C.marginals([0,0,0,0],[0,0,0,0])==[None]*4
assert math.isinf(C.marginals([1,1,0,0],[4,4,8,16])[3]); tests.update(artificial_scalar_reconciliation='PASS',missing_and_infinite='PASS')
# Verify paired comparator handles exact ties, an artificial shift and missing.
base=[(1.,1.),(2.,2.)];assert signs(base)[:3]==(0,0,2);assert signs([(x+1,y) for x,y in base])[:3]==(2,0,0);tests['tie_shift']='PASS'
# Byte-identity replay check must reject altered material.
def replay_equal(a,b):assert a==b
try:replay_equal(b'clean',b'corrupt');raise RuntimeError('replay check failed to reject')
except AssertionError:tests['seed_replay_failure']='PASS'
# Duplicated parent is an exact negative control across every item.
for score in scores:
 if not score['id'].endswith('_NULL'):
  assert signs([(v,v) for v in score['values'].values() if v is not None])[:2]==(0,0)
tests['duplicated_parent_negative']='PASS'
# Send full-shaped, physically validated records through the production comparator,
# changing score values only for these instrument fixtures.
by={(v['id'],v['trial']):v for v in scores};negative=copy.deepcopy(scores)
for z in negative:
 if z['id'].endswith('_NULL'):z['values']=copy.deepcopy(by[z['id'][:-5],z['trial']]['values'])
assert all(row['positive']==row['negative']==0 for row in infer(negative,trials));tests['full_shaped_duplicate_comparator']='PASS'
tamper=copy.deepcopy(negative)
for z in tamper:
 if z['id']=='K0':z['values']['b']+=10000;z['values']['F_early']=None;z['values']['R_early_over_R_flat']=math.inf
rr=infer(tamper,trials);lookup={(z['arm'],z['item']):z for z in rr}
assert lookup['K0','b']['positive']==2 and lookup['K0','F_early']['undefined']==2 and lookup['K0','R_early_over_R_flat']['coverage']['K0']['full']['infinite']==2
tests['full_shaped_shift_missing_infinity']='PASS'
assert all(v=='PASS' for v in tests.values());save(D/'REHEARSAL.json',{'checks':checks,'tests':tests,'scope':'artificial score fixtures are instrument checks only'})
# Regenerate control packet streams and byte compare with original prior to pilot.
original=(G/'controls_packets.jsonl').read_bytes();(G/'controls_packets.jsonl').unlink();generate('controls',324000000,2);assert (G/'controls_packets.jsonl').read_bytes()==original;tests['seed_replay']='PASS';save(D/'REHEARSAL.json',{'checks':checks,'tests':tests,'scope':'artificial score fixtures are instrument checks only'})
clock('rehearsal checkpoint')
scores,rows,elapsed=stage('pilot',324012000,16); power=pilot_power(scores,balanced(324012000,16));save(D/'PILOT_POWER.json',{'resamples':power,'maximum':max(x['power'] for x in power),'uncertainty':'16 matched groups; plug-in bootstrap is highly uncertain and not a prospective guarantee','forecast_generation_and_replay_seconds':elapsed*16,'criterion':'at least one >= 0.80'})
if max(x['power'] for x in power)<.8:save(D/'VERDICT.json',{'status':'TOO_WEAK','reason':'No contrast meets physical pilot power threshold'});sys.exit(0)
clock('before main forecast decision');scores,rows,elapsed=stage('main',324100000,128)
# Clean replay uses the original job stream and seed, comparing every packet byte.
clock('main replay before');src=G/'main_jobs.json';dst=G/'main_replay_packets.jsonl';env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G),XDG_CACHE_HOME=str(G),EDIT_NAMESPACE='271000000')
with (G/'main_replay.log').open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker.cjs'),str(src),str(dst),str(time.time()+7200)],cwd=ROOT,env=env,stdout=log,stderr=log,check=True,timeout=7200)
assert dst.read_bytes()==(G/'main_packets.jsonl').read_bytes(); replay,check=finalized(records(dst),balanced(324100000,128));assert clean(replay)==clean(scores);assert clean(infer(replay,balanced(324100000,128),200))==clean(rows);save(D/'REPLAY.json',{'status':'PASS','packets':pin(dst),'physical_and_null_checks':check,'scores_and_report_identity':True});clock('main replay checkpoint')
save(D/'VERDICT.json',{'status':'ITEM_SEPARATION' if any(r['holm_p']<.01 for r in rows) else 'NO_ITEM_SEPARATION','qualified':'conditional matched null only'})
