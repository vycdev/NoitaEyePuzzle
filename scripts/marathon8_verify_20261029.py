"""Verify saved Stage A controls; never generate replacements or access the Eye."""
import ast, collections, hashlib, json, subprocess
from pathlib import Path
import marathon8_card_20261029 as C

def verify():
    C.checkpoint('verification_before')
    packets=[json.loads(x) for x in (C.GEN/'controls_packets.jsonl').open()]
    rows=[json.loads(x) for x in (C.GEN/'controls_scores.jsonl').open()]
    assert len(packets)==len(rows)==384
    bytrial=collections.defaultdict(dict);keys=collections.defaultdict(set);full=[]
    for p,s in zip(packets,rows,strict=True):
        counts=collections.Counter(x for b in p['S'] for x in b);n=sum(counts.values())
        numerator=83*sum(v*v for v in counts.values())-n*n
        assert numerator/n==s['flatness'] and n==1027
        assert sum(a==b for q in p['S'] for a,b in zip(q,q[1:]))==s['doubles']
        keys[p['id']].add(p['key_hash']);bytrial[p['trial']][p['id']]=p
        if p['id']=='full':full.append({'trial':p['trial'],'integer_numerator':numerator,'denominator':n,'flatness':numerator/n})
    assert all(len(v)==128 for v in keys.values())
    for t,z in bytrial.items():
        assert len({v['source_sha'] for v in z.values()})==1
        assert z['full']['key_hash']==z['shuffled']['key_hash']
        assert all(collections.Counter(a)==collections.Counter(b) for a,b in zip(z['full']['S'],z['shuffled']['S']))
    # Reused numerical and structural function bodies are exactly the step82 AST.
    old=ast.parse((C.ROOT/'scripts/card_redteam_20261029.py').read_text())
    new=ast.parse((C.ROOT/'scripts/marathon8_card_20261029.py').read_text())
    names=['quantile','flat','midranks','rho','scalars','exact_ae','directed','noncommuting','triangles','closures','score','summarize']
    bodies=lambda tree:{n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,ast.FunctionDef)}
    ob,nb=bodies(old),bodies(new);assert all(ob[n]==nb[n] for n in names)
    card=json.loads((C.ROOT/'results/marathon7_20261029/FINGERPRINT_CARD.json').read_text());item=card['items'][0]
    upper=sorted(full,key=lambda x:x['flatness'])[124]
    summary=C.summarize([x for x in rows if x['id']=='full'])
    C.save('BOUNDARY_DIAGNOSIS.json',{'no_new_draws':True,'no_raw_eye_read':True,'card_scored_unchanged':True,'rank125':upper,'card_display':item['eye'],'card_stored_exact':item['stored_exact'],'display_minus_upper':item['eye']-upper['flatness'],'exact_equals_upper':item['stored_exact']==upper['flatness'],'diagnostic_only_exact_value_would_pass':summary['scalars']['flatness']['central95'][0]<=item['stored_exact']<=upper['flatness'],'unchanged_verdict':'FAIL; Stage A stop','interpretation':'Extra flatness failure is solely the three-decimal task display above an equal unrounded endpoint; this does not amend the frozen card or rerun the gate.','above_display':sum(x['flatness']>=item['eye'] for x in full),'equal_stored_exact':sum(x['flatness']==item['stored_exact'] for x in full)})
    # Native step64 counter: same scope8; eight saved cases, no new plants.
    binary=C.GEN/'counter';env=C.env()
    subprocess.run(['clang++','-O2','-std=c++17','scripts/marathon8_counter_20261029.cpp','-o',str(binary)],cwd=C.ROOT,env=env,check=True)
    native=[]
    for p,s in list(zip(packets,rows))[:8]:
        lines=[f"9 {len(p['H'])}"]+[str(len(b))+' '+' '.join(map(str,b)) for b in p['S']]
        for h in p['H']:
            lines.append(' '.join(map(str,[h['i'],h['j'],h['start'],h['end'],h['offset'],int(C.exact_ae(h)),len(h['arrows']),*[x for a in h['arrows'] for x in a]])))
        r=subprocess.run([str(binary),'5','20000000','8'],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=False,env=env,timeout=10)
        z=json.loads(r.stdout);assert z['relations']==s['noncommuting']
        if z['status']=='ok':assert (z['closures']>=69)==s['hits']['closures']
        else:assert z['closures']>=69 and s['hits']['closures'] is True
        native.append({'id':p['id'],'trial':p['trial'],'status':z['status'],'closures':z['closures'],'closure_threshold_matches':True,'noncommuting':z['relations'],'noncommuting_matches':True})
    C.save('SAVED_PACKET_CHECKS.json',{'synthetic_packets_checked':384,'flatness_integer_checks':384,'double_checks':384,'source_paired_trials':128,'per_body_full_shuffle_multiset_checks':1152,'distinct_key_hashes_per_arm':{k:len(v) for k,v in keys.items()},'all_pass':True,'scoring_AST_functions_identical_to_step82':names,'native_scope8_checks':native,'shuffled_roundtrip_scope':'Checks occur on original full ciphertext before shuffling. Shuffled outputs are negative controls, not claimed decryptions.','distinct_supplied_key_packets':256,'codec_roundtrip_invocations_including_repeated_full':384,'total_roundtrip_characters_including_repeated_full':394368})
    C.checkpoint('verification_after')

if __name__=='__main__':verify()
