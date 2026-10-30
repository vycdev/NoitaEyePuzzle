"""Post-run validation only; does not alter any solver or decision rule."""
from core738 import *
import subprocess
from run738 import PYTHON
def main():
    clock('validation_before');pins=read('PROTOCOL.json')['pins'];pincheck=[]
    for sub,want in pins.items():
        got=digest(ROOT/sub);assert got==want,(sub,got,want);pincheck.append(sub)
    physical_rows=[];mechanisms=[]
    for row in read('N83_ROWS.json')['rows']:
        f=read(f'generated/n83/{row["tag"]}_{row["law"]}.json');p=f['packet']
        assert legal(p['key']) and physical(p['key'],p['plaintext'])==p['ciphertext']
        for r in f['rivals']:
            assert legal(r['key']) and physical(r['key'],r['plaintext'])==p['ciphertext']
            m=metric(p['plaintext'],r['plaintext'],p['key']['a'])
            assert all(m[k]==r[k] for k in m)
            if r['kind']=='PERIOD_TWO':
                k=p['key'];h=r['H'];pair=r['pair'];sig=list(range(k['a']));sig[pair[0]],sig[pair[1]]=pair[1],pair[0]
                assert compose(h,h)==list(range(83))
                assert all(compose(h,k['actions'][a])==compose(k['actions'][sig[a]],h) for a in range(k['a']))
                odd=sum(t%2 and a in pair for body in p['plaintext'] for t,a in enumerate(body))
                even=sum(not t%2 and a in pair for body in p['plaintext'] for t,a in enumerate(body))
                assert min(odd,even)==r['changed']
                shared=[dict(clock=n['clock'],bodies=n['bodies'],multiplicity=n['multiplicity']) for n in r['opening_nodes'] if n['multiplicity']>1]
                cycles=[];seen=set()
                for x in range(83):
                    if x in seen:continue
                    cycle=[];y=x
                    while y not in seen:seen.add(y);cycle.append(y);y=h[y]
                    if len(cycle)>1:cycles.append(cycle)
                mechanisms.append(dict(tag=row['tag'],law=row['law'],pair=pair,H_cycles=cycles,
                    Codd=odd,Ceven=even,changed=r['changed'],G=r['G'],clocks=r['clocks'],
                    shared_opening_nodes=shared,shared_opening_cell_cost=sum(n['multiplicity'] for n in shared),
                    singleton_cell_cost=r['changed']-sum(n['multiplicity'] for n in shared),
                    fixed_readers=k['read']==r['key']['read'],fixed_deck=k['deck']==r['key']['deck'],exact_physical_replay=True))
        physical_rows.append(dict(tag=row['tag'],law=row['law'],characters=1027,rivals=len(f['rivals']),status='PASS'))
    n83=read('N83_ROWS.json')['rows'];sources=[]
    for language in ('en','fi'):
        sources.extend([r['tag'] for r in n83 if r['law']=='K0_661' and r['language']==language][:4])
    assert len(sources)==8
    save('generated/regenerate_n83_jobs.json',sources)
    subprocess.run(['node','--v8-pool-size=1',str(ROOT/'factory738.cjs'),str(ROOT/'generated/regenerate_n83_jobs.json'),str(ROOT/'generated/regenerate_n83.json')],check=True)
    from source_bounds import old
    regenerated=[]
    for source in read('generated/regenerate_n83.json'):
        tag=source['tag'];stored=read(f'generated/n83/{tag}_K0_661.json')['packet']
        assert source['key']==stored['key'] and source['plaintext']==stored['plaintext']
        p=old.params(83,source['key']['a']);p.update(f=p['a'],m=1);k=old.make_key(p,random.Random(tag+10000))
        assert k==read(f'generated/n83/{tag}_EXT_613.json')['packet']['key']
        regenerated.append(dict(tag=tag,language=source['language'],source_primary_key_extension_key_equal=True))
    # A separate8 toy packets reproduce full input and evaluator primitives.
    from run732 import make_packet
    toy=[]
    for row in read('TOY_ROWS.json')['rows'][:8]:
        tag=int(row['id']);p,a=make_packet(tag,7,4,row['k'],row['arm'],True)
        assert canonical(p)==canonical(read(f'generated/packets/{tag}.input.json'))
        assert canonical(a)==canonical(read(f'generated/packets/{tag}.answer.json'))
        toy.append(dict(tag=tag,input_and_answer_equal=True))
    n11=[]
    if (ROOT/'N11_ROWS.json').exists():
        import importlib.util
        spec=importlib.util.spec_from_file_location('validate_factory738',ROOT/'discovery/common555.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
        for r in read('N11_ROWS.json')['rows']:
            tag=r['tag'];p,ct,a=c.history().make_case(11,4,tag)
            assert canonical(dict(tag=tag,params=p,ciphertext=ct))==canonical(read(f'generated/solver/packet{tag}.input.json'))
            assert canonical(a)==canonical(read(f'generated/evaluator/packet{tag}.answer.json'))
            n11.append(dict(tag=tag,input_and_answer_equal=True))
        seal=read('N11_OUTPUT_SEAL.json')
        for r in seal['rows']:assert digest(ROOT/r['output'])==r['sha256']
    # Final tables are constructed twice from serialized rows; the second
    # destination must actually be empty before the renderer is invoked.
    subprocess.run([PYTHON,'-B',str(ROOT/'tables738.py'),str(ROOT)],check=True)
    dest=ROOT/f'generated/table_rebuild_{int(time.monotonic()*1000)}';dest.mkdir();assert not list(dest.iterdir())
    subprocess.run([PYTHON,'-B',str(ROOT/'tables738.py'),str(dest)],check=True)
    assert canonical(json.loads((ROOT/'TABLES.json').read_text()))==canonical(json.loads((dest/'TABLES.json').read_text()))
    assert (ROOT/'TABLES.md').read_bytes()==(dest/'TABLES.md').read_bytes()
    save('TABLE_REBUILD.json',dict(status='PASS',initially_empty=str(dest.relative_to(ROOT)),canonical_JSON_equal=True,Markdown_bytes_equal=True,
        json_sha256=digest(ROOT/'TABLES.json'),markdown_sha256=digest(ROOT/'TABLES.md')))
    save('N83_MECHANISM_REPLAY.json',dict(status='PASS',rows=mechanisms))
    save('VALIDATION.json',dict(status='PASS',frozen_code_pins=pincheck,N83_physical=physical_rows,N83_seed_replays=regenerated,
        toy_seed_replays=toy,N11_seed_replays=n11,independent_brute_force_receipt='ENUMERATOR_CONTROLS.json',
        independently_rechecked_nontruth_toy_classes=sum(len(r['replayed_class_hashes']) for r in read('ENUMERATOR_CONTROLS.json')['rows']),
        tables='TABLE_REBUILD.json',checkpoint=clock('validation_checkpoint')))
    manifest=[]
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)))
    save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(r['bytes'] for r in manifest)))
    print('VALIDATION PASS',len(physical_rows),'N83 packets;',len(regenerated),'N83 seed replays;',len(toy),'toy seed replays;',len(n11),'N11 seed replays',flush=True)
if __name__=='__main__':main()
