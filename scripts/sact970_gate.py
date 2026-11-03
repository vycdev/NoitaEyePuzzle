"""Conditional owner gate. Freeze and push before --run generates any cases."""
from sact970_source import *
from sact970_cribs import strict_joint
import copy

def eligible():
    return [r['family'] for r in read(D/'CRIB_RESULTS.json')['families'] if r['Lstar']==1]

def freeze():
    families=eligible();assert families,'No family passes the 1x prerequisite'
    rung=read(D/'RUNG_DEFINITIONS.json')
    paths=['sact970_common.py','sact970_model.py','sact970_source.py','sact970_joint.py','sact970_cribs.py','sact970_gate.py','sact970_recount.py']
    for fam in families:
        name=NAMES[fam]
        protocol=dict(family=fam,name=name,alphabet=ABC,N=83,A=27,K=3,
           model=read(D/'ACTION_FAMILIES.json'),geometry=FORM,lengths=L,
           crib_lengths=rung['lengths']['1'],cap_seconds=rung['cap_seconds'],inner_cap_seconds=rung['inner_cap_seconds'],
           solver=pin(ROOT/'scripts/sact970_joint.py'),controller=pin(ROOT/'scripts/sact970_cribs.py'),
           sources=[pin(ROOT/'scripts'/p) for p in paths],books=pin(D/'BOOKS.json'),
           seeds=[970701000+100*fam+i for i in range(4)],wrong_seeds=[970751000+100*fam+i for i in range(4)],
           key_seed='source_seed+970000000000',plant_books=[BOOKS[i%2] for i in range(4)],wrong_book=BOOKS[2],
           source_law='Same frozen copied public-prose fields and preceding-three-letter projection as the ladder; arbitrary legal shuffled labels and independent reader bank.',
           selection='First legal key produced by the frozen solver; no answer-guided selection or retries.',
           success='At least3/4 fresh plants at least98% character-correct, every residual proved ciphertext-equivalent by legal-family-key exact full replay, all four matched wrong-crib calls return no key.',
           equivalence='Any nonexact recovered text must itself re-encrypt to the same complete packet under a legal family key. This directly witnesses a nontrivial equivalence class; exact output handles the trivial case.',
           blindness='Seal all plant and wrong-crib outputs before any evaluator comparison. Inputs/answers separated procedurally in one workspace, not OS-enforced.',
           stop='No Eye access unless this family passes and a separate Eye freeze is pushed; no model tuning, resampling or regrading.',
           utc=dt.datetime.now(dt.timezone.utc).isoformat())
        path=D/f'GATE970_{name}.md';assert not path.exists()
        path.write_text('# Step970 owner gate: '+name+'\n\nThis protocol precedes all four fresh cases.\n\n```json\n'+json.dumps(protocol,indent=2,sort_keys=True)+'\n```\n')
        write(D/f'GATE970_{name}.json',protocol)
    print('Freeze files written; push them before --run',flush=True)

def run():
    start=boundary('stage4_start');tic=time.monotonic();families=eligible();assert families
    rows=[]
    for fam in families:
        name=NAMES[fam];path=D/f'GATE970_{name}.md'
        published=subprocess.check_output(['git','show','origin/main:'+str(path.relative_to(ROOT))])
        assert published==path.read_bytes(),'Gate freeze must be pushed before generating cases'
        protocol=read(D/f'GATE970_{name}.json')
        embedded=json.loads(published.decode().split('```json\n',1)[1].split('\n```',1)[0])
        assert protocol==embedded,'Run protocol must equal the pushed Markdown freeze'
        jsonpath=D/f'GATE970_{name}.json'
        assert subprocess.check_output(['git','show','origin/main:'+str(jsonpath.relative_to(ROOT))])==jsonpath.read_bytes()
        for source in protocol['sources']:assert pin(ROOT/source['path'])==source
        assert pin(D/'BOOKS.json')==protocol['books']
        for rep,seed in enumerate(protocol['seeds']):
            ident=f'G970_{name}_{rep}';p,a=make(ident,fam,protocol['plant_books'][rep],seed)
            wrong=prose(protocol['wrong_book'],protocol['wrong_seeds'][rep])
            for kind,text in [('plant',a['source']['pt']),('wrong',wrong['pt'])]:
                tag=ident if kind=='plant' else ident+'_wrong';q=copy.deepcopy(p)
                q['crib']=[[v if t<protocol['crib_lengths'][b] else -1 for t,v in enumerate(row)] for b,row in enumerate(text)]
                q['class_digest']=digest(groups(False));q['answer_id']=ident
                # Matched gate calls share both the enclosing cap and seed.
                q['solver_seed']=970801000+100*fam+2*rep
                inp=G/'inputs'/f'{tag}_solve.json';write(inp,q)
                rows.append(dict(tag=tag,family=fam,kind=kind,input=pin(inp),answer_id=ident,cap=protocol['cap_seconds']))
    write(D/'GATE_INPUTS.json',rows)
    for row in rows:
        assert time.monotonic()-tic+row['cap']+10<2400
        result=strict_joint(row['tag'],ROOT/row['input']['path'],row['cap'])
        print(row['tag'],result['status'],flush=True)
    for row in rows:
        sp=G/'outputs'/f"{row['tag']}.SEAL.json";seal=read(sp)
        assert pin(ROOT/seal['output']['path'])==seal['output'] and pin(ROOT/seal['input']['path'])==seal['input']
    checked=[];summaries=[]
    for row in rows:
        x=read(G/'outputs'/f"{row['tag']}.json");valid=False;correct=0;total=sum(L)
        if x.get('key'):
            key=x['key'];p=read(ROOT/row['input']['path']);pt=x['plaintext']
            legal(key);family_legal(row['family'],key);assert encrypt(key,pt)==p['cipher'] and decode(key,p['cipher'])==pt
            answer=read(G/'answers'/f"{row['answer_id']}.json")['source']['pt']
            correct=sum(a==b for aa,bb in zip(answer,pt) for a,b in zip(aa,bb));valid=True
        checked.append(dict(**row,status=x['status'],seconds=x['seconds'],key_returned=bool(x.get('key')),valid=valid,
                            correct=correct,total=total,passes=valid and correct/total>=.98,residual_equivalence_certified=valid,
                            certificate=pin(G/'outputs'/f"{row['tag']}.json") if valid else None))
    for fam in families:
        rr=[r for r in checked if r['family']==fam];plants=[r for r in rr if r['kind']=='plant'];nulls=[r for r in rr if r['kind']=='wrong']
        success=sum(r['passes'] for r in plants);accepted=sum(r['key_returned'] for r in nulls)
        summaries.append(dict(family=fam,name=NAMES[fam],label='GATE_PASSES' if success>=3 and accepted==0 else 'GATE_FAILS',plants_passed=success,total=4,null_keys=accepted))
    write(D/'GATE_RESULTS.json',dict(families=summaries,rows=checked,all_sealed_before_grade=True,checkpoint=boundary('stage4_complete')))
    print('Gate outputs sealed and graded',flush=True)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--freeze',action='store_true');parser.add_argument('--run',action='store_true');args=parser.parse_args()
    assert args.freeze!=args.run
    freeze() if args.freeze else run()
