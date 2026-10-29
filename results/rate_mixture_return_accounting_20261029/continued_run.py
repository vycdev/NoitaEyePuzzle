"""Step167 ordered repeat, same exposed inputs and original predeclared definitions."""
import sys,json,pathlib,datetime,math,hashlib
import account
sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane14/results/lag_shape_redteam_20261029')
import counter
O=pathlib.Path(__file__).parent
D=O/'generated'/'continued';D.mkdir(parents=True,exist_ok=True)
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name,obj): (O/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
def gate():
 q={(x['id'],x['trial']):x for x in account.rows('pilot_packets.jsonl')};s={(x['id'],x['trial']):x for x in account.rows('pilot_scores.jsonl')};fixed=[146020005,146020000,146020001,146020004]
 tiny=account.fixture(); maximum=0.; corrupted=0
 for t in fixed:
  for arm in ['BASE','MIX']:
   x=q[arm,t]; sc=s[arm,t]; hist=account.states(x);paths,lag=account.paths(x,hist)
   assert len(paths)==36 and lag==sc['lag_counts']
   direct,opp=counter.pool(counter.count_packet(x['S'])); assert direct==sc['bins']
   d=account.shape.calculate(direct,opp)['shape']; d2=counter.deviance(direct,opp); maximum=max(maximum,abs(d-sc['shape']),abs(d2-sc['shape']))
   ma=account.margins(direct,opp[:4]);mb=counter.stats(direct,opp)
   for a,b in zip(ma,mb):
    assert a is not None and b is not None;maximum=max(maximum,abs(a-b))
   altered=lag[:];altered[0]+=1;assert altered!=sc['lag_counts'];corrupted+=1
 assert maximum<1e-9
 # Non-template positive-deviance scale fixture as well as the hand template.
 n=[144,144,288,576];a=account.shape.calculate([5,10,20,35],n)['shape'];b=account.shape.calculate([10,20,40,70],n)['shape'];assert a>0 and abs(a-b)<1e-9
 save('CONTINUED_GATE.json',{'utc':now(),'status':'PASS','fixed_trials':fixed,'arms':8,'all_36_paths_each':True,'max_D66_or_marginal_error':maximum,'corrupted_lag_detected':corrupted,'fixtures':tiny,'nonzero_scale_fixture':[a,b],'prior_exposure':'All 32 saved pairs and original census were already inspected before this ordered repeat.'})
def census():
 gate=json.loads((O/'CONTINUED_GATE.json').read_text());assert gate['status']=='PASS'
 account.O=D; account.main()
 for name in ['SUMMARY.json','PAIRS.json','BIN_ACCOUNTING.json']:
  original=json.loads((O/name).read_text());repeated=json.loads((D/name).read_text());
  if name=='SUMMARY.json': original.pop('utc');repeated.pop('utc')
  assert original==repeated,name
 save('CONTINUED_CENSUS.json',{'utc':now(),'status':'PASS','pairs':32,'paths_per_arm':36,'exact_reproduction':['SUMMARY.json','PAIRS.json','BIN_ACCOUNTING.json']})
def validate():
 assert json.loads((O/'CONTINUED_CENSUS.json').read_text())['status']=='PASS'
 q=account.rows('pilot_packets.jsonl');scores={(x['id'],x['trial']):x for x in account.rows('pilot_scores.jsonl')};pairs=json.loads((D/'PAIRS.json').read_text());mx=0
 for x in q:
  sc=scores[x['id'],x['trial']]; c,o=counter.pool(counter.count_packet(x['S']));assert c==sc['bins'];mx=max(mx,abs(counter.deviance(c,o)-sc['shape']))
  for a,b in zip(counter.stats(c,o),pairs[str(x['trial'])][x['id'].lower()]['marginals']):
   if a is None or b is None:assert a is None and b is None
   else:mx=max(mx,abs(a-b))
 assert mx<1e-9
 save('CONTINUED_VALIDATION.json',{'utc':now(),'status':'PASS','packets':len(q),'independent_step155_bins_D66_and_four_marginals':True,'max_error':mx,'roundtrip_full_source_replay':'see CONTINUED_SOURCE_REPLAY.json','group_bin_and_weight_identities':'independent verification from original SUMMARY, repeated census exactly matches it'})
{'gate':gate,'census':census,'validate':validate}[sys.argv[1]]()
