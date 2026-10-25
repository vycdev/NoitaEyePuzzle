"""Independent position-state replay of the literal-bank necessary screen.

No language optimization, unknown-key fitting or broad filesystem traversal.
The bank definitions are the declared hypothesis inputs; update and frontier
representation here are inverse label positions, not the primary deck arrays.
"""
import collections, datetime as dt, hashlib, itertools, json, random, struct, sys, time
from pathlib import Path
import rapid_fire_marathon_20261025 as m

def inverse(p):
    out=[None]*83
    for i,v in enumerate(p):out[v]=i
    return tuple(out)

def replay(wire,bank,deck,slot,before):
    positions=inverse(deck)
    if before and positions[wire[0]]!=slot:return 0,False
    states={positions};length=0;invbank=[inverse(p) for p in bank]
    for c in wire[int(before):]:
        nxt=set()
        for pos in states:
            wanted=pos[c]
            for p,q in zip(bank,invbank):
                if p[slot]==wanted:nxt.add(tuple(q[x] for x in pos))
        if not nxt:return length,False
        if len(nxt)>256:return length,True
        states=nxt;length+=1
    return length,False

def fnv(s):
    acc=2166136261
    for b in s.encode():acc=((acc^b)*16777619)&0xffffffff
    return acc

def main():
    m.guard();tick=time.monotonic();started=m.utc();messages=m.eye();wire=messages['east1']['values'][1:]
    coverage=[];controls=[]
    # Standalone published recurrence vectors, with the menu's explicit seed0->1
    # normalization distinguished from an unmodified MSVC srand(0) call.
    x=1;draws=[]
    for _ in range(5):x=(214013*x+2531011)&0xffffffff;draws.append((x>>16)&32767)
    assert draws==[41,18467,6334,26500,19169]
    x=1;pm=[]
    for _ in range(5):x=x*16807%2147483647;pm.append(x)
    assert pm==[16807,282475249,1622650073,984943658,1144108930]
    for idea in ['03','04','05','06','07','08']:
        m.guard();count=caps=complete=maximum=0;hashes=set()
        for alphabet,kind,codes in m.code_maps():
            for variant in range(2 if idea=='03' else 1):
                bank=m.bank_for(idea,codes,variant);h=m.sha(bytes(x for p in bank for x in p))
                if h in hashes:continue
                hashes.add(h)
                # Algebraic properties give controls beyond merely testing that
                # the primary's input arrays happen to be permutations.
                for code,p in zip(codes,bank):
                    if idea=='04':
                        k=1+code%82;piles=[[] for _ in range(k)]
                        for j in range(83):piles[j%k].append(j)
                        assert p==sum(piles,[])
                    if idea=='05':
                        for j in range(83):assert sorted(p)==list(range(83))
                    if idea=='07':assert all(p[p[j]]==j for j in range(83))
                    if idea=='08':assert all((pow(p[j],55,83)-code)%83==j for j in range(83))
                for desc,slot,before,frame in itertools.product([False,True],range(83),[False,True],['metadata','c0cut']):
                    deck=list(range(83))[::-1] if desc else list(range(83))
                    if frame=='c0cut':k=messages['east1']['values'][0];deck=deck[k:]+deck[:k]
                    length,cap=replay(wire,bank,deck,slot,before)
                    count+=1;caps+=cap;maximum=max(maximum,length);complete+=not cap and length==len(wire)-int(before)
        primary=json.loads((m.OUT/(idea+'_RESULT.json')).read_bytes())
        summary=primary['summary']
        assert f'{count} E1 settings' in summary and f'longest {maximum};' in summary
        assert f'{complete} complete E1; {caps} caps' in summary
        assert hashes==set(primary['details']['bank_hashes'])
        coverage.append({'id':idea,'settings':count,'banks':len(hashes),'longest':maximum,'complete_E1':complete,'caps':caps})
    # Independent two-pass Fletcher formula and known packet lengths.
    rng=random.Random(2026102510)
    checksum_controls=0
    for size in range(1,50):
        values=[rng.randrange(83) for _ in range(size)];a=b=0
        for x in values:a=(a+x)%83;b=(b+a)%83
        assert [a,b]==[sum(values)%83,sum((size-i)*x for i,x in enumerate(values))%83];checksum_controls+=1
    trailers=json.loads((m.OUT/'19_RESULT.json').read_bytes())['details']
    for row in trailers:
        v=messages[row['name']]['values'][row['start']:-2];n=len(v)
        wanted=[sum(v)%83,sum((n-i)*x for i,x in enumerate(v))%83]
        if row['reverse']:wanted.reverse()
        assert wanted==row['expected'] and (wanted==row['observed'])==row['match']
    # A true polygon close is independently checked by splitting the command
    # sequence into paths, rather than tracking the primary counter state.
    correction=json.loads((m.OUT/'11_VECTOR_CORRECTION.json').read_bytes());vr={}
    for name,message in messages.items():
        pieces=[];piece=[];bad=0;closes=0
        for code in message['values'][1:]:
            if code in [81,82]:
                if code==82:closes+=1;bad+=len(piece)<3
                pieces.append(piece);piece=[]
            else:piece.append(code)
        vr[name]=[closes,bad]
    assert vr==correction['per_message_closes_and_short_polygons']
    # Verify only named baseline pins. Authorized documentation will be edited
    # after this check; no private input or answer path is ever enumerated.
    scope=json.loads((m.OUT/'SCOPE.json').read_bytes());preserved=[]
    for pin in scope['baseline_pins']:
        path=m.ROOT/pin['path'];assert m.pin(path)['sha256']==pin['sha256'];preserved.append(pin['path'])
    results={r[0]:json.loads((m.OUT/(r[0]+'_RESULT.json')).read_bytes()) for r in m.CATALOG}
    assert set(results)==set(f'{i:02}' for i in range(1,41))
    assert all(r['elapsed_seconds']<610 for r in results.values())
    assert all(dt.datetime.fromisoformat(r['completed_utc'])<m.DEADLINE for r in results.values())
    counts=dict(collections.Counter(r['result'] for r in results.values()))
    assert counts.get('SIGNAL',0)==0 and counts['SKIPPED']==1 and len(results)-1>=35
    audio=json.loads((m.OUT/'01_REVIEW.json').read_bytes())
    assert audio['effective_result']=='UNCLEAR' and not audio['silence_control']['passed']
    assert not audio['speech_verified_by_listening']
    m.save('VERIFICATION.json',{'started_utc':started,'completed_utc':m.utc(),'elapsed_seconds':time.monotonic()-tick,
        'result_counts':counts,'tested_hypotheses':len(results)-1,'independent_bank_state_representation':'inverse label positions, scatter updates',
        'bank_coverage':coverage,'total_bank_settings':sum(x['settings'] for x in coverage),'rng_vectors':{'msvc_seed1':draws,'park_miller_seed1':pm},
        'seed_zero_scope':'Both declared recurrence menus normalize seed0 to1. This is an explicit local adaptation, not MSVC srand(0) behavior.',
        'independent_fletcher_controls':checksum_controls,'fletcher_rows_verified':len(trailers),'polygon_correction_verified':True,
        'baseline_paths_preserved_before_doc_edits':preserved,'ASR_control_failure_retained':True,'gate_credit':0,
        'source_review_limit':'Source scans/positive locator fixtures are not a proof that a native or unpublished dependency is absent.'})
    print(json.dumps({'verification':'PASS','tested':len(results)-1,'counts':counts,'bank_settings':sum(x['settings'] for x in coverage)}))

if __name__=='__main__':main()
