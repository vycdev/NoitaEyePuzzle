"""Two bounded report-only arbitrary-deck searches with physical controls."""
from common725 import *
from reference725 import physical,actions
from report725 import language_score
import copy,random,math
assert read(D/'SUMMARY.json')['verdict']=='GATE_PASS'
assert (D/'WIDER_TIMING.json').exists()
clock('stage5_arbitrary_setup_before',reserve=1800)
plan=read(D/'STAGE5_PLAN.json')['arbitrary_deck'];W=G/'stage5'
subprocess.run(['clang++','-O3','-std=c++17',str(D/'lazydeck725.cpp'),'-o',str(W/'lazydeck725')],env=env(),check=True)
job={'id':'arbitrary_deck_plant','role':'report_only','kind':'plant','geometry':'WF11','trial':plan['source_trial']}
save(W/'deck_source.jobs.json',[job]);node(D/'factory725.cjs','packets',W/'deck_source.jobs.json',W/'deck_source.answers.json')
p=read(W/'deck_source.answers.json')[0]
rng=random.Random(plan['deck_shuffle_seed']);deck=list(range(83));rng.shuffle(deck)
p['key']['deck']=deck;p['key']['params'].pop('alpha');p['key']['params'].pop('beta');p['key']['params']['deck_prior']='arbitrary permutation, reproducible seeded shuffle'
p['S']=[physical(p['key'],s) for s in p['pt']]
assert [physical(p['key'],s,True) for s in p['S']]==p['pt']
assert tree(p['S'])==PREFIX and all(all(a!=b for a,b in zip(s,s[1:])) for s in p['S'])
save(W/'arbitrary_plant_truth.json',p)
rng=random.Random(plan['null_seed']);null=[]
for L in LENGTHS:
    s=[rng.randrange(83)]
    for _ in range(L-1):
        v=rng.randrange(82);s.append(v+(v>=s[-1]))
    null.append(s)
save(W/'arbitrary_null_input.json',null)
known=W/'known_deck.txt';choices=[0 if a<3 else c-1 for a,c in enumerate(p['key']['choices'])]+[-1]*(41-len(p['key']['choices']))
known.write_text(' '.join(map(str,deck+choices))+'\n')
def run(S,name,seconds,knownfile='-'):
    inp=W/(name+'.txt');out=W/(name+'.json')
    inp.write_text('41 '+str(len(S))+'\n'+'\n'.join(' '.join(map(str,[len(s),*s])) for s in S)+'\n')
    t=time.monotonic();res=subprocess.run(['nice','-n','10',str(W/'lazydeck725'),str(G/'geometry.txt'),str(inp),str(out),str(seconds),str(knownfile)],env=env(),capture_output=True,text=True,check=True,timeout=seconds+15)
    (W/(name+'.stderr.log')).write_text(res.stderr);z=read(out);z['process_seconds']=time.monotonic()-t
    if z['found']:
        q=z['key'];assert sorted(q['deck'])==list(range(83));bits=[max(0,b) for b in q['choices']]
        k={'deck':q['deck'],'read':[2*a for a in range(q['A'])],'actions':actions('WF11',q['A'],bits)}
        assert [physical(k,s) for s in q['pt']]==S and [physical(k,s,True) for s in S]==q['pt']
        z['physical_certificate']=True;z['language_score']=language_score(q['pt'])
    save(out,z);return z
positive=run(p['S'],'lazy_supplied_key_control',2,known)
assert positive['found'] and positive['key']['pt']==p['pt']
wrong=copy.deepcopy(p['S']);wrong[0][0]=deck[1]
negative=run(wrong,'lazy_known_wrong_face_control',2,known)
assert not negative['found'] and negative['exhausted']
save(D/'ARBITRARY_DECK_CONTROLS.json',{'status':'PASS','supplied_key_full_recovery':True,'wrong_reader_face_rejected':True,'plant_physical_encode_decode_characters':1027,'positive':{k:v for k,v in positive.items() if k!='key'},'negative':{k:v for k,v in negative.items() if k!='key'},'unknown_search_completeness_claim':False})
clock('stage5_arbitrary_setup_checkpoint')
rows=[]
for name,S in [('plant',p['S']),('null',null)]:
    clock('stage5_arbitrary_'+name+'_before',reserve=1800)
    z=run(S,'lazy_unknown_'+name,plan['seconds_each'])
    row={k:v for k,v in z.items() if k!='key'};row['case']=name
    if z['found'] and name=='plant':row['correct_share']=sum(a==b for s,t in zip(z['key']['pt'],p['pt']) for a,b in zip(s,t))/1027
    rows.append(row);save(D/'ARBITRARY_DECK_PROGRESS.json',rows)
    print(json.dumps(row),flush=True);clock('stage5_arbitrary_'+name+'_checkpoint')
deckbits=math.lgamma(84)/math.log(2);rate=math.log2(83/41)
save(D/'ARBITRARY_DECK.json',{'status':'REPORT_ONLY','geometry':'WF11','known_components':'public geometry and reader bank1..41 only; initial83-card deck and selectors unknown','seeded_plant_source':job,'deck_shuffle_seed':plan['deck_shuffle_seed'],'null_seed':plan['null_seed'],'budget_seconds_each':600,'key_bits':{'arbitrary_deck':deckbits,'selector_upper_bound':38,'total_upper_bound':deckbits+38},'heuristic_constraints':{'bits_per_tick':rate,'ticks':1027,'total_bits':1027*rate,'caveat':'counting heuristic, not independent information or a solver guarantee'},'method':'lazy initial-card assignments, exact chronological permutation updates and shared first-use selectors; physical supplied-key controls pass; first valid complete leaf would stop search','rows':rows,'no_gate_credit':True,'scope':'a cap is UNKNOWN and excludes no arbitrary-deck model'})
wide=read(D/'WIDER_TIMING.json')
description=f"Report-only wider WF sweep:1,722canonical hole/offset cells (1,599atA<=41,123degenerate cells atA<=3),1,601distinct action signatures. The known uniform-null sweep returns0keys in{wide['total_process_seconds']:.6f}process seconds over{wide['total_nodes']:,}visits. A conditional scaling proxy from the original WF cells gives{wide['conditional_Eye_cost_proxies']['protected']['median_seconds']:.3f}seconds at the protected-null median; it is not a guarantee for Eye data or new widths. "
description+=f"The arbitrary-deck search adds{deckbits:.3f}deck bits plus at most38selector bits. The rough constraint count is{rate:.6f}bits/tick,{1027*rate:.3f}over1027ticks, without an independence claim. "
for row in rows:description+=f"On the {row['case']}, the600-second search {'found a physically valid full key' if row['found'] else 'capped without a full key'} after{row['process_seconds']:.3f}seconds; maximum consistent trie progress{row['maximum_consistent_trie_edges']}/{row['total_trie_edges']}, body depth{row['maximum_body_depth']}, nodes{row['nodes']:,}, reader options{row['reader_options']:,}, selector options{row['selector_options']:,}. "
description+='These are bounded search diagnostics, with no gate, Eye weight, unicity or exclusion credit. No partial plaintext is projected or scored.'
save(D/'STAGE5.json',{'status':'REPORT_ONLY','narrative':description,'wide_receipt':'WIDER_TIMING.json','arbitrary_receipt':'ARBITRARY_DECK.json','Eye_bits_removed':0})
clock('stage5_arbitrary_checkpoint')
