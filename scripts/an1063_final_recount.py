"""Count saved calls and independently replay witnesses and retained plants."""
from an1063_common import *
definitions(ROOT/'scripts/tp1057_count_calls.py',{'parse'},globals())
def main():
    clock('final_recount_before')
    assert read(R/'DEVELOPMENT_OUTPUT_SEAL1063.json')['complete']
    phy={};definitions(ROOT/'scripts/hy1019_physical.py',{'physical_key','encrypt','decode'},phy)
    logs=[]
    for name in ['NATIVE_CALLS1063.jsonl','LADDER_NATIVE_CALLS1063.jsonl']:
        logs += [json.loads(v) for v in (G/name).read_text().splitlines()]
    by_name={z['name']:z for z in logs};assert len(by_name)==len(logs)
    inputs=sorted((G/'inputs').glob('*.in'));assert {p.stem for p in inputs}==set(by_name)
    rows=[];witnesses=0;chars=0
    for ip in inputs:
        z=by_name[ip.stem];p=parse(ip);op=G/'outputs'/(ip.stem+'.jsonl')
        assert sha(ip)==z['input']['sha256'] and sha(op)==z['output']['sha256']
        out=[json.loads(v) for v in op.read_text().splitlines()];hs=[v for v in out if v['type']=='witness']
        if ip.stem=='control_fault_duplicate':assert not out and z['exit_code']==3
        else:assert out[-1]['type']=='summary'
        for h in hs:
            pt=decode_legal(h['keyword'],h['q'],p['ct'],p['cr'],p['a'],p['n'])
            assert pt is not None and encrypt(h['keyword'],h['q'],pt,p['a'],p['n'])==p['ct']
            flat=sum(pt,[]);assert all(flat[a]==flat[b] for a,b in p['opens'])
            assert p['mode']!=1 or all(flat[a]==flat[b] for a,b in p['pairs'])
            if p['n']==83:
                assert phy['decode']('M61_A4',h['keyword'],h['q'],p['ct'],p['a'])==pt
                assert phy['encrypt']('M61_A4',h['keyword'],h['q'],pt,p['a'])==p['ct']
            witnesses+=1;chars+=sum(map(len,pt))
        rows.append(dict(name=ip.stem,input=pin(ip),output=pin(op),cap=p['cap'],native_seconds=out[-1]['seconds'] if out else 0,witnesses=len(hs),reencrypted_characters=len(hs)*sum(map(len,p['ct'])),kind='continuation' if ip.stem.startswith('pilot_') else 'control' if ip.stem.startswith('control_') else 'gate' if ip.stem.startswith('gate_') else 'development'))
    from an1063_plants import choose,measure
    plant_rows=[];null_rows=[];independent_grades=[];equivalence=[];used_books=set();used_source_hashes=set()
    initial_fresh=read(G/'freshness_inventory.json');corrected_fresh=read(G/'freshness_CORRECTED1063_inventory.json')
    old_ids=set(initial_fresh['ids'])|set(corrected_fresh['ids']);old_hashes=set(initial_fresh['hashes'])|set(corrected_fresh['hashes'])
    geometry=read(OLD/'GEOMETRY1057.json')['passages']
    for role in ['development','gate']:
        sealpath=R/f'{role.upper()}_OUTPUT_SEAL1063.json'
        if not sealpath.exists():continue
        seal=read(sealpath);assert seal['complete']
        cases=read(R/f'{role.upper()}_INPUT_SEAL1063.json')['cases'];parents={};books=read(R/f'SOURCES_{role.upper()}1063.json')['books']
        for b in books:
            for k in ['raw','normalized','segments']:assert sha(b[k]['path'])==b[k]['sha256']
            triple={b['raw_sha256'],b['normalized_sha256'],b['collapsed_sha256']}
            assert b['book'] not in old_ids and b['book'] not in used_books and not triple&(old_hashes|used_source_hashes)
            used_books.add(b['book']);used_source_hashes.update(triple)
        for c in cases:
            if c['kind']!='plant':continue
            p=read(c['packet']['path']);a=read(c['answer']['path']);parents[c['case']]=p['ct'];framing(p['ct']);framing(a['text'])
            assert phy['encrypt']('M61_A4',a['w'],a['q'],a['text'],27)==p['ct']
            assert phy['decode']('M61_A4',a['w'],a['q'],p['ct'],27)==a['text']
            for h in geometry:assert a['text'][h['i']][h['start']:h['end']]==a['text'][h['j']][h['other_start']:h['other_end']]
            replay,source=choose(books,c['source_seed'],0);assert replay==a['text'] and canon(source)==canon(a['source'])
            _,visibility=measure(p['ct'],a['text']);assert visibility==c['visibility']
            plant_rows.append(dict(role=role,case=c['case'],characters=1027,all18copies=True,all36forks=True,source_and_seed_replay=True,visibility_recount=True))
        for c in cases:
            if c['kind']!='null':continue
            parent=parents[c['case']];child=read(c['packet']['path'])['ct'];cert=read(c['certificate']['path']);pf=cert['permutation'];flat=sum(parent,[]);cf=sum(child,[])
            assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(parent,child))
            assert all(x!=y for row in child for x,y in zip(row,row[1:]))
            assert all(lcp(parent[i],parent[j])==lcp(child[i],child[j]) for i,j in itertools.combinations(range(9),2))
            assert [x==y for x,y in zip(parent[0],parent[1])]==[x==y for x,y in zip(child[0],child[1])]
            assert all(not v or x==y for v,x,y in zip(cert['fixed'],flat,cf))
            assert all(not v or pf[x]==y for v,x,y in zip(cert['mask'],flat,cf))
            assert sorted(pf)==list(range(83)) and sum(x!=y for x,y in zip(flat,cf))>=30
            null_rows.append(dict(role=role,case=c['case'],characters=1027,structural_checks=True))
        case_by_name={c['name']:c for c in cases}
        for s in seal['streams']:
            c=case_by_name[s['case']];p=read(c['packet']['path']);st=s['stage'];out=[json.loads(v) for v in Path(st['output']['path']).read_text().splitlines()];hs=[v for v in out if v['type']=='witness']
            g=dict(role=role,case=c['name'],arm=s['arm'],emissions=len(hs),owner_pass=False)
            if c['kind']=='plant' and hs:
                a=read(c['answer']['path']);h=hs[0];text=phy['decode']('M61_A4',h['keyword'],h['q'],p['ct'],27);correct=sum(x==y for aa,bb in zip(a['text'],text) for x,y in zip(aa,bb));assert phy['encrypt']('M61_A4',h['keyword'],h['q'],text,27)==p['ct']
                g.update(correct=correct,owner_pass=correct>=1007 and h['seconds_at_emit']<=p['cap'],first_emission_seconds=h['seconds_at_emit'],residuals_certified=True)
                residuals=[j for j,(x,y) in enumerate(zip(sum(a['text'],[]),sum(text,[]))) if x!=y]
                equivalence.append(dict(role=role,case=c['name'],arm=s['arm'],keyword=h['keyword'],q=h['q'],correct=correct,residual_positions=residuals,recovered_plaintext_sha256=digest(text),ciphertext_sha256=digest(p['ct']),input=c['packet'],planted_answer=c['answer'],selected_output=st['output'],legal_key=True,independent_9body_reencryption=True,planted_9body_reencryption=True,certificate='The complete recovered alternative uses a legal bijective A4key and independently emits the identical1027ciphertextsymbols; every listed residual is part of that constructive equivalence witness.'))
            independent_grades.append(g)
        declared=read(R/('LADDER1063.json' if role=='development' else 'GATE1063.json'))
        for declared_row in declared['rows']:
            independent=next(g for g in independent_grades if g['role']==role and g['case']==declared_row['case'] and g['arm']==declared_row['arm'])
            assert independent['emissions']==declared_row['emissions'] and independent['owner_pass']==declared_row['owner_pass']
    old=read(OLD/'INDEPENDENT_CALL_RECOUNT1057.json');historical=read(OLD/'GENERATED_MANIFEST1057.json')
    for p in historical['files']:assert sha(p['path'])==p['sha256']
    for p in read(R/'LADDER_FREEZE1063.json')['files']:assert sha(p['path'])==p['sha256']
    write(R/'FINAL_RECOUNT1063.json',dict(status='PASS',new_task_native_calls=len(rows),historical1057_native_calls=old['native_calls'],combined_native_calls=old['native_calls']+len(rows),new_task_witnesses=witnesses,combined_witnesses=old['witnesses']+witnesses,new_task_witness_reencrypted_characters=chars,combined_witness_reencrypted_characters=old['witness_reencrypted_characters']+chars,rows=rows,plants=plant_rows,plant_replay_characters=1027*len(plant_rows),nulls=null_rows,null_structural_characters=1027*len(null_rows),independent_grades=independent_grades,historical_generated_unchanged=len(historical['files']),counting='Continuation8calls counted in new_task and not historical61. Historical controls/pilot witnesses count once. New source/known-key plant replays are separate from emitted witnesses.'))
    write(R/'EQUIVALENCE_NEW1063.json',dict(certificates=equivalence))
    clock('final_recount_checkpoint',combined_calls=old['native_calls']+len(rows),combined_witnesses=old['witnesses']+witnesses,reencrypted_witness_characters=old['witness_reencrypted_characters']+chars)
if __name__=='__main__':main()
