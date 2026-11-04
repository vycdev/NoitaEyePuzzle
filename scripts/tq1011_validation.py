"""Independent seed-stream, parent/null and frozen Eye-coverage recount."""
import sys
sys.dont_write_bytecode = True
from tq1011_campaign import menus,crib,PAIRS,null904
from tq1011_packet import parse_input
from tq1011_common import *
from tq1011_packet import pcost

def seeded_key(ans):
    rng=random.Random(ans['seed']+1000);A=ans['A']
    w=[rng.choice(d) for d in [list(range(A)),list(range(A)),[0],[0]]]
    q=list(range(83));rng.shuffle(q)
    assert w==ans['w'] and q==ans['q']

def main():
    clock('stage5_seed_null_validation_before');nulls=0;plants=0;eye_packets=0
    for cell in read(R/'LADDER1011.json')['cells']:
        A=cell['A'];tag=f'LAD_A{A}_L188_e1';jobs=read(G/(tag+'_jobs.json'))
        certs=read(R/(tag+'_INPUT_SEAL1011.json'))['null_certificates']
        real,_=menus(A)
        for i in range(4):
            ans=read(G/'answers'/f'{tag}_{i}.json');seeded_key(ans);plants+=1
            seed=1011200000+A*10000+1880+100+i
            assert ans['seed']==seed+1000
            rng=random.Random(seed);index=rng.randrange(len(real));assert index==ans['base_menu_index']
            base=crib(real[index],A);assert base==ans['true_crib']
            j=next(j for j in jobs if j['kind']=='plant' and j['plant']==i)
            assert all(sum(pcost(x,y,A,True) for x,y in zip(a,b))==1 for a,b in zip(base,j['crib']))
            if i<2:
                rebuilt,cert=null904(j['ct'],seed+3000,PAIRS)
                nj=next(k for k in jobs if k['kind']=='null' and k['plant']==i)
                assert rebuilt==nj['ct'] and cert==certs[i];nulls+=1
    gate=read(R/'GATE_RESULT1011.json')
    for arm in gate['arms']:
        A=arm['A'];jobs=read(G/f'GATE_A{A}_jobs.json');certs=read(R/f'GATE_NULL_CERTIFICATES1011_{A}.json');real,_=menus(A)
        for i in range(4):
            ans=read(G/'answers'/f'GATE_A{A}_{i}.json');seeded_key(ans);plants+=1
            seed=1011300000+100*A+i;assert ans['seed']==seed+1000
            rng=random.Random(seed);index=rng.randrange(len(real));assert index==ans['hidden_index']
            base=crib(real[index],A);assert base==ans['base_crib']
            assert all(sum(pcost(x,y,A,True) for x,y in zip(a,b))==1 for a,b in zip(base,ans['true_crib']))
            assert all(row[:len(known)]==known for row,known in zip(ans['text'],ans['true_crib']))
            indices=sorted(rng.sample([j for j in range(len(real)) if j!=index],20)+[index])
            parent=next(j for j in jobs if j['tag']==f'p{i}')['ct']
            for tag in [f'p{i}',f'n{i}_0',f'n{i}_1']:
                jj=[j for j in jobs if j['tag']==tag]
                assert [j['index'] for j in jj]==indices
                assert all(j['crib']==crib(real[j['index']],A) for j in jj)
            for k in range(2):
                rebuilt,cert=null904(parent,1011400000+100*A+4*i+k,PAIRS)
                stored=next(c for c in certs if c['plant']==i and c['null']==k)
                assert cert=={x:y for x,y in stored.items() if x not in ['plant','null']}
                assert all(j['ct']==rebuilt for j in jobs if j['tag']==f'n{i}_{k}');nulls+=1
    if (R/'EYE_ACCESS1011.json').exists():
        ct=read(G/'EYE_INPUT1011.json')['ciphertext'];f=read(R/'GATE1011.json')
        for p in f['menus']:assert sha(p['path'])==p['sha256']
        calls=[json.loads(s) for s in (G/'calls1011.jsonl').read_text().splitlines() if s.startswith('{')]
        for j,A in enumerate([27,30]):
            ss=[s for s in calls if s['name'].startswith(f'EYE_A{A}_')]
            if not ss:continue
            assert A in gate['authorized'];real,decoy=menus(A);expected=[];parents=[]
            certs=read(R/f'EYE_NULL_CERTIFICATES1011_{A}.json')
            for i in range(4):
                nul,cert=null904(ct,1011900000+4*j+i);assert cert==certs[i];parents.append(nul);nulls+=1
                expected += [f'EYE_A{A}_null{i}_m{k:04d}' for k in random.Random(1011910000+100*j+i).sample(range(len(real)),100)]
            ns=[s for s in ss if '_null' in s['name']];actual=[s for s in ss if '_null' not in s['name']]
            assert [s['name'] for s in ns]==expected[:len(ns)]
            if actual:assert len(ns)==400 and all(s['status']=='EMPTY' and s['exhaustive'] for s in ns)
            menu_names=[f'EYE_A{A}_real_m{i:04d}' for i in range(len(real))]+[f'EYE_A{A}_decoy_m{i:04d}' for i in range(len(decoy))]
            assert [s['name'] for s in actual]==menu_names[:len(actual)]
            for s in ss:
                d=parse_input(G/'inputs'/(s['name']+'.in'))
                m=re.fullmatch(r'EYE_A\d+_(null\d|real|decoy)_m(\d+)',s['name']);kind,k=m[1],int(m[2])
                assert d['A']==A and d['e']==1 and d['orth']==1 and d['cap']==60 and d['fixed']==[-1]*83
                assert d['domains']==[list(range(A)),list(range(A)),[0],[0]]
                assert d['crib']==crib((decoy if kind=='decoy' else real)[k],A)
                assert d['ct']==(parents[int(kind[-1])] if kind.startswith('null') else ct)
                eye_packets+=1
    write(R/'SEED_NULL_RECOUNT1011.json',dict(status='PASS',plants_seed_replayed=plants,nulls_rebuilt=nulls,
          eye_packets_checked=eye_packets,independent_key_error_streams=True,
          gate_actual_paid_errors_precede_physical_encryption=True,eye_published_value_rereads=0))
    clock('stage5_seed_null_validation_checkpoint',plants=plants,nulls=nulls,eye_packets=eye_packets)

if __name__=='__main__':main()
