"""Post-seal reporting only; historical files are read at the exact manifested paths."""
import json,hashlib,collections,pathlib,importlib.util
D=pathlib.Path('results/cyclic_label_bank_census_20261029'); G=D/'generated'
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/saved_bank_symmetry_census_20261029/generated/predictions.jsonl')
Q=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/saved_bank_symmetry_redteam_20261029/generated/full.jsonl')
DIFF=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/saved_bank_symmetry_redteam_20261029/generated/differences.jsonl')
def sha(b):return hashlib.sha256(b).hexdigest()
b=P.read_bytes(); assert len(b)==24082356 and sha(b)=='e33467126232fc7fa814d89cdc23a48b18527975acde5d09afd243c497fa7afc'
lines=b.splitlines(keepends=True);prefix=b''.join(lines[:4599]);assert len(prefix)==16814058 and sha(prefix)=='cdb04abe35891c0b9f5f7cffa357923cb46447ecb212225626929bd8b2798a75'
assert len(lines)==6575 and len([json.loads(x) for x in lines[4572:4599] if json.loads(x)['trial']==95100084])==27
q=Q.read_bytes(); assert len(q)==13957797 and sha(q)=='0f8157044477a805ec06e3fdd8693af32a5af725347439c941a1fb81c87583a0'
d=DIFF.read_bytes();assert len(d)==14651609 and sha(d)=='625141e80ac37bebf264d0083c31e2c1229c90e8137e3e6598ae10a7e71a9a08' and len(d.splitlines())==6063
spec=importlib.util.spec_from_file_location('comparison',D/'compare.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
new=m.load(G/'full.jsonl');old=[json.loads(x) for x in lines];other=m.load(Q);n={m.key(x):x for x in new};o={m.key(x):x for x in old};r={m.key(x):x for x in other};assert len(n)==len(o)==len(r)==6575 and n.keys()==o.keys()==r.keys()
def tickdiff(legacy):
    counts=collections.Counter();example=None
    for k,a in n.items():
        b=legacy[k]; oldticks=b.get('ticks',b.get('checks'))
        for t,(x,y) in enumerate(zip(a['ticks'],oldticks)):
            for f in ['raw','bank','omit']:
                if 'checks' in b: ov=y['fixed'+{'raw':'Raw','bank':'Bank','omit':'Omit'}[f]]
                else: ov=y[{'omit':'omission'}.get(f,f)]
                if x['fixed'][f]!=ov:
                    counts[f+'_ticks']+=1; counts[f+'_rows'+'|'+str(k)]=1
                    if example is None:example={'identity':k,'tick':t,'field':f,'new_fixed':x['fixed'],'old_tick':y,'entry_delta':a['entry_delta']}
            if x['context']!=y['context']:counts['context_ticks']+=1;counts['context_rows'+'|'+str(k)]=1
    return {'ticks':{k:v for k,v in counts.items() if '|' not in k},'rows':{f:sum(1 for k in counts if k.startswith(f+'_rows|')) for f in ['raw','bank','omit','context']},'first_example':example}
# Independent table reader, separate Python implementation.
tables={}
for a in new:
    key='/'.join([a['id'],a['language'],a['stage']]);t=tables.setdefault(key,collections.Counter());t['runs']+=1;t['ticks']+=a['length']
    for f in ['whole_visited','whole_bank','visited_only','context_without_covariance','context_without_bank','omission_obstruction']:t[f]+=int(a[f])
    for f in ['context_suffix','instant_raw_suffix','new_fixed_bank_suffix']:t[f]+=int(a[f] is not None)
    if a['id']=='S02':
        for z in a['ticks']:t['s02_token_equal_ticks']+=int(z['token_equal']);t['s02_phase_equal_ticks']+=int(z['phase_equal'])
agg=json.loads((D/'AGGREGATE.json').read_text());
for k,t in tables.items():
    for f,v in t.items():assert agg[k][f]==v,(k,f)
(G/'clean').mkdir(exist_ok=True);(G/'clean'/'aggregate.json').write_text(json.dumps(tables,indent=2)+'\n')
comparison={'216_all':m.compare(new,old),'216_authenticated_prefix':m.compare(new,old[:4572]),'216_unauthenticated_tail':m.compare(new,old[4572:]),'232':m.compare(new,other),'216_tick_comparison':tickdiff(o),'232_tick_comparison':tickdiff(r),'historical_232_difference_file_rows':len(d.splitlines()),'aggregate_independent_reader':'PASS','historical_status':'unchanged; comparison is not regrading'}
(D/'HISTORICAL_COMPARISON.json').write_text(json.dumps(comparison,indent=2)+'\n')
print(json.dumps({k:v for k,v in comparison.items() if k.endswith('prefix') or k=='232'}))
