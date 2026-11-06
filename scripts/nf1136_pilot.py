"""Freeze, fresh synthetic puzzle inputs, sealed outputs, then grading."""
from nf1136_sources import *

def run(ct,label,cap=600):
    ip=G/f'inputs/{label}.json';write(ip,dict(ciphertext=ct));out=G/f'outputs/{label}.stdout';err=G/f'outputs/{label}.stderr';op=G/f'outputs/{label}.json';start=time.monotonic()
    with out.open('w')as fo,err.open('w')as fe:
        try:
            ret=subprocess.run([sys.executable,str(ROOT/'scripts/nf1136_circuit.py'),'STABLE_EXTRACT',str(ip),label,str(cap)],stdout=fo,stderr=fe,timeout=cap+30)
            failure=None if ret.returncode==0 else f'OWN_WORKER_EXIT_{ret.returncode}'
        except subprocess.TimeoutExpired:failure='OWN_WORKER_WATCHDOG'
    if failure:
        progress=read(G/f'outputs/{label}.progress.json')if(G/f'outputs/{label}.progress.json').exists()else{}
        write(op,dict(status='CAPPED',reason=failure,keys=[],key_families=0,key_count=0,key_count_kind='lower_bound',settings=progress.get('settings',[]),seconds=time.monotonic()-start,cap=cap))
    obj=read(op)
    for w in obj['keys']:
        nm=next(expand_family(w,83));assert literal_encode('STABLE_EXTRACT',w['mechanical'],nm,w['text'])==ct
    seal=dict(output=pin(op),utc=dt.datetime.now(dt.timezone.utc).isoformat());write(G/f'outputs/{label}.seal.json',seal)
    return obj,dict(label=label,seconds=time.monotonic()-start,input=pin(ip),output=pin(op),stdout=pin(out),stderr=pin(err),seal=pin(G/f'outputs/{label}.seal.json'))

def freeze():
    clock('stage2_freeze_before');assert read(R/'CONTROLS1136.json')['status']=='PASS'
    prepare_language()
    subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
    write(R/'PILOT_FREEZE1136.json',dict(before_new_books=True,model='STABLE_EXTRACT',domain='All4mechanical settings and83!shared initial namings. Origin identity deck and shared glyph-equality quotient only. No source/copy/crib language pruning.',encoding='CP-SAT integer origin at every site; Element for selected reader and action-class transition; shared emitted-origin per glyph and AllDifferent between distinct glyphs. Ciphertext-prefix trie shares provably identical deterministic states. Unobserved glyphs represented by all permutations of unused origins.',threads=1,cap_seconds=600,allocation='Successive absolute quarter-budget deadlines including circuit build; construction overshoot charged, no truth hints.',plant_seeds=[1136100000,1136100001],null_seeds=[1136150000,1136150001],gate_seeds=list(range(1136400000,1136400004)),gate_null_seeds=list(range(1136450000,1136450004)),null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),generator='Inherited1054natural-prose windows and copied spans,1130first49witness for mechanical case%4, random.Random(seed)full naming. No redraw after solver results.',source_reservations=pin(R/'RESERVATIONS1136.json'),selection=pin(R/'LANGUAGE1136.json'),power_rule='Both plants COMPLETE, complete key set contains true key, selected text >=98%correct with all residuals certified by legal exact re-encryption; if plaintext unique then exact. Both strict nulls COMPLETE and no legal text readable under A27v3. Capped calls fail power and cannot be ranked.',sealing='All2plant and2null outputs hashed before any answer grading. Ciphertext-only subprocess argument; controller holds answers separately. No ACL or separate-worktree blinding claim.',owner_rule=read(R/'PINS1136.json')['owner_rule_sha256'],files=[pin(ROOT/'scripts'/s)for s in ['nf1136_common.py','nf1136_models.py','nf1136_circuit.py','nf1136_sources.py','nf1136_pilot.py']]))
    checkpoint('stage2 frozen naming quotient pilot before new books')
    rel=str((R/'PILOT_FREEZE1136.json').relative_to(ROOT));assert subprocess.check_output(['git','show','origin/main:'+rel])==(R/'PILOT_FREEZE1136.json').read_bytes()

def main():
    freeze();books=fresh_sources();inputs=[]
    for c in range(2):
        p=plant(c,1136100000+c,books);ap=G/f'answers/pilot_{c}.json';write(ap,p)
        ip=G/f'inputs/pilot_{c}.json';write(ip,dict(ciphertext=p['ciphertext']));inputs.append((f'pilot_{c}',ip,ap,False,c))
        try:
            nc,prov=strict_null(p['ciphertext'],1136150000+c);np=G/f'inputs/null_{c}.json';write(np,dict(ciphertext=nc));write(G/f'answers/null_provenance_{c}.json',dict(seed=1136150000+c,provenance=prov,parent=pin(ap)));inputs.append((f'null_{c}',np,None,True,c))
        except (ValueError,RuntimeError)as e:
            write(R/f'NULL_FAILURE_{c}.json',dict(status='NULL_LAW_INFEASIBLE',reason=str(e),no_redraw=True))
    sealed=[]
    for label,ip,ap,null,c in sorted(inputs,key=lambda x:(x[3],x[4])):
        clock('pilot_packet_before',label=label);obj,rec=run(read(ip)['ciphertext'],label);sealed.append((label,ip,ap,null,c,obj,rec))
        write(R/'PILOT_SEALS1136.json',dict(before_grading=True,rows=[dict(label=x[0],call=x[-1])for x in sealed]))
    pr=[];nr=[]
    for label,ip,ap,null,c,obj,rec in sealed:
        choice=select(obj);selection={k:v for k,v in choice.items()if k!='selected'}
        row=dict(case=c,status=obj['status'],key_count=obj['key_count'],key_families=obj['key_families'],call=rec,selection=selection,settings=obj['settings'])
        if null:
            readable=[]
            if obj['status']=='COMPLETE':readable=[i for i,w in enumerate(obj['keys'])if features(w['text'])['accepted_v3']]
            row.update(seed=1136150000+c,readable_keys=readable,passed=obj['status']=='COMPLETE'and not readable);nr.append(row)
        else:
            p=read(ap);true=any(w['mechanical']==p['key']['mechanical']and all(g<0 or g==p['key']['naming'][o]for o,g in enumerate(w['naming']))for w in obj['keys'])
            w=choice.get('selected');correct=sum(a==b for a,b in zip(sum(w['text'],[]),sum(p['plaintext'],[])))if w else 0
            equivalent=False
            if w:
                nm=next(expand_family(w,83));equivalent=literal_encode('STABLE_EXTRACT',w['mechanical'],nm,w['text'])==p['ciphertext']
            texts={tuple(sum(w_['text'],[]))for w_ in obj['keys']};unique=len(texts)==1
            passed=obj['status']=='COMPLETE'and true and equivalent and correct>=.98*sum(L)and(not unique or correct==sum(L))
            row.update(seed=p['seed'],true_key_member=true,correct_characters=correct,total_characters=sum(L),selected_exact=correct==sum(L),residual_ciphertext_equivalent=equivalent,plaintext_unique_in_complete_set=unique if obj['status']=='COMPLETE'else None,passed=passed);pr.append(row)
    powered=len(pr)==2 and len(nr)==2 and all(r['passed']for r in pr+nr)
    write(R/'PILOT1136.json',dict(POWERED=powered,plants=pr,nulls=nr,all_outputs_sealed_before_grading=True,gate_triggered=powered,Eye_imports=0))
    clock('stage2_complete',POWERED=powered);checkpoint('stage2 sealed fresh pilot and strict-null grades')
if __name__=='__main__':main()
