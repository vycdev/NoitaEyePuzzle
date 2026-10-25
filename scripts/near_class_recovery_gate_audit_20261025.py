"""Post-seal independent replay, compact manifests, and closeout receipts.

Never opens evaluator truth. Gate result fractions are read only after the
separate controller has verified all eight seals and published GATE_<lang>.
"""
from __future__ import annotations
import ast
import json
import os
from pathlib import Path
import re
import subprocess
import sys
sys.dont_write_bytecode=True
import near_class_recovery_gate_20261025 as G

def replay(lang):
    G.clock('Post-seal independent physical score replay '+lang)
    assert (G.OUT/f'GATE_{lang}.json').exists()
    inputs=G.read(G.OUT/f'INPUTS_{lang}.json');model=G.np.fromfile(G.GEN/'development'/f'lm_{lang}.f32','<f4');a=len(G.alpha(lang));rows=[]
    for row in inputs['cases']:
        ident=row['id'];seal=G.read(G.OUT/f'SEAL_{ident}.json');assert G.pin(G.ROOT/seal['output']['path'])==seal['output'];v=G.read(G.ROOT/seal['output']['path']);k=v['key'];r=k['read'];s=k['S'];ts=k['transpositions'];nums=list(map(int,(G.ROOT/row['input']['path']).read_text().split()));n,aa,m=nums[:3];assert aa==a;lengths=nums[3:3+m];ix=3+m;ct=[]
        for ln in lengths:ct.append(nums[ix:ix+ln]);ix+=ln
        cps={}
        for i in range(m):
            for j in range(i):
                q=0
                while q<min(lengths[i],lengths[j]) and ct[i][q]==ct[j][q]:q+=1
                cps[i,j]=q
        decoded=[];repairs=prefixes=0;lm=0.
        for i,c in enumerate(ct):
            deck=list(range(n));p=[];h=[a-1]*3;prefix=True
            for t,label in enumerate(c):
                slot=deck.index(label);letter=r.index(slot) if slot in r else -1;forced=None;banned=set()
                for j in range(i):
                    if t<lengths[j]:
                        if t<cps[i,j]:forced=decoded[j][t]
                        elif t==cps[i,j]:banned.add(decoded[j][t])
                context=((h[0]*a+h[1])*a+h[2])*a
                if forced is not None:letter=forced
                elif letter<0 or letter in banned:
                    scores=[(float(model[context+x])+(.35 if i and t>=32 and t<lengths[0] and decoded[0][t]==x else 0),-x,x) for x in range(a) if x not in banned];letter=max(scores)[2]
                if slot!=r[letter]:
                    deck[slot],deck[r[letter]]=deck[r[letter]],deck[slot];repairs+=1;prefix=False
                elif prefix:prefixes+=1
                p.append(letter);lm+=float(model[context+letter]);h=[h[1],h[2],letter];x,y=ts[letter]
                deck=[deck[s[y if q==x else x if q==y else q]] for q in range(n)]
            decoded.append(p)
        template=0.
        for i in range(1,m):
            best=0.
            for shift in range(-24,25):
                pairs=[(decoded[i][t],decoded[0][t+shift]) for t in range(32,lengths[i]) if 32<=t+shift<lengths[0]]
                if len(pairs)>=32:best=max(best,sum(x==y for x,y in pairs)-len(pairs)/a)
            template+=best
        score=lm-12*repairs+.8*template
        assert decoded==v['plaintext'] and repairs==v['repairs'] and prefixes==v['valid_prefix_sum']
        assert abs(lm-v['language_log_probability'])<1e-7 and abs(score-v['score'])<1e-7 and abs(template-v['template_score'])<1e-7
        rows.append(dict(id=ident,characters=sum(lengths),repairs=repairs,score_error=abs(score-v['score']),language_error=abs(lm-v['language_log_probability']),exact_reencryption=G.physical(k,decoded)==ct))
    G.put(G.OUT/f'INDEPENDENT_REPLAY_{lang}.json',dict(created_utc=G.stamp(),status='PASS',rows=rows,characters=sum(r['characters'] for r in rows),method='Independent Python physical deck, repairs, opening constraints, Float32 ngram table, template alignment and complete objective; no evaluator truth opened.'))
    print(json.dumps(G.read(G.OUT/f'INDEPENDENT_REPLAY_{lang}.json')),flush=True)

def show(lang):
    assert (G.OUT/f'GATE_{lang}.json').exists()
    for row in G.read(G.OUT/f'INPUTS_{lang}.json')['cases']:
        ident=row['id'];seal=G.read(G.OUT/f'SEAL_{ident}.json');v=G.read(G.ROOT/seal['output']['path']);a=G.alpha(lang)
        print(ident+' repairs='+str(v['repairs']))
        for p in v['plaintext']:print(''.join(a[x] for x in p))

def check_inputs(lang):
    # No evaluator truth or solver output is read here.
    inp=G.read(G.OUT/f'INPUTS_{lang}.json');rows=[]
    for row in inp['cases']:
        p=G.ROOT/row['input']['path'];assert G.pin(p)==row['input'];v=list(map(int,p.read_text().split()));n,a,m=v[:3];lengths=v[3:3+m];at=3+m;ct=[]
        for ln in lengths:ct.append(v[at:at+ln]);at+=ln
        assert n==83 and a==len(G.alpha(lang)) and m==9 and lengths==G.LENGTHS and at==len(v)
        assert G.pairs(ct)==G.PREFIX and all(all(x!=y for x,y in zip(c,c[1:])) for c in ct)
        assert all(0<=x<83 for c in ct for x in c)
        rows.append(dict(id=row['id'],characters=sum(lengths),no_doubles=True,exact_opening_geometry=True,labels=len(set(x for c in ct for x in c))))
    G.put(G.OUT/f'INPUT_AUDIT_{lang}.json',dict(created_utc=G.stamp(),status='PASS',rows=rows,truth_access=False,scope='Independent numeric packet/hash/length/range/opening/no-double audit only.'))
    print(lang+' independent input audit passes',flush=True)

def finish():
    G.clock('Research complete: preservation, sources, manifests and summary')
    scope=G.read(G.OUT/'SCOPE.json');preserved=[]
    for p in scope['historical_pins']:assert G.pin(G.ROOT/p['path'])==p;preserved.append(p)
    gates={lang:G.read(G.OUT/f'GATE_{lang}.json') for lang in ['en','fi'] if (G.OUT/f'GATE_{lang}.json').exists()}
    for lang,gate in gates.items():
        protocol=G.read(G.OUT/f'FREEZE_{lang}.json')
        for p in protocol['pins']:assert G.pin(G.ROOT/p['path'])==p
        assert (G.OUT/f'INDEPENDENT_REPLAY_{lang}.json').exists()
    pooled=G.read(G.OUT/'SOURCE_fi.json') if 'fi' in gates else None
    if pooled:
        assert G.pin(G.ROOT/pooled['builder']['path'])==pooled['builder']
        assert G.pin(G.ROOT/pooled['corpus_commitment']['path'])==pooled['corpus_commitment']
    clockrows=[json.loads(s) for s in (G.OUT/'CLOCK.jsonl').read_text().splitlines()];now=clockrows[-1]
    G.put(G.OUT/'PRESERVATION.json',dict(created_utc=G.stamp(),status='PASS',historical_pins=preserved,frozen_sources_unchanged=True,truth_exposure='No answer access by native solver. Evaluation after all8outputs sealed separately for each language. Full output text reviewed after gate reveal; evaluator truths not used for any solver change.',private_or_historical_answers_accessed=False,eye_input_opened=(G.OUT/'EYE_SEAL.json').exists(),game_saves_login_contact_external_posts_other_process_intervention_settings_power_or_event_logs=False))
    G.put(G.OUT/'TIMING.json',dict(created_utc=G.stamp(),start_utc=G.START,finish_utc=G.stamp(),budget_seconds=G.MAX_ACTIVE,active_elapsed_seconds=now['active_seconds'],sleep_gap_seconds=now['sleep_gap_seconds'],sleep_gaps=[r for r in clockrows if r['new_gap_seconds']>0],clock='UTC plus QueryUnbiasedInterruptTime; all awake elapsed time including orchestration counted. Native case budget uses same sleep-excluding clock.',within_budget=now['active_seconds']<G.MAX_ACTIVE))
    manifest=[G.pin(p) for p in sorted(G.GEN.rglob('*')) if p.is_file()]
    G.put(G.OUT/'GENERATED_MANIFEST.json',dict(created_utc=G.stamp(),files=manifest,total_bytes=sum(p['bytes'] for p in manifest),scope='Only this newly owned generated directory enumerated; no historical results/raw/truth/scratch search.'))
    G.put(G.OUT/'SUMMARY.json',dict(created_utc=G.stamp(),gates=gates,eyes_run=(G.OUT/'EYE_SEAL.json').exists(),total_blind_cases=sum(len(g['plants'])+len(g['nulls']) for g in gates.values()),total_solver_evaluations=sum(r['evaluations'] for g in gates.values() for r in g['plants']+g['nulls']),total_solver_proposals=sum(r['proposals'] for g in gates.values() for r in g['plants']+g['nulls']),total_solver_seconds=sum(r['seconds'] for g in gates.values() for r in g['plants']+g['nulls']),active_elapsed_seconds=now['active_seconds'],sleep_gap_seconds=now['sleep_gap_seconds'],verdict='Failed gates are UNKNOWN for model exclusion; corrected diagnostic text is not a recovered decrypt.'))
    print(json.dumps(G.read(G.OUT/'SUMMARY.json')),flush=True)

if __name__=='__main__':
    stage=sys.argv[1]
    if stage in ['replay','show','check_inputs']:globals()[stage](sys.argv[2])
    elif stage=='finish':finish()
    else:raise ValueError(stage)
