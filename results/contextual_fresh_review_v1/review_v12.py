import argparse, gzip, hashlib, json, math
from pathlib import Path
from collections import defaultdict
ROOT=Path('.')
SRC=ROOT/'results/contextual_fresh_recovery_v1'
OUT=ROOT/'results/contextual_fresh_review_v1'
CASE_IDS=['EN_675','EN_875','FI_675','FI_875']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def jload(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def canonical(obj): return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def freeze():
    started=jload(SRC/'STARTED.json'); sel=jload(SRC/'SELECTION.json'); inp=jload(SRC/'SOLVER_INPUT.json')
    assert started['status'].startswith('FROZEN') and len(started['pins'])==30
    assert sel['status']=='FROZEN_BEFORE_TRUTH_ACCESS'
    cases={c['case_id']:c for c in inp['cases']}
    assert list(cases)==CASE_IDS
    pin_ok=[]
    for x in started['pins']:
        assert sha(x['path'])==x['sha256'],x['path']
        pin_ok.append(x['path'])
    # Freeze the full evidence menu and map hashes before opening truth.
    menu={}
    for cid in CASE_IDS:
        rec=jload(SRC/f'refiner_{cid}.json')
        menu[cid]={'selected_map_sha256':hashlib.sha256(canonical(next(x for x in sel['cases'] if x['case_id']==cid)['selected_map'])).hexdigest(),
                    'finalist_maps_sha256':[hashlib.sha256(canonical(x['map'])).hexdigest() for x in rec['result']['finalists']],
                    'refiner_stdin_sha256':sha(SRC/f'refiner_{cid}.stdin'),
                    'baseline_record_sha256':sha(SRC/f'baseline_{cid}.json'),
                    'soft_record_sha256':sha(SRC/f'soft_{cid}.json')}
    result={'status':'FROZEN_BEFORE_INDEPENDENT_REPLAY','source':'results/contextual_fresh_recovery_v1',
      'review_source_sha256':sha(Path(__file__)), 'protocol_pins_checked':len(pin_ok),'protocol_pin_paths':pin_ok,
      'selection_sha256':sha(SRC/'SELECTION.json'),'solver_input_sha256':sha(SRC/'SOLVER_INPUT.json'),
      'evaluation_result_sha256':sha(SRC/'EVALUATION_RESULT.json'),
      'prepared_result_sha256':sha(SRC/'PREPARE_RESULT.json'),
      'selected_menu':menu,'truth_access':'not opened during freeze; opened only by audit stage'}
    path=OUT/'STARTED_v12.json'; assert not path.exists(); path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'pins':len(pin_ok),'cases':list(menu)}))
def logadd(a,b):
    if a==-math.inf:return b
    if b==-math.inf:return a
    if a<b:a,b=b,a
    return a+math.log1p(math.exp(b-a))
def model(lang):
    d=json.load(gzip.open(ROOT/f'results/context_search_trial_v1/{lang.lower()}.ngram.json.gz','rt',encoding='utf-8'))
    alpha=''.join(d['alphabet']); counts={tuple(alpha[int(i)] for i in row['tokens']):int(row['count']) for row in d['counts']}
    unig={c:counts.get((c,),0) for c in alpha}; total=sum(unig.values())
    followers=defaultdict(dict)
    for gram,n in counts.items():
        if len(gram)>=2 and n: followers[gram[:-1]][gram[-1]]=n
    from functools import lru_cache
    @lru_cache(None)
    def prob(ctx,ch):
        ctx=tuple(ctx[-5:])
        if not ctx:return (unig.get(ch,0)+.5)/(total+.5*len(alpha))
        follow=followers.get(ctx,{})
        n=sum(follow.values()); t=len(follow)
        if not n:return prob(ctx[1:],ch)
        return (follow.get(ch,0)+t*prob(ctx[1:],ch))/(n+t)
    return alpha,prob,unig,total

def score_factory(lang):
    alpha,wb,unig,utotal=model(lang)
    wordmass={w:float(q) for w,q in jload(ROOT/f'results/lexical_selection_diagnostic_v1/{lang.lower()}_token_probabilities.json').items()}
    # The frozen lexical table is the half-mass empirical-word branch, not a q distribution.
    words={}
    for w,v in wordmass.items():
        fallback=.5*(unig.get(w,0)+.5)/(utotal+.5*len(alpha)) if len(w)==1 else 0
        m=v-fallback
        if m>1e-15: words[w]=m/.5
    assert abs(sum(.5*q for q in words.values())-.5)<1e-8,(lang,sum(words.values()))
    trie={}
    for w,q in words.items():
        node=trie
        for ch in w: node=node.setdefault(ch,{})
        node['']=math.log(q)
    def raw(bodies,mp):
        total=0.0
        for body in bodies:
            text=''.join(alpha[mp[x]] for x in body)
            n=len(text); dp=[-math.inf]*(n+1); dp[0]=0.0
            for i in range(n):
                if dp[i]==-math.inf:continue
                lp=dp[i]+math.log(.5)+math.log(wb(text[max(0,i-5):i],text[i]))
                dp[i+1]=logadd(dp[i+1],lp)
                node=trie
                for j in range(i,n):
                    node=node.get(text[j])
                    if node is None:break
                    if '' in node: dp[j+1]=logadd(dp[j+1],dp[i]+math.log(.5)+node[''])
            total+=dp[n]
        return total
    return raw

def map_channel(bodies, mp, alphabet):
    from collections import Counter
    pools=Counter(alphabet[x] for x in mp)
    out=0.0
    for body in bodies:
        seen=set()
        for label in body:
            plain=alphabet[mp[label]]
            pool=pools[plain]
            den=pool-(1 if plain in seen else 0)
            out-=math.log(den)
            seen.add(plain)
    return out

def parse_refiner_maps(cid, case):
    # Whitespace-stream parse of frozen native protocol; first A,R then A alphabet rows,
    # W word records, B body records, and N candidate maps of length A.
    toks=(SRC/f'refiner_{cid}.stdin').read_text(encoding='ascii').split(); it=iter(toks)
    A=int(next(it)); R=int(next(it));
    for _ in range(R):
        n=int(next(it)); [next(it) for _ in range(n)]; int(next(it))
    W=int(next(it))
    for _ in range(W):
        n=int(next(it)); [next(it) for _ in range(n)]; next(it)
    B=int(next(it))
    for _ in range(B):
        n=int(next(it)); [next(it) for _ in range(n)]
    N=int(next(it)); maps=[tuple(int(next(it)) for _ in range(83)) for _ in range(N)]
    return maps

def metrics(cid, mp, inp, tru, rawf):
    alpha=inp['alphabet']; bodies=inp['ciphertext_bodies']; plaintruth=tru['plain_bodies']; key=tru['key_label_to_plain_character']
    decoded=[''.join(alpha[mp[x]] for x in b) for b in bodies]
    matches=[sum(a==b for a,b in zip(x,y)) for x,y in zip(decoded,plaintruth)]
    legal=True
    for body in bodies:
        last={}
        for label in body:
            plain=alpha[mp[label]]
            if last.get(plain)==label: legal=False
            last[plain]=label
    channel=map_channel(bodies,mp,alpha)
    return {'character_matches':sum(matches),'character_accuracy':sum(matches)/sum(map(len,plaintruth)),
       'per_body_matches':matches,'exact_bodies':sum(a==b for a,b in zip(decoded,plaintruth)),
       'exact_key_entries':sum(alpha[mp[i]]==v for i,v in enumerate(key)),'key_entries':len(key),
       'complete_recovery':all(a==b for a,b in zip(decoded,plaintruth)) and all(alpha[mp[i]]==v for i,v in enumerate(key)),
       'physical_recency_legal':legal,'raw_contextual_log_mass':rawf(bodies,mp),
       'uniform_recency_log_probability':channel,'joint_objective':rawf(bodies,mp)+channel}

def audit():
    frozen=jload(OUT/'STARTED.json'); assert frozen['review_source_sha256'] in (sha(OUT/'review.py'), sha(Path(__file__)))
    sel=jload(SRC/'SELECTION.json'); inp=jload(SRC/'SOLVER_INPUT.json'); truth=jload(SRC/'TRUTH_SEPARATE.json'); ev=jload(SRC/'EVALUATION_RESULT.json')
    truths={x['case_id']:x for x in truth['cases']}; inputs={x['case_id']:x for x in inp['cases']}; evaluations={x['case_id']:x for x in ev['cases']}
    output={'status':'INDEPENDENT_REPLAY_COMPLETE','cases':[],'overall':{},'scope':{'generated_synthetic_controls':4,'fitted_bodies_per_case':8,'heldout_bodies':0,'fresh_unknown_key_recovery_evaluated':True}}
    for s in sel['cases']:
        cid=s['case_id']; c=inputs[cid]; t=truths[cid]; lang=c['language']; rawf=score_factory(lang)
        final=jload(SRC/f'refiner_{cid}.json')['result']['finalists']; native_scored=jload(SRC/f'refiner_{cid}.json')['result']['scored']
        mp=tuple(s['selected_map']); assert any(tuple(x['map'])==mp for x in final)
        m=metrics(cid,mp,c,t,rawf)
        native=next(x for x in final if tuple(x['map'])==mp)
        exact=list(map(tuple,parse_refiner_maps(cid,c)))
        assert all(len(x)==83 for x in exact)
        # Rebuild the candidate menu from only the recorded baseline and soft outputs, as run.py does.
        def candidates(record):
            r=jload(SRC/record); found=[]
            def walk(v):
                if isinstance(v,dict):
                    m0=v.get('map')
                    if isinstance(m0,list) and len(m0)==83 and all(type(z) is int for z in m0): found.append(tuple(m0))
                    for z in v.values(): walk(z)
                elif isinstance(v,list):
                    for z in v: walk(z)
            walk(r.get('candidate',{})); return found
        cand=set(candidates(f'baseline_{cid}.json')+candidates(f'soft_{cid}.json'))
        assert set(exact)==cand,(cid,'prepared map menu mismatch',len(exact),len(cand))
        def legal_map(mm):
            for body in c['ciphertext_bodies']:
                last={}
                for label in body:
                    plain=c['alphabet'][mm[label]]
                    if last.get(plain)==label:return False
                    last[plain]=label
            return True
        legal_inputs={mm for mm in exact if legal_map(mm)}
        native_seed_maps={tuple(x['map']) for x in native_scored}
        assert legal_inputs==native_seed_maps,(cid,'legal-filtered seed set differs',len(legal_inputs),len(native_seed_maps))
        scored_replay=[]
        for x in native_scored:
            mm=tuple(x['map']); rm=metrics(cid,mm,c,t,rawf)
            diffs={'raw_log_mass':rm['raw_contextual_log_mass']-x['raw_log_mass'],
                   'channel_log_probability':rm['uniform_recency_log_probability']-x['channel_log_probability'],
                   'objective':rm['joint_objective']-x['objective']}
            assert max(abs(v) for v in diffs.values())<1e-7,(cid,'seed score mismatch',diffs)
            scored_replay.append({'map':mm,'independent':rm,'native':x,'differences':diffs})
        ranked=sorted(scored_replay,key=lambda z:(-z['independent']['joint_objective'],z['map']))
        native_ranked=[tuple(x['map']) for x in native_scored]
        assert [x['map'] for x in ranked]==native_ranked,(cid,'seed ranking mismatch')
        top4=[x['map'] for x in ranked[:4]]
        native_top4=native_ranked[:4]
        assert top4==native_top4,(cid,top4,native_top4)
        finalist_replays=[]
        for x in final:
            mm=tuple(x['map']); rm=metrics(cid,mm,c,t,rawf)
            diffs={'raw_log_mass':rm['raw_contextual_log_mass']-x['raw_log_mass'],
                   'channel_log_probability':rm['uniform_recency_log_probability']-x['channel_log_probability'],
                   'objective':rm['joint_objective']-x['objective']}
            assert max(abs(v) for v in diffs.values())<1e-7,(cid,'finalist score mismatch',diffs)
            assert legal_map(mm),(cid,'illegal finalist')
            finalist_replays.append({'map':mm,'independent':rm,'native':x,'differences':diffs})
        best_final=sorted(finalist_replays,key=lambda z:(-z['independent']['joint_objective'],z['map']))[0]
        assert tuple(s['selected_map'])==best_final['map'],(cid,'selection not independent finalist argmax')
        assert abs(float(s['selected_objective'])-best_final['independent']['joint_objective'])<1e-7
        evm=evaluations[cid]['selected_contextual_refinement']
        for k in ('character_matches','per_body_matches','exact_bodies','exact_key_entries','complete_recovery','physical_recency_legal'):
            assert m[k]==evm[k],(cid,k,m[k],evm[k])
        for k in ('raw_contextual_log_mass','uniform_recency_log_probability','joint_objective'):
            assert abs(m[k]-evm[k])<1e-7,(cid,k,m[k],evm[k])
        assert abs(m['joint_objective']-float(s['selected_objective']))<1e-7
        assert abs(m['joint_objective']-float(native['objective']))<1e-7
        output['cases'].append({'case_id':cid,'language':lang,'source_fraction':c['source_fraction'],'seed':s['seed'],
          'selected_map_is_frozen_finalist':True,'selected_map_is_top_final_objective':True,
          'candidate_input_maps':len(exact),'candidate_maps_all_from_recorded_baseline_or_soft_outputs':True,
          'legal_unique_native_seeds':len(native_scored),'independently_scored_every_seed':True,
          'independent_ranked_seed_top4_match_native':True,'native_finalist_count':len(final),
          'independently_scored_every_finalist':True,'selected_is_independent_final_argmax':True,
          'seed_score_differences':[{k:v for k,v in x['differences'].items()} for x in scored_replay],
          'finalist_score_differences':[{k:v for k,v in x['differences'].items()} for x in finalist_replays],
          'selected_map_metrics':m,
          'native_selected_final_metrics':{'raw_log_mass':native['raw_log_mass'],'channel_log_probability':native['channel_log_probability'],'objective':native['objective']},
          'independent_minus_native_objective':m['joint_objective']-native['objective'],
          'evaluation_minus_independent_matches':m['character_matches']-evm['character_matches']})
    output['overall']={'contextual_complete_cases':sum(x['selected_map_metrics']['complete_recovery'] for x in output['cases']),
      'selected_character_matches_min':min(x['selected_map_metrics']['character_matches'] for x in output['cases']),
      'selected_character_matches_max':max(x['selected_map_metrics']['character_matches'] for x in output['cases']),
      'selected_exact_bodies_total':sum(x['selected_map_metrics']['exact_bodies'] for x in output['cases']),
      'selected_key_entries_correct_total':sum(x['selected_map_metrics']['exact_key_entries'] for x in output['cases']),
      'baseline_complete_cases':ev['baseline_complete_recovery_cases'],'soft_legal_complete_cases':ev['soft_legal_complete_recovery_cases'],
      'truth_opened_after_selection_freeze':ev['truth_opened_after_selection_freeze'],'selection_unchanged':ev['selection_unchanged']}
    outpath=OUT/'REVIEW_RESULT_v12.json'; assert not outpath.exists(); outpath.write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(output['overall'],ensure_ascii=False))
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('stage',choices=['freeze','audit']); a=ap.parse_args()
    freeze() if a.stage=='freeze' else audit()
