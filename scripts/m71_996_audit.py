"""Independent receipts, source, physical replay and call/key recount.

No production model, census wrapper or numerical library is imported. Eye
domains are never searched again. Saved coverage intervals/histograms and
sealed outputs are checked; synthetic witnesses get separate physical replay.
"""
from m71_996_common import *
import m71_996_reference as V
from fractions import Fraction
DOMAIN=82*83*83
def lcp(a,b): return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def kernel(a): return tuple(tuple(i for i,y in enumerate(a) if y==x) for x in a)
def facts(ct,src):
    count=[sum(b.count(x) for b in ct) for x in range(83)]
    numerator=sum((83*n-1027)**2 for n in count)//83
    assert numerator==83*sum(n*n for n in count)-1027**2
    copies=[kernel(ct[i][s:s+n])==kernel(ct[j][t:t+n]) for i,s,j,t,n in src['pairs']]
    forks=sum(lcp(ct[i],ct[j])==n for i,j,n in TREE)
    doubles=sum(row[t-1]==row[t] for row in ct for t in range(1,len(row)))
    checks=dict(shifted_isomorphs=sum(copies)>=16,opening_forks=forks==36,no_adjacent_doubles=doubles==0,all_83_labels=all(count),flatness=0<=numerator<=159644)
    return dict(checks=checks,compatible=all(checks.values()),shifted_copies=sum(copies),opening_forks=forks,doubles=doubles,labels=sum(n>0 for n in count),flatness_numerator=numerator,histogram=count)
def special(j,key,plaintext):
    """Independent literal implementations of the five rejected non-scalars."""
    multiplier,reset,bias=V.params(key); out=[]
    alpha='abcdefghijklmnopqrstuvwxyzäöå '; priority=' etaoinshrdlucmfwypvbgkjqxzäöå'
    counts={a:2+(alpha[a] in priority[:23]) for a in range(30)}
    starts={a:sum(counts[k] for k in range(a)) for a in range(30)}
    for bi,row in enumerate(plaintext):
        state=reset; velocity=1; phase=reset%3; occurrence=0; wrap=reset%2; wheel=reset%81
        used={a:0 for a in range(30)}; body=[]
        for ti,a in enumerate(row):
            if j==2:
                letter=(a+reset//3)%27
                raw=letter*3+phase
                if letter==26:
                    if phase!=2 and (occurrence+multiplier)%2==1: raw=81+phase
                    occurrence+=1
                phase=(phase+1)%3; y=(raw*multiplier+bias)%83
            elif j==5:
                digit=(reset+a+used[a])%counts[a]
                y=((starts[a]+digit)*multiplier+bias)%83; used[a]+=1
            elif j==6:
                velocity=(velocity+multiplier*(a+1))%83
                displacement=1 if velocity==0 else velocity
                state=(state+displacement)%83; y=(state*state*state+bias)%83
            elif j==10:
                previous=body[-1] if body else None; visited={}
                while True:
                    if state in visited:
                        return None,dict(body=bi,position=ti,letter=a,repeated_state=state,period=len(visited)-visited[state],reason='A repeated projective state while every projected glyph equals the previous glyph proves no emission can terminate.')
                    visited[state]=len(visited)
                    if state==83: state=multiplier
                    else:
                        denominator=(state+a+1)%83
                        state=83 if denominator==0 else (multiplier+pow(denominator,81,83))%83
                    y=((0 if state==83 else state)+bias)%83
                    if y!=previous: break
            elif j==11:
                total=wheel+1+(multiplier*(a+1)%27)
                if total>80: raw=81+wrap; wrap=1-wrap
                else: raw=total
                wheel=total%81; y=(raw+bias)%83
            else: raise ValueError(j)
            body.append(y)
        out.append(body)
    return out,None
def check_null(parent,null,cert,extra=()):
    p=flatten(parent); n=flatten(null); fixed=set(); mask=set()
    for b,length in enumerate(OPEN): fixed.update(range(OFF[b],OFF[b]+length+1))
    spans=[(h['i'],h['s'],h['j'],h['u'],h['n']) for h in cert['blocks']]+list(extra)
    for i,s,j,t,length in spans:
        assert kernel(parent[i][s:s+length])==kernel(parent[j][t:t+length])
        assert kernel(null[i][s:s+length])==kernel(null[j][t:t+length])
        for b,start in [(i,s),(j,t)]:
            mask.update(range(OFF[b]+start,OFF[b]+start+length))
            for at in [start-1,start+length]:
                if 0<=at<L[b]: fixed.add(OFF[b]+at)
    permutation=cert['permutation']; assert sorted(permutation)==list(range(83))
    assert all(n[at]==p[at] for at in fixed)
    assert all(n[at]==permutation[p[at]] for at in mask)
    assert set(n)==set(range(83))
    assert all(sorted(a)==sorted(b) for a,b in zip(parent,null))
    assert all(x!=y for row in null for x,y in zip(row,row[1:]))
    assert all(lcp(parent[i],parent[j])==lcp(null[i],null[j]) for i,j in itertools.combinations(range(9),2))
    changed=sum(a!=b for a,b in zip(p,n)); free=set(range(1027))-fixed-mask
    changed_free=sum(p[at]!=n[at] for at in free)
    assert changed>=30 and changed_free>=max(1,len(free)//10)
    assert cert['parent_sha256']==digest(parent) and cert['null_sha256']==digest(null)
    assert changed==cert['changed_positions'] and changed_free==cert['changed_free']
    return dict(changed=changed,changed_free=changed_free,free=len(free),blocks=len(cert['blocks']))
def check_output(z,expected_ranges):
    cursor=0; hits=[]; count=0
    for lo,hi in expected_ranges:
        position=lo
        while cursor<len(z['rows']) and position<hi:
            r=z['rows'][cursor]; cursor+=1
            assert r['begin']==position and r['requested_end']<=hi
            assert r['end']==r['requested_end'] and r['complete']
            assert r['seed_count']==r['end']-r['begin']
            assert sum(r['depth_histogram'].values())==r['seed_count']
            assert r['depth_histogram'].get('1027',0)==len(r['hits'])
            assert all(r['begin']<=h<r['end'] for h in r['hits'])
            count+=r['seed_count']; hits.extend(r['hits']); position=r['end']
        assert position==hi
    assert cursor==len(z['rows']) and z['hits']==hits and len(set(hits))==len(hits)
    assert z['complete'] and count==sum(b-a for a,b in expected_ranges)
    return count
def main():
    results={}; screen=[]; projected_cycles=[]; source_chars=0
    for row in read(R/'SCREEN996.json')['rows']:
        j=row['index']
        for p in row['plants']:
            name=f'screen_{j:02d}_{p["index"]}'; a=read(G/'answers'/f'{name}.json'); src=a['source']
            source_chars+=V.source_replay(src)
            assert a['key']==random.Random(996110000+10*j+p['index']).randrange(DOMAIN)
            if j in V.SCALAR: ct=V.encode(j,a['key'],src['plaintext']); cycle=None
            else: ct,cycle=special(j,a['key'],src['plaintext'])
            if ct is None:
                assert j==10 and not p['facts']['compatible']; projected_cycles.append(dict(name=name,witness=cycle)); continue
            saved=read(G/'inputs'/f'{name}.json')['ciphertext']; assert ct==saved
            f=facts(ct,src)
            for k,v in f.items(): assert v==p['facts'][k], (name,k)
            screen.append(dict(name=name,compatible=f['compatible'],copies=f['shifted_copies'],labels=f['labels'],flatness_numerator=f['flatness_numerator']))
    results['screen']=dict(replayed=len(screen),projective_cycles_proved=projected_cycles,independent_facts_agree=True,all_source_windows_verified=True)
    allcalls=[]; null_checks=[]; physical_survivors=0; equivalence_witnesses=0; grades=[]
    for kind in ['pilot','gate']:
        gen=read(R/f'{kind.upper()}_GENERATED996.json'); seal=read(R/f'{kind.upper()}_OUTPUT_SEAL996.json')
        assert all(sha(ROOT / s['path'])==s['sha256'] for s in seal['rows'])
        recorded=read(R/f'{kind.upper()}996.json'); by_name={g['name']:g for r in recorded['rows'] for g in r['grades']}
        for p in gen['plan']:
            name=p['name']; j=p['proposal']; inp=read(G/'inputs'/f'{name}.json'); z=read(G/'outputs'/f'{name}.json')
            visited=check_output(z,[[0,DOMAIN]])
            assert z['input_sha256']==digest(inp['ciphertext']) and z['selected_key']==(min(z['hits']) if z['hits'] else None)
            allcalls.append(dict(name=name,kind=kind+'_'+p['kind'],proposal=j,keys=visited,legal=len(z['hits']),seconds=z['seconds']))
            if p['kind']=='null': assert not z['hits']; continue
            answer=read(G/'answers'/f'{name}.json'); src=answer['source']; source_chars+=V.source_replay(src)
            base=996200000 if kind=='pilot' else 996300000
            assert answer['key']==random.Random(base+10000+10*j+int(name.rsplit('_',1)[1])).randrange(DOMAIN)
            assert V.encode(j,answer['key'],src['plaintext'])==inp['ciphertext']
            for key,ph in zip(z['hits'],z['survivor_plaintext_hashes']):
                plaintext=V.decode(j,key,inp['ciphertext']); assert plaintext is not None
                assert digest(plaintext)==ph and V.encode(j,key,plaintext)==inp['ciphertext']; physical_survivors+=1
            selected=z['selected_plaintext']; assert V.decode(j,z['selected_key'],inp['ciphertext'])==selected
            correct=sum(a==b for a,b in zip(flatten(src['plaintext']),flatten(selected)))
            g=by_name[name]; assert g['correct']==correct and g['reencryption'] and g['qualifies']
            alt=[b[:] for b in src['plaintext']]
            for body in alt: body[0]=(body[0]+1)%(30 if j in (3,4,9) else 27)
            assert V.encode(j,g['nontrivial_plaintext_equivalence_witness']['key'],alt)==inp['ciphertext']; equivalence_witnesses+=1
            grades.append(dict(name=name,correct=correct,exact=correct==1027,keys=len(z['hits'])))
        for c in read(R/f'{kind.upper()}_NULL_CERTIFICATES996.json')['rows']:
            parent=read(G/'inputs'/f'{c["parent"]}.json')['ciphertext']; null=read(G/'inputs'/f'{c["name"]}.json')['ciphertext']
            src=read(G/'answers'/f'{c["parent"]}.json')['source']
            null_checks.append(dict(name=c['name'],**check_null(parent,null,c['independent'],src['pairs'])))
        clock('audit_synthetic_checkpoint',cohort=kind,physical_survivors=physical_survivors)
    # Actual input is authenticated solely for retained-null checks. There is
    # no new decode, key-domain scan, scoring or parameter fitting on the eyes.
    assert sha(G/'EYE_INPUT.json')==PACKET_SHA
    eye=read(G/'EYE_INPUT.json')['ciphertext']
    for c in read(R/'EYE_NULL_CERTIFICATES996.json')['rows']:
        null=read(G/'inputs'/f'{c["name"]}.json')['ciphertext']
        assert c['seed']==996900000+4*c['proposal']+int(c['name'].rsplit('_',1)[1])
        null_checks.append(dict(name=c['name'],**check_null(eye,null,c['independent'])))
    for c in read(R/'EYE_CALLS996.json')['calls']:
        z=read(G/'outputs'/f'{c["name"]}.json'); count=check_output(z,[[0,DOMAIN]])
        assert not z['hits'] and count==c['seed_count'] and c['complete']
        allcalls.append(dict(name=c['name'],kind=c['kind'],proposal=c['proposal'],keys=count,legal=0,seconds=z['seconds']))
    eye_seal=read(R/'EYE_OUTPUT_SEAL996.json')
    assert all(sha(ROOT / s['path'])==s['sha256'] for s in eye_seal['rows'])
    for c in read(R/'CONTROLS996.json')['rows']:
        z=read(G/'outputs'/f'{c["name"]}.json'); a,b=c['range']
        assert z['seed_count']==b-a and sum(z['depth_histogram'].values())==b-a and z['complete']
        assert z['hits']==c['keys']
        allcalls.append(dict(name=c['name'],kind='finite_control',proposal=c['proposal'],keys=b-a,legal=len(z['hits']),seconds=z['seconds']))
    by_kind={k:dict(calls=sum(c['kind']==k for c in allcalls),keys=sum(c['keys'] for c in allcalls if c['kind']==k),legal=sum(c['legal'] for c in allcalls if c['kind']==k)) for k in sorted({c['kind'] for c in allcalls})}
    gate=read(R/'GATE996.json'); actual=read(R/'EYE_RESULTS996.json')
    assert all(r['label']=='GATE_PASS' and r['qualifying']==4 for r in gate['rows'])
    assert [r['proposal'] for r in gate['rows']]==[r['proposal'] for r in actual['rows']]
    assert all(r['label']=='EYE_EMPTY' and r['eye_calls']==1 for r in actual['rows'])
    for f in ['GATE_FREEZE996.json','EYE_FREEZE996.json']:
        freeze=read(R/f)
        assert all(sha(ROOT/p)==h for p,h in freeze['files'].items())
        assert all(sha(ROOT/p)==v['sha256'] for p,v in freeze['binaries'].items())
    assert read(R/'SOURCE_SUPPLEMENT996.json')['label']=='PASS'
    plan=read(R/'GATE_SOURCE_PLAN996.json'); ids=set(plan['excluded_ids']); hashes=set(plan['excluded_hashes'])
    for book in read(R/'GATE_SOURCES996.json')['rows']:
        if 'rejected' in book: continue
        assert book['book'] not in ids
        assert not hashes.intersection(book[k] for k in ['raw_sha256','normalized_sha256','collapsed_sha256'])
        path=G/'books'/f'{book["alphabet"]}_{book["book"]}.txt'
        assert sha(path)==book['normalized_sha256']
    clocks=[json.loads(s) for s in (R/'CLOCK.jsonl').read_text().splitlines()]
    times={c['stage']:c['awake_seconds'] for c in clocks}
    assert times['stage3_solve_pilot_checkpoint']<times['stage3_grade_pilot_before']
    assert times['stage3_solve_gate_checkpoint']<times['stage3_grade_gate_before']
    assert times['stage3_grade_gate_checkpoint']<times['stage4_frame_before']
    assert times['stage4_run_checkpoint']<12900
    results.update(label='PASS',calls=len(allcalls),candidate_key_visits=sum(c['keys'] for c in allcalls),by_kind=by_kind,actual_calls=by_kind['eye']['calls'],actual_key_visits=by_kind['eye']['keys'],actual_legal_keys=0,cap_count=0,matched_nulls=len(null_checks),physical_survivors=physical_survivors,equivalence_witnesses=equivalence_witnesses,source_characters_replayed=source_chars,synthetic_grades=grades,null_checks=null_checks,all_calls=allcalls,frozen_code_binary_pins_pass=True,source_freshness_pass=True,seal_order_pass=True,no_eye_search_repeated=True,native_codec_invocations_from_frozen_paths=63+12+336+24+672,scope='Independent scalar arithmetic replay, separate rejected-machine encoders and integer statistics; retained output intervals and depth histograms recount all visits. Full Eye domains are not enumerated again. Source-only and input-only separation is procedural, not independent-human blinding.')
    write(R/'RECOUNT996.json',results)
    print('RECOUNT PASS',results['calls'],'calls',results['candidate_key_visits'],'candidate-key visits;',results['actual_key_visits'],'Eye visits')
if __name__=='__main__': stage('stage5_independent_recount',main)
