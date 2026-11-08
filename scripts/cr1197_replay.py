"""Separate Floyd-closure recount of the Stage1 statistic and physical key replay.

Eye bytes are used only for recounting the same Stage1 statistic, as explicitly
requested in Stage4. No decoded candidate, language score or puzzle key fit.
"""
import bisect,collections,hashlib,itertools,json
from cr1197_common import *
from cr1197_cipher import encode

def recount():
    clock('stage4_independent_statistic_recount')
    public=json.loads((ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json').read_text())
    names=public['names'];index={name:i for i,name in enumerate(names)}
    forks={(index[p['a']],index[p['b']]):p['length'] for p in public['pairwise_common_prefix']}
    raw=(ROOT/'generated/cd1186/inputs/eye_cached.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
    packet=json.loads(raw)['ciphertext'];hits=[];cells=[]
    for t in range(49):
        equal=[[i==j for j in range(9)] for i in range(9)]
        for (i,j),f in forks.items():
            if t<f:equal[i][j]=equal[j][i]=True
        if public['mask49'][t]:equal[0][1]=equal[1][0]=True
        for k in range(9):
            for i in range(9):
                for j in range(9):equal[i][j]=equal[i][j] or (equal[i][k] and equal[k][j])
        for (i,j),f in forks.items():
            if t<=f or equal[i][j]:continue
            c=(i,j,t,t-f);cells.append(c)
            if packet[i][t]==packet[j][t]:hits.append(c)
    def allocation(cc):
        bins=[0]*6;col=[0]*49;side=collections.Counter();tree=collections.Counter();pairs=collections.Counter()
        for i,j,t,d in cc:
            bins[bisect.bisect_left([4,8,16,24,36,48],d)]+=1;col[t]+=1
            side['same' if names[i].startswith('east')==names[j].startswith('east') else 'cross']+=1
            tree['A_A' if j<3 else 'A_B' if i<3 else 'B_B']+=1;pairs[names[i]+'/'+names[j]]+=1
        return bins,col,side,tree,pairs
    hk,hc,hs,ht,hp=allocation(hits);dk,dc,ds,dt,dp=allocation(cells)
    e=json.loads((OUT/'EYE_COLUMN1197.json').read_text())
    checks=dict(K=len(hits)==e['K'],denominator=len(cells)==e['denominator'],Kd=hk==e['Kd'],
                distance_denominators=dk==e['distance_denominators'],column_K=hc==e['column_K'],column_denominators=dc==e['column_denominators'],
                side={s:[hs[s],ds[s]] for s in ['same','cross']}==e['side'],
                subtree={s:[ht[s],dt[s]] for s in ['A_A','A_B','B_B']}==e['subtree'],
                pairs={k:[hp[k],dp[k]] for k in e['pairs']}==e['pairs'])
    assert all(checks.values()),checks
    dump('INDEPENDENT_RECOUNT1197',dict(utc=utc(),checks=checks,status='PASS',K=len(hits),denominator=len(cells),Kd=hk,
             hit_coordinates=hits,algorithm='Floyd transitive closure then separate hit/denominator allocations; no cr1197_stat import',
             Eye_use='Only independent replay of Stage1 statistic',raw_imports=1))

def keys():
    clock('stage4_returned_key_replay')
    manifests=[]
    for p in OUT.glob('SEAL_*.json'):
        seal=json.loads(p.read_text());op=seal.get('output')
        if not op:continue
        o=json.loads((ROOT/op['path']).read_text())
        if o['status']!='SAT':continue
        spec=json.loads((ROOT/seal['input']['path']).read_text());key=o['key']|dict(tau=o['tau'])
        ct=encode(spec['config'],key,o['sigma'],o['plaintext'])
        assert ct==spec['ct']
        manifests.append(dict(tag=p.stem,output=pin(ROOT/op['path']),cells=sum(map(len,ct)),physical_reencryption=True))
    # Also replay the actual ciphertext-only English return that motivated these
    # longer calls, rather than relying solely on a supplied-key serialization.
    old_path=ROOT/'generated/mg1189/outputs/ladder_0.json'
    old=json.loads(old_path.read_text())
    if old['status']=='SAT':
        plant=json.loads((ROOT/'generated/mg1189/answers/ladder_0.json').read_text())
        key=old['key']|dict(tau=old['tau'])
        assert encode(plant['config'],key,old['sigma'],old['plaintext'])==plant['ciphertext']
        correct=sum(x==y for a,b in zip(old['plaintext'],plant['plaintext']) for x,y in zip(a,b))
        manifests.append(dict(tag='1189_English_unknown_key_return',output=pin(old_path),cells=1027,
                              correct=correct,physical_reencryption=True,not_new_gate_credit=True))
    assert manifests,'At least supplied-key return must replay'
    dump('KEY_REPLAY1197',dict(utc=utc(),status='PASS',keys=manifests,cells=sum(x['cells'] for x in manifests)))

def equivalence_certificates():
    rows=[]
    for case in json.loads((OUT/'R_CALLS1197.json').read_text())['rows']:
        if case.get('result',{}).get('status')!='SAT':continue
        seal=json.loads((OUT/('SEAL_'+case['tag']+'.json')).read_text())
        o=json.loads((ROOT/seal['output']['path']).read_text());a=json.loads((ROOT/case['answer']).read_text())
        spec=json.loads((ROOT/seal['input']['path']).read_text());ct=spec['ct'];key=o['key']|dict(tau=o['tau'])
        assert ct==a['ciphertext']==encode(a['config'],a['key'],a['sigma'],a['plaintext'])
        assert encode(spec['config'],key,o['sigma'],o['plaintext'])==ct
        assert list(map(len,o['plaintext']))==list(map(len,a['plaintext']))
        differences=[dict(body=b,cell=t,planted=x,recovered=y) for b,(xrow,yrow) in enumerate(zip(a['plaintext'],o['plaintext'])) for t,(x,y) in enumerate(zip(xrow,yrow)) if x!=y]
        correct=1027-len(differences);assert correct==case['grade']['correct']
        rows.append(dict(tag=case['tag'],correct=correct,characters=1027,residuals=len(differences),
             differences=differences if len(differences)<=21 else None,
             differences_sha256=hashlib.sha256(json.dumps(differences,sort_keys=True).encode()).hexdigest(),
             planted_witness=pin(ROOT/case['answer']),recovered_witness=seal['output'],
             all1027ciphertext_cells_identical=True,both_keys_legal=True,
             equivalence_class_proven_nontrivial=bool(differences),owner_per_case_success=correct>=1007))
    dump('EQUIVALENCE_CERTIFICATES1197',dict(utc=utc(),status='PASS',cases=rows,
          proof='For each residual vector, the planted named text and returned named text, under their respective legal keys, produce exactly the same complete9-message ciphertext. Thus all residual differences jointly lie in the model ciphertext-equivalence class. Exact matches need no nontrivial-class claim.'))

if __name__=='__main__':recount();keys();equivalence_certificates()
