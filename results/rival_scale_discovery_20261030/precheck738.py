from core738 import *
import subprocess
def main():
    clock('additional_controls_before');from run732 import enumerate_packet
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'brute732.cpp'),'-o',str(ROOT/'generated/brute738')],check=True)
    rows=read('ENUMERATOR_CONTROLS.json')['rows'] if (ROOT/'ENUMERATOR_CONTROLS.json').exists() else []
    key=constructed(5,3);text=[[0,1,2,(b%3),1,2] for b in range(9)]
    packet=dict(tag=738030000,params=dict(n=5,a=3,lengths=list(map(len,text))),ciphertext=encode(key,text))
    saved=read('generated/packets/732400000.input.json')
    for name,packet in ([] if rows else [('tiny738',packet),('saved_witness738',saved)]):
        start=time.monotonic();cat=enumerate_packet(packet,name,300,False);assert cat['complete']
        native=ROOT/f'generated/packets/{name}.native';brute=native.with_suffix('.brute.tsv')
        proc=subprocess.run([str(ROOT/'generated/brute738'),str(native),str(brute),'300',str(packet['params']['a'])],check=True,capture_output=True,text=True,timeout=300)
        def values(path):
            out={}
            for line in path.read_text().splitlines():
                f=line.split('\t');out[f[0],f[1]]=int(f[2])
            return out
        expected=values(brute);observed=values(native.with_suffix('.tsv'));assert expected==observed
        checked=[]
        truth=canon(x for b in (text if name=='tiny738' else read('generated/packets/732400000.answer.json')['plaintext']) for x in b)
        for row in [r for r in cat['rows'] if r['plaintext']!=truth][:8]:
            tx=split(row['plaintext'],packet['params']['lengths']);assert physical(row['key'],tx)==packet['ciphertext']
            enc=''.join(map(str,row['plaintext']));assert any(p[1]==enc for p in expected)
            checked.append(hashlib.sha256(enc.encode()).hexdigest())
        if name=='tiny738':assert len(checked)==8
        rows.append(dict(name=name,N=packet['params']['n'],A=packet['params']['a'],classes=len(cat['rows']),coefficient_cells=len(expected),
            exact_coefficient_equality=True,replayed_class_hashes=checked,seconds=time.monotonic()-start,brute_stats=json.loads(proc.stderr)))
    save('ENUMERATOR_CONTROLS.json',dict(status='PASS',rows=rows,checkpoint=clock('additional_controls_checkpoint')))
    from run738 import worker,PYTHON
    discovery=[]
    for tag in (463000000,463000006):
        stem=f'control738_{tag}'
        timing=worker([PYTHON,'-B',str(ROOT/'discovery/worker738.py'),str(tag),stem,'118'],120,f'generated/solver/{stem}.log')
        assert timing['returncode']==0 and not timing['timeout']
        out=read(f'generated/solver/{stem}.output.json');ref=read(f'generated/reference{tag}.json')['catalogue']['classes']
        got=sorted((tuple(r['plaintext']),r['source']) for r in out['classes'])
        want=sorted((tuple(r['plaintext']),r['source']) for r in ref)
        assert out['complete'] and got==want
        times=[r['found_seconds'] for r in out['classes']]
        assert times==sorted(times) and all(out['encoding_seconds']<=t<=out['seconds'] for t in times)
        assert sum(out['costs'].values())<=out['seconds']+.01
        discovery.append(dict(tag=tag,classes=len(got),complete=True,exact_classes_and_sources=True,costs=out['costs'],seconds=out['seconds']))
    save('DISCOVERY_CONTROLS.json',dict(status='PASS',rows=discovery,checkpoint=clock('discovery_controls_checkpoint')))
    # Freeze every adapter and consumer before any fresh production packet.
    x=read('CONTROL_CHECKLIST.json');assert x['status']=='PASS'
    for name in ('toy_enumerator','symmetry_reducer','symmetry_exhaustive_completion'):
        item=next(r for r in x['items'] if r['name']==name)
        item['supplementary_receipt']='ENUMERATOR_CONTROLS.json' if name=='toy_enumerator' else 'MECHANISM.json'
        item['supplementary_sha256']=digest(ROOT/item['supplementary_receipt'])
    for name in ('first_class_timer','plant_class_timer_post_seal','class_G_global_naming','proof_exhaustion_timer','layer_cost_counters','SAT_class_blocks','input_only_output_seal'):
        x['items'].append(dict(name=name,status='DONE',receipt='DISCOVERY_CONTROLS.json',sha256=digest(ROOT/'DISCOVERY_CONTROLS.json')))
    save('CONTROL_CHECKLIST.json',x)
    p=read('PROTOCOL.json');p['toy']['trend']='One-sided exact rank-sum permutation test125 vs500 among complete beyond-root-rival packets, using maximum A-top rival distance, ties handled by doubled midranks and exact subset-sum counting.250 descriptive. Also exact conditional binary linear trend across all3 lengths at distance>20.'
    p['pins']={str(f.relative_to(ROOT)):digest(f) for f in ROOT.rglob('*') if f.is_file() and 'generated' not in f.parts and f.suffix in ('.py','.cpp','.cjs','.md')}
    p['checkpoint']=clock('final_pre_packet_freeze');save('PROTOCOL.json',p)
    print('ADDITIONAL CONTROLS PASS',rows,flush=True)
if __name__=='__main__':main()
