"""Prospective correction: crib/structure/histogram-matched cipher nulls.

Primary legal iid nulls are retained, but have random supplied prefixes.
These stronger controls preserve the paired plant's natural first49, all S3
windows/borders, legacy entries, bridge prefixes, histograms and no doubles.
"""
import cr1242_run as base
from cr1242_run import *
import cr1242_rounds as rounds

def shuffle_null(parent,seed,s):
    rng=random.Random(seed);protected=[set(range(49)) for _ in range(9)]
    for b,u,c,v,n in s['windows']:
        for body,start in [(b,u),(c,v)]:protected[body].update(range(max(0,start-1),min(s['lengths'][body],start+n+1)))
    for positions in [[54,57,60,50,52,54,56,58,60],[86,89,92,50,52,54,56,58,60]]:
        for b,t in enumerate(positions):protected[b].update(range(t-1,t+2))
    protected[5].update(range(55));protected[7].update(range(59))
    ct=[]
    for b,row in enumerate(parent['ct']):
        free=[t for t in range(len(row)) if t not in protected[b]];values=[row[t] for t in free]
        for trial in range(10000):
            rng.shuffle(values);v=row.copy()
            for t,x in zip(free,values):v[t]=x
            if all(x!=y for x,y in zip(v,v[1:])):break
        else:raise RuntimeError('matched-null sampler exhausted')
        assert collections.Counter(v)==collections.Counter(row)
        assert all(v[t]==row[t] for t in protected[b] if 0<=t<len(row))
        ct.append(v)
    changed=sum(x!=y for a,b in zip(parent['ct'],ct) for x,y in zip(a,b));assert changed>=30
    null={**parent,'null':True,'ct':ct,'null_seed':seed,'paired_reference_only':True,'changed_cells':changed,
          'null_kind':'protectedciphertextshuffle; no full planted plaintext/key asserted'}
    return null

def configure(version):
    if version in (3,4):
        base.BIN=GEN/('search_clock' if version==3 else 'search_r1')
        base.language=lambda lang:load(GEN/('lm_mix3.json' if version==3 else 'lm_mix4.json'),'fixed bilingual objective; no true-language routing')
    elif version:rounds.configure(version)

def freeze(version):
    checkpoint('matched_round_freeze',version=version)
    binary='search' if version==0 else 'search_clock' if version==3 else 'search_r1' if version==4 else f'search_r{version}'
    files=[ROOT/'scripts/cr1242_matched.py',ROOT/'scripts/cr1242_run.py',GEN/'spec.json',OUT/'SOURCES1242.json',GEN/binary]
    if version in (3,4):files += [ROOT/'scripts/cr1242_mix.py',GEN/('lm_mix3.json' if version==3 else 'lm_mix4.json')]
    dump(f'MATCHED_ROUND{version}_FREEZE1242.json',dict(utc=utc(),version=version,
         sole_change='Relative to primary: replace legal iid nulls by natural-crib, S3, border, bridge, histogram and no-double matched ciphertext shuffles; decoder unchanged' if version==0 else 'Relative to corrected Round0baseline: remove oracle-language routing, use one fixed bilingual trigram objective' if version==3 else 'Relative to bilingual3: conditional context2to3only' if version==4 else 'Relative to corrected Round0: development conditional context2to3only' if version==1 else 'Relative to Round1: bridge-first frontier tie priority only',
         cap_seconds=600,workers=2,plants=4,nulls=2,languages='2EN+2FIplants;1EN+1FInull',
         protocol='Fresh paragraph-interior base windows, unchanged S3/neutral plant prior, fresh naming keys. Nulls paired to first EN/FIplant and supply exactly the same natural crib strings. All six selected outputs sealed before any answer reveal.',
         null_protection='first49; all18S3windows and one-cell borders; both legacy entry-coordinate lists and borders; complete body5prefix0..54 and body7prefix0..58. Preserve each body histogram and no adjacent repeats;>=30changed cells.',
         readability='Unchanged A27v3 plus direct substantive continuation inspection; inherited crib/copied snippets alone are not a readable message. No readable null permitted.',
         success='>=3/4at98%surfaceaccuracy, full legal re-encryption and every residual certified; strictglobalXYZand exact separate; all null controls completed and unreadable.',
         seeds_base=1242000600000 if version==0 else 1242004000000 if version in (1,3) else 1242007000000,
         offsets=dict(L20=0,OT12=100000,R=200000),gate='Separate held-back4+4required; no primary result regraded, no actual call here',
         primary_qualification='Legal iid controls matched physical source law but not natural supplied-prefix information. Correct-language objective routing was also supplied in the primary component tests. Positive accuracy grades preserved; actual-input power requires an unlabelled common objective and the protected matched nulls.',
         files=[dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(read(p,'prospective corrected matched-null round freeze')).hexdigest()) for p in files]))

def make(version,rungname):
    configure(version);s=spec();rung={'L20':20,'OT12':12,'R':0}[rungname];offset={'L20':0,'OT12':100000,'R':200000}[rungname]
    seed=(1242000600000 if version==0 else 1242004000000 if version in (1,3) else 1242007000000)+offset
    name=f'm{version}_{rungname}';truths=[plant(seed+1000*i,'EN' if i%2==0 else 'FI') for i in range(4)]
    truths += [shuffle_null(truths[i],seed+90000+i*1000,s) for i in range(2)]
    rows=[]
    for i,truth in enumerate(truths):
        label=f'{name}_{i}';inp=GEN/'inputs'/f'{label}.txt';ans=GEN/'evaluator'/f'{label}.json'
        assert not ans.exists() and not inp.exists()
        ans.write_text(json.dumps(truth));givens={(b,t):z for b,row in enumerate(truth['plain']) for t,z in enumerate(row[:rung])}
        count=serialize(inp,truth['ct'],s,givens,600,mode=int(truth['language']=='FI') if version<3 else 0)
        rows.append(dict(label=label,input=str(inp.relative_to(ROOT)),answer=str(ans.relative_to(ROOT)),language=truth['language'],null=i>=4,rung=rung,supplied_classes=count,cap=600,input_sha256=hashlib.sha256(inp.read_bytes()).hexdigest(),answer_sha256=hashlib.sha256(ans.read_bytes()).hexdigest()))
    (GEN/f'cohort_{name}.json').write_text(json.dumps(rows));dump(f'INPUTS_{name}1242.json',dict(utc=utc(),rows=[{k:v for k,v in r.items() if k!='answer'} for r in rows],nulls='Two paired protected shuffles, never labelled legal full plaintext/key plants'))

def matched_grade(version,rungname):
    configure(version);name=f'm{version}_{rungname}';r=grade(name)
    for row in r['rows']:
        if row['null']:
            row.update(owner=False,strict=False,exact=False,paired_reference_only=True)
            row.pop('differences',None);row.pop('correct',None);row.pop('inner_correct',None)
    r['equivalence']='Positive plants only: both texts/keys replay the same full ciphertext. Nulls have only a paired crib/reference; a null SATleaf certifies its own legal key and text, not equivalence to that reference.'
    r['null_protocol']='naturalcrib+S3+entry+bridge+histogram+no-double protectedciphertextshuffles'
    dump(f'GRADE_{name}1242.json',r)

if __name__=='__main__':
    cmd=sys.argv[1];version=int(sys.argv[2])
    if cmd=='freeze':freeze(version)
    elif cmd=='make':make(version,sys.argv[3])
    elif cmd=='grade':matched_grade(version,sys.argv[3])
    else:
        configure(version);name=f'm{version}_{sys.argv[3]}';runbatch(name,load(GEN/f'cohort_{name}.json'))
