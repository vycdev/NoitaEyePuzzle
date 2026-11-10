"""Input-only receipt replay and explicitly post-seal development anatomy."""
from pf1275_puzzle import *
def anatomy():
    import numpy as np
    assert (R/'SEAL_DEV.json').exists(),'SEAL_BEFORE_ANSWER_READ'
    rows=[]
    for lang in ('EN','FI'):
        tag='dev_'+lang;p=read(G/'inputs'/(tag+'.json'));q=truncated(p)
        a=read(ROOT/f'generated/pt1270/answers/pilot_{lang}.json');prefix=[row[:len(known)] for row,known in zip(a['plaintext'],q['crib'])]
        assert prefix==q['crib'];queries=collections.defaultdict(set);rs=model.banks()
        for row in prefix:
            for t,x in enumerate(row):
                site=rs[x]
                for j in reversed(row[:t]):queries[j].add(site);site=(a['T'][j][site]+1)%83
        base=G/'outputs'/(tag+'.json.prefix.json');probs=np.load(str(base)+'.marginals.npy');rd=read(str(base)+'.round.json');out=read(base)
        letters=[]
        for j in range(1,27):
            moved=[i for i,v in enumerate(a['T'][j]) if i!=v];qs=queries[j];choices=rd['top_choices'][str(j)]
            compatible=lambda move:all(move[i]==a['T'][j][i] for i in qs)
            letters.append(dict(letter=j,name=ABC[j],prefix_occurrences=sum(row.count(j) for row in prefix),moved_rows=len(moved),queried_rows=len(qs),queried_moved_rows=len(set(moved)&qs),moved_top1_correct=sum(int(np.argmax(probs[j,i]))==a['T'][j][i] for i in moved),rounded_query_compatible=compatible(rd['best_T'][j]),retained_query_compatible=sum(compatible(v['row']) for v in choices),scope='Queries use planted prefix trace after sealing; descriptive, no new recovery run or proof of move uniqueness.'))
        row=dict(language=lang,letters=letters,rounded_compatible_letters=sum(v['rounded_query_compatible'] for v in letters),no_retained_compatible=[v['name'] for v in letters if not v['retained_query_compatible']],soft_iterations=read(str(base)+'.soft.json')['iterations'],prefix_exact_status=out['status'],prefix_exact_reason=out['reason'],exact_progress=out.get('progress'),assumptions=out.get('assumptions'))
        if out.get('keys'):
            k=out['keys'][0];present={v for rr in p['crib'] for v in rr if v is not None};fw=forward(p,k['T'],present|{0})
            unknown=[(b,t) for b,rr in enumerate(fw['plaintext']) for t in range(len(rr)) if p['crib'][b][t] is None]
            wrong=[[b,t,a['plaintext'][b][t],fw['plaintext'][b][t]] for b,t in unknown if fw['plaintext'][b][t]!=a['plaintext'][b][t]]
            differences=[]
            for j in range(1,27):
                diff=[[i,a['T'][j][i],v] for i,v in enumerate(k['T'][j]) if v!=a['T'][j][i]]
                if diff:differences.append(dict(letter=j,name=ABC[j],rows=diff,queried_rows_differing=sum(i in queries[j] for i,_,_ in diff)))
            witnesses=[]
            for v in differences:
                j=v['letter'];T=[rr[:] for rr in k['T']];T[j]=a['T'][j][:]
                alternative=dict(T=T,q=k['q'],plaintext=q['crib']);model.verify(q,alternative)
                target=G/'checks'/f'prefix_{lang}_alternative_{j}.json';write(target,alternative)
                witnesses.append(dict(letter=j,name=ABC[j],certificate=pin(target),both_prefix_keys_legal=True))
            causal=None
            if fw['contradiction']:
                b,t=fw['contradiction']['cell'];site=rs[a['plaintext'][b][t]]
                for u in range(t-1,-1,-1):
                    j=a['plaintext'][b][u];true=a['T'][j][site];got=k['T'][j][site]
                    if true!=got:
                        causal=dict(message=b,emission=t,prior_letter_position=u,letter=j,name=ABC[j],action_row=site,planted_image=true,prefix_key_image=got,scope='First disagreement along planted inverse observation path, post-seal; not a solver oracle.');break
                    site=(true+1)%83
            row.update(prefix_key_differences=differences,independent_prefix_ambiguity_witnesses=witnesses,ambiguity_lower_bound=len(witnesses),first_contradiction_path_disagreement=causal,initial_forward=dict(contradiction=fw['contradiction'],suffix_positions_decoded=len(unknown),suffix_correct=len(unknown)-len(wrong),suffix_total=261,residuals=wrong,scope='Partial forward candidate before repair; not a complete certificate or readable-text claim.'))
        rows.append(row)
    dump('ANATOMY',dict(utc=utc(),postseal=True,rows=rows));return rows
def replay():
    clock('replay',True)
    for x in read(R/'PINS.json')['pins']:assert pin(ROOT/x['path'])==x
    for x in read(R/'FREEZE.json')['code']:assert pin(ROOT/x['path'])==x
    seals=0
    for x in read(R/'SEAL_DEV.json')['files']:assert pin(ROOT/x['path'])==x;seals+=1
    rows=[];keys=0
    for call in read(R/'DEV_CALLS.json')['calls']:
        for kind in ('input','output','log'):assert pin(ROOT/call[kind]['path'])==call[kind]
        p=read(ROOT/call['input']['path']);q=truncated(p);lang=call['tag'].split('_')[1]
        old=read(ROOT/f'generated/pt1270/inputs/pilot_{lang}_true.json');assert dict(old,cap=900)==p
        counts=[73,76,87,75,102,92,88,89,84];assert list(map(len,q['crib']))==counts and sum(counts)==766
        assert all(all(v is not None for v in row) for row in q['crib'])
        assert all(t+l<=counts[b] and u+l<=counts[c] for b,t,c,u,l in q['copies'])
        out=read(ROOT/call['output']['path'])
        for k in out.get('keys',[]):model.verify(p,k);keys+=1
        pp=read(G/'outputs'/(call['tag']+'.json.prefix.json'))
        for k in pp.get('keys',[]):model.verify(q,k)
        rows.append(dict(tag=call['tag'],prefix_lengths=counts,prefix_ties=len(q['copies']),only_prefix_ciphertext=True,old_input_only_cap_changed=True))
    children=[json.loads(v) for v in (R/'CHILDREN.jsonl').read_text().splitlines()];active=set();maximum=0
    for e in children:
        if e['event']=='launch':assert e['pid'] not in active;active.add(e['pid']);maximum=max(maximum,len(active))
        else:assert e['pid'] in active;active.remove(e['pid'])
    assert not active and maximum<=2
    clocks=[json.loads(v) for v in (R/'CLOCK.jsonl').read_text().splitlines()];minimum=min(v['free_bytes'] for v in clocks if v['stage'].startswith('child_'));assert minimum>=6*1024**3
    dump('REPLAY',dict(utc=utc(),status='PASS',inputs=rows,sealed_files_verified=seals,frozen_pins_verified=True,full_certificates_replayed=keys,children_launched=sum(v['event']=='launch' for v in children),all_children_reaped=True,max_solver_workers=maximum,minimum_free_bytes_before_solver=minimum,no_solver_rerun=True))
    print('REPLAY PASS',flush=True)
def manifest():
    files=[pin(v) for v in sorted(G.rglob('*')) if v.is_file() and '/tmp/' not in str(v) and '/cache/' not in str(v)]
    dependencies=read(ROOT/'results/tcpartial_1270_20261110/SOURCES.json')['books']
    dump('BULK_MANIFEST',dict(utc=utc(),files=files,public_source_bodies=[v['body'] for v in dependencies],development_inputs=[pin(ROOT/f'generated/pt1270/inputs/pilot_{lang}_true.json') for lang in ('EN','FI')],regeneration=['python -B scripts/pf1275_campaign.py setup','python -B scripts/pf1275_campaign.py dev','python -B scripts/pf1275_replay.py'],runtime='Python3.12, numpy, python-sat/cadical195; one numerical thread',seeds=dict(stage0=[1275000000000+i for i in range(10)],soft=1254),scope='Compact receipts tracked; arrays, exact solver files and logs ignored undergenerated/pf1275. Source restoration uses pinned1270public source URLs/body hashes and must write task-local files.'))
if __name__=='__main__':
    anatomy();replay();manifest();checkpoint('REPLAY',status='PASS')
