"""Literal artwork decks crossed with the unchanged magician/classic banks."""
import argparse, collections, itertools, json, pickle, shutil, struct, subprocess, sys, time
import environmental_keys_20261025 as t
import magician_procedures_20261024 as mag
import elmsley_and_classic_20261024 as elm
import developer_passphrase_procedures_20261024 as prior
mag.DEADLINE=elm.DEADLINE=t.DEADLINE.timestamp()
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
def guard():assert time.time()<t.DEADLINE.timestamp(),'hard deadline'
def material():
    guard();bs,_,olddecks,_=mag.material();es,_,_,_=elm.material()
    return [dict(b,family='magician') for b in bs]+[dict(b,family='classic') for b in es],olddecks
def mix(values):
    head=list(dict.fromkeys(v%83 for v in values));return bytes(head+[i for i in range(83) if i not in head])
def column(values):return bytes(sorted(range(83),key=lambda i:(values[i%len(values)],i)))
def controls():
    t.clock('native procedure controls, no Eye access')
    old=t.ROOT/'results/developer_passphrases_20261024';rec=json.loads((old/'PROCEDURE_CONTROLS.json').read_bytes());exe=old/'generated/procedures.exe';source=t.ROOT/'scripts/developer_passphrase_procedures_20261024.cpp'
    assert rec['native_source_sha256']==t.sha(source.read_bytes()) and rec['native_binary_sha256']==t.sha(exe.read_bytes())
    shutil.copyfile(exe,t.GEN/'procedures.exe')
    prior.task.OUT=t.OUT;prior.task.GEN=t.GEN;prior.task.DEADLINE=t.DEADLINE.timestamp();prior.task.guard=guard;prior.task.save=t.save
    prior.mag.DEADLINE=prior.elm.DEADLINE=t.DEADLINE.timestamp()
    prior.controls('environmental')
    # Independent source-deck constructors, including long numeric strings and spaces.
    import ast
    p=t.ROOT/'scripts/tier1_keyword_deck.py';tree=ast.parse(p.read_text(encoding='utf8'));nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='initial_deck'];ns={};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
    ks=t.load('generated/KEYS.json')['keys'];checks=0
    for k in ks:
        word=k['key'];assert mix(list(map(ord,word)))==bytes(ns['initial_deck'](word,'numericmix'));assert column(list(word))==bytes(ns['initial_deck'](word,'columnar'));checks+=2
    t.save('PROCEDURE_KEY_CONTROLS.json',dict(status='PASS',literal_constructor_comparisons=checks,source=t.pin(p),native_control=t.pin(t.OUT/'PROCEDURE_CONTROLS.json'),native_executable=t.pin(t.GEN/'procedures.exe'),native_source=t.pin(source),Eye_reads=0,gate_credit=0))

def prepare():
    t.clock('procedure artwork deck material, still no Eye access')
    assert t.load('PROCEDURE_KEY_CONTROLS.json')['status']=='PASS'
    banks,olddecks=material();historical={d for _,d in olddecks}
    oldkeys=json.loads((t.ROOT/'results/developer_passphrases_20261024/KEYS.json').read_bytes())['keys']
    for k in oldkeys:historical.add(mix(list(map(ord,k['key']))));historical.add(column(list(k['key'])))
    decks={};skips=[];declared=0
    def add(d,origin):
        nonlocal declared
        declared+=1;assert len(d)==83 and sorted(d)==list(range(83))
        if d in historical:skips.append(origin);return
        if d not in decks:decks[d]=dict(id=len(decks),deck=d,origins=[])
        decks[d]['origins'].append(origin)
    for k in t.load('generated/KEYS.json')['keys']:
        add(mix(list(map(ord,k['key']))),dict(key_id=k['id'],mode='ASCII_numericmix'))
        add(column(list(k['key'])),dict(key_id=k['id'],mode='literal_columnar'))
    for r in t.load('generated/CANDIDATES.json'):
        for reverse in [False,True]:
            vs=r['values'][::-1] if reverse else r['values'];mappings=itertools.permutations(range(r['radix'])) if r['radix'] else [None]
            for mapping in mappings:
                values=[mapping[int(v)] for v in vs] if mapping else vs;origin=dict(candidate=r['id'],reverse=reverse,mapping=mapping)
                add(mix(values),dict(origin,mode='numeric_values_mod83_mix'))
                add(column(values),dict(origin,mode='numeric_values_columnar'))
    ds=list(decks.values());p=t.GEN/'PROCEDURE_MATERIAL.pkl';p.write_bytes(pickle.dumps((banks,ds),protocol=4))
    t.save('generated/PROCEDURE_DECKS.json',[dict(id=d['id'],deck=list(d['deck']),origins=d['origins']) for d in ds]);t.save('generated/PROCEDURE_HISTORICAL_SKIPS.json',skips)
    t.save('PROCEDURE_PROTOCOL.json',dict(created_utc=t.utc(),banks=len(banks),families=dict(collections.Counter(b['family'] for b in banks)),declared_deck_constructions=declared,old_unique_decks=len(historical),historical_deck_declarations_skipped=len(skips),distinct_new_initial_decks=len(ds),internal_deck_aliases=declared-len(skips)-len(ds),bank_deck_pairs=len(banks)*len(ds),feasibility_configurations=len(banks)*len(ds)*83*4,read_slots=83,timings=['after','before'],frames=['c0 metadata','observed c0 initial left cut'],alphabets=['EN27','FI30'],scope='All2359 magician and2970 classic/Elmsley banks, unchanged action permutations. Literal ASCII/columnar and direct numerical-value deck readings. Exact initial-deck aliases covered by prior18-deck and developer-key screens are skipped; action aliases are preserved in displayed labels.',filter='Exact complete E1 necessity with250ms/10000-frontier/100000-node branching caps. Any complete E1 checks all nine. Caps UNKNOWN.',selection='Native longest-prefix top200, independently replayed with original Python deck decoder across all nine. No altered score.',material=t.pin(p),gate_credit=0))
    print('PROCEDURES',len(banks),len(ds),'configurations',len(banks)*len(ds)*332,flush=True)

def eye():
    p=t.ROOT/'data/derived/messages.json';raw=p.read_bytes();assert t.sha(raw)=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    return {n:json.loads(raw)['messages'][n]['values'] for n in NAMES}
def run():
    t.clock('procedure exact opening filter on artwork keys')
    assert t.load('PROCEDURE_KEY_CONTROLS.json')['status']=='PASS';banks,decks=pickle.loads((t.GEN/'PROCEDURE_MATERIAL.pkl').read_bytes());messages=eye();p=t.GEN/'PROCEDURE_MATERIAL.bin'
    with p.open('wb') as f:
        f.write(struct.pack('<III',len(banks),len(decks),9))
        for b in banks:
            qs=list(dict.fromkeys(b['qs']));f.write(struct.pack('<I',len(qs)));f.write(b''.join(qs))
        for d in decks:f.write(d['deck'])
        for n in NAMES:f.write(struct.pack('<I',len(messages[n])));f.write(bytes(messages[n]))
    cap=min(3300,int(t.DEADLINE.timestamp()-time.time()-900));assert cap>0
    cmd=[str(t.GEN/'procedures.exe'),str(p),str(t.GEN/'PROCEDURE_TOP.tsv'),str(t.OUT/'PROCEDURE_NATIVE.json'),str(cap)]
    with (t.GEN/'PROCEDURE_NATIVE_LOG.txt').open('w',encoding='utf8') as log:subprocess.run(cmd,cwd=t.ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=cap+5,check=True)
    rec=t.load('PROCEDURE_NATIVE.json');assert rec['configurations']==len(banks)*len(decks)*332
    print(json.dumps(rec),flush=True)
def inspect():
    t.clock('procedure independent source replay and complete diagnostics')
    banks,decks=pickle.loads((t.GEN/'PROCEDURE_MATERIAL.pkl').read_bytes());messages=eye();results=[];checks=0
    for line in (t.GEN/'PROCEDURE_TOP.tsv').read_text().splitlines():
        guard();bi,di,slot,before,frame,depth=map(int,line.split());b=banks[bi];d=decks[di];outputs=[]
        for j,n in enumerate(NAMES):
            wire=messages[n];deck=d['deck']
            if frame:deck=deck[wire[0]:]+deck[:wire[0]]
            result=mag.decode_core(mag.inverse(deck),wire[1:],mag.bank_groups(b,slot),b['chars'],slot,'before' if before else 'after',seconds=.25)
            assert result['status']!='UNKNOWN_CAP'
            if j==0:assert result['matched']==depth
            encoded=mag.encrypt_prefix(b,deck,result['text'],slot,'before' if before else 'after',include_next=bool(before and result['status']!='COMPLETE'));assert encoded[:result['matched']]==wire[1:1+result['matched']];checks+=1
            outputs.append(dict(message=n,**result))
        results.append(dict(bank=b['id'],family=b['family'],recipe=b['recipe'],numeric_map=b['map'],deck=di,slot=slot,before=before,frame=frame,origins=d['origins'],messages=outputs))
    t.save('generated/PROCEDURE_DISPLAYS.json',results);lines=[]
    for r in results:
        lines.append(f"{r['family']} {r['recipe']} {r['numeric_map']} deck{r['deck']} slot{r['slot']} before{r['before']} frame{r['frame']}")
        lines.append(' | '.join(m['message']+':'+m['text'] for m in r['messages']))
    (t.GEN/'PROCEDURE_READING.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
    t.save('PROCEDURE_INSPECTION.json',dict(status='EXACT_SOURCE_PREFIX_REPLAY_PASS_READING_PENDING',selected=len(results),message_prefix_reencryptions=checks,complete_selected_messages=sum(m['status']=='COMPLETE' for r in results for m in r['messages']),longest_prefix=max((m['matched'] for r in results for m in r['messages']),default=0),reading_pending=True,gate_credit=0))
    print('replay',len(results),checks,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['controls','prepare','run','inspect']);a=p.parse_args();globals()[a.stage]()
