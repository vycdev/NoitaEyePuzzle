"""Separate literal ciphertext counter and inverse-position supplied-key checks."""
import collections
import importlib.util
import json
import math
from fractions import Fraction
from pathlib import Path
from run import G, OUT, HB, rows, read, save, verify, threshold, checkpoint

def recount(S):
    trimmed=[s[o:] for s,o in zip(S,[24,24,24,5,9,5,20,20,20])]
    numerator=Fraction(0)
    for omitted in [(0,1,2),(3,4),(5,),(6,7,8)]:
        train=collections.Counter(a for i,s in enumerate(trimmed) if i not in omitted for a in s)
        ordered=sorted([train[a] for a in range(83)],reverse=True)
        cut=ordered[40];high=sum(n>cut for n in ordered);ties=ordered.count(cut)
        # Count each heldout occurrence directly, without primary histograms.
        for i in omitted:
            for a in trimmed[i]:
                if train[a]>cut:numerator+=1
                elif train[a]==cut:numerator+=Fraction(41-high,ties)
    return numerator,float(numerator)/876-41/83

def scatter_fixed(k,S):
    inv=[]
    for action in k['actions']:
        row=[0]*83
        for dst,src in enumerate(action):row[src]=dst
        inv.append(row)
    read={site:a for a,site in enumerate(k['read'])};out=[]
    for body in S:
        location=[0]*83
        for site,label in enumerate(k['deck']):location[label]=site
        plain=[]
        for c in body:
            a=read[location[c]];plain.append(a)
            location=[inv[a][site] for site in location]
        out.append(plain)
    return out

def scatter_hb(k,S,hb):
    readers=k['read'];bank=set(readers);fav=set(k['favorites']);out=[]
    inv=[0]*83
    for dst,src in enumerate(k['S']):inv[src]=dst
    for body in S:
        deck=k['deck'][:];last=-1;phase=1;plain=[]
        for t,c in enumerate(body):
            if last>=0 and deck.index(last) in bank:
                i=deck.index(last);j=next(j for j in range(83) if j not in bank)
                deck[i],deck[j]=deck[j],deck[i]
            a=next(a for a,p in enumerate(readers) if deck[p]==c);plain.append(a)
            nxt=[0]*83
            for src,v in enumerate(deck):nxt[inv[src]]=v
            deck=nxt;r=hb.transition_rng(k['trial'],phase,t)
            for x,base in k['pairs'][a]:
                quantile=(base-(base>x)+(r.draw(1000000000)+.5)/1e9)/82
                weights=[(y,math.exp(1.6*((x in bank)-(y in bank))*((deck[y] in fav)-(deck[x] in fav))))
                         for y in range(83) if y!=x]
                target=quantile*sum(w for _,w in weights);chosen=weights[-1][0]
                for y,w in weights:
                    target-=w
                    if target<=0:chosen=y;break
                deck[x],deck[chosen]=deck[chosen],deck[x]
            phase=(phase*1664525+a+1013904223)&0xffffffff;last=c
        out.append(plain)
    return out

def main():
    checkpoint('synthetic_audit_before');verify();tau=threshold()
    assert read('FAMILY.json')['passed']
    checked=0;maxerr=0.;renamings=0;decode_counts=collections.Counter()
    hb_spec=importlib.util.spec_from_file_location('hb_independent_inputs',HB/'replay_step119.py')
    hb=importlib.util.module_from_spec(hb_spec);hb_spec.loader.exec_module(hb)
    for stage,packet_name in [('calibration','calibration_packets.jsonl'),('pilot','pilot_packets.jsonl'),('family','family_complete_packets.jsonl')]:
        packets=rows(G/packet_name);es=rows(G/(stage+'_scores.jsonl'))
        assert len(packets)==len(es)
        for i,(x,e) in enumerate(zip(packets,es)):
            hits,value=recount(x['S']);err=abs(value-e['T']);maxerr=max(maxerr,err)
            assert str(hits)==e['heldout_hits'] and err<=1e-12
            assert (value>tau)==(e['T']>tau);checked+=1
            if i<16:
                h2,v2=recount([[(5*a+7)%83 for a in b] for b in x['S']])
                assert h2==hits and v2==value;renamings+=1
            label=x['family']+'_'+x['source']
            if decode_counts[label]<4:
                recovered=scatter_hb(x['key'],x['S'],hb) if x['family']=='Hb' else scatter_fixed(x['key'],x['S'])
                assert recovered==x['pt'];decode_counts[label]+=1
    save('AUDIT.json',dict(passed=True,literal_scores=checked,max_score_error=maxerr,
         exact_rational_hits=True,all_flags_match=True,renaming_checks=renamings,
         supplied_key_scatter_decodes=dict(decode_counts),
         supplied_key_scatter_characters=1027*sum(decode_counts.values()),eye_reads=0,
         independence='separate scalar counter and scatter state; same executor; Hb causal RNG shared with step119'))
    checkpoint('synthetic_audit_after');print(json.dumps(read('AUDIT.json')))

if __name__=='__main__':main()
