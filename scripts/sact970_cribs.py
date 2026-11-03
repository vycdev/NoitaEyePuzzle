"""Opening-crib ladder: freeze lengths, seal all calls, then compare plants."""
from sact970_source import *
import copy

def strict_joint(tag,inp,cap):
    """Same enclosing budget for each plant and its matched wrong crib."""
    out=G/'outputs'/f'{tag}.json';seal=out.with_suffix('.SEAL.json')
    assert not out.exists() and not seal.exists()
    tic=time.monotonic();capped=False
    with out.with_suffix('.log').open('w') as log:
        try:
            subprocess.run([sys.executable,'-B',str(ROOT/'scripts/sact970_joint.py'),str(inp),str(out),'--cap',str(max(1,cap-2))],
                           stdout=log,stderr=log,timeout=cap,check=True)
        except subprocess.TimeoutExpired:
            capped=True
            if not out.exists():write(out,dict(status='UNKNOWN_CAP',seconds=time.monotonic()-tic,key=None,plaintext=[],reason='whole-call build/search cap'))
    elapsed=time.monotonic()-tic
    write(seal,dict(tag=tag,input=pin(inp),output=pin(out),solver=pin(ROOT/'scripts/sact970_joint.py'),
          wall_seconds=elapsed,enclosing_cap=capped,outer_cap_seconds=cap,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    charge(tag,elapsed)
    return read(out)

def main():
    checkpoint=boundary('stage3_start');tic=time.monotonic()
    families=[r['family'] for r in read(D/'PILOT_RESULTS.json')['families'] if r['label']=='FAMILY_SOLVES']
    assert families
    cap=min(300,int(2250/(12*len(families))));nullcap=cap
    base=[24,24,24,5,9,5,20,20,20]
    lengths={str(mult):[min(n,mult*k) for n,k in zip(L,base)] for mult in (1,2,4)}
    protocol=dict(families=families,lengths=lengths,base_geometry='Union of three24, three20, four9 and six5 openings; shared nested prefixes are counted once per body.',
       cap_seconds=cap,null_cap_seconds=nullcap,inner_cap_seconds=cap-2,stage_max_seconds=2700,workers=1,
       success='2/2 planted texts at least98% correct with all residuals certified by a legal family key re-encrypting the entire packet exactly; both matched wrong natural-prose crib calls return no key.',
       source_seeds='970401000+1000*family+100*rung_index+replicate',wrong_seeds='970451000+1000*family+100*rung_index+replicate',
       solver=pin(ROOT/'scripts/sact970_joint.py'),controller=pin(ROOT/'scripts/sact970_cribs.py'),
       budget_rule='All plant/wrong-crib pairs have the identical enclosing cap including startup and build; two seconds inside it are reserved for result serialization. All48 calls fit the45-minute stage.',
       families_pin=pin(D/'ACTION_FAMILIES.json'),frozen_before_generation=True)
    assert not (D/'RUNG_DEFINITIONS.json').exists();write(D/'RUNG_DEFINITIONS.json',protocol)
    rows=[]
    for fam in families:
        for ri,mult in enumerate((1,2,4)):
            for rep in range(2):
                ident=f'O_{NAMES[fam]}_{mult}x_{rep}'
                p,a=make(ident,fam,BOOKS[rep],970401000+1000*fam+100*ri+rep)
                wrong=prose(BOOKS[2],970451000+1000*fam+100*ri+rep)
                for kind,text in [('plant',a['source']['pt']),('wrong',wrong['pt'])]:
                    tag=ident if kind=='plant' else ident+'_wrong'
                    q=copy.deepcopy(p);q['crib']=[[v if t<lengths[str(mult)][b] else -1 for t,v in enumerate(row)] for b,row in enumerate(text)]
                    q['class_digest']=digest(groups(False));q['answer_id']=ident
                    q['solver_seed']=970501000+1000*fam+100*ri+2*rep+(kind=='wrong')
                    path=G/'inputs'/f'{tag}_solve.json';write(path,q)
                    rows.append(dict(tag=tag,family=fam,rung=mult,kind=kind,input=pin(path),answer_id=ident))
    write(D/'CRIB_INPUTS.json',rows)
    for row in rows:
        callcap=cap if row['kind']=='plant' else nullcap
        assert time.monotonic()-tic+callcap+20<2700
        result=strict_joint(row['tag'],ROOT/row['input']['path'],callcap)
        print(row['tag'],result['status'],flush=True)
    # Seal audit precedes every evaluator answer read.
    for row in rows:
        sp=G/'outputs'/f"{row['tag']}.SEAL.json";seal=read(sp)
        assert pin(ROOT/seal['output']['path'])==seal['output'] and pin(ROOT/seal['input']['path'])==seal['input']
    results=[]
    for row in rows:
        x=read(G/'outputs'/f"{row['tag']}.json");valid=False;correct=0;total=sum(L)
        if x.get('key'):
            p=read(ROOT/row['input']['path']);key=x['key'];pt=x['plaintext']
            legal(key);family_legal(row['family'],key);assert encrypt(key,pt)==p['cipher'] and decode(key,p['cipher'])==pt
            assert all(v<0 or pt[b][t]==v for b,r in enumerate(p['crib']) for t,v in enumerate(r));valid=True
            answer=read(G/'answers'/f"{row['answer_id']}.json")['source']['pt']
            correct=sum(a==b for aa,bb in zip(answer,pt) for a,b in zip(aa,bb))
        results.append(dict(**row,status=x['status'],seconds=x['seconds'],key_returned=bool(x.get('key')),valid=valid,correct=correct,total=total,
          meets_recovery=valid and correct/total>=.98,residual_equivalence_certified=valid,
          certificate=dict(output=pin(G/'outputs'/f"{row['tag']}.json"),rule='Independent legal-key exact full-packet replay certifies the recovered plaintext belongs to the planted packet equivalence class.') if valid else None))
    summary=[]
    for fam in families:
        rungs=[];Lstar=None
        for mult in (1,2,4):
            rr=[r for r in results if r['family']==fam and r['rung']==mult]
            pp=[r for r in rr if r['kind']=='plant'];nn=[r for r in rr if r['kind']=='wrong']
            passed=all(r['meets_recovery'] for r in pp) and not any(r['key_returned'] for r in nn)
            if passed and Lstar is None:Lstar=mult
            rungs.append(dict(rung=mult,recovered=sum(r['meets_recovery'] for r in pp),null_keys=sum(r['key_returned'] for r in nn),passed=passed))
        summary.append(dict(family=fam,name=NAMES[fam],Lstar=Lstar,label=f'L*_{Lstar}x' if Lstar else 'CRIB_TOO_SHORT',rungs=rungs))
    write(D/'CRIB_RESULTS.json',dict(families=summary,rows=results,all_sealed_before_grade=True))
    write(D/'STAGE3.json',dict(checkpoint=boundary('stage3_complete')))
    print('Stage3 complete',flush=True)

if __name__=='__main__':main()
