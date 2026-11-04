"""Separate physical/table/accounting audit; imports no production menu decoder.

Eye inputs are hash-checked only here. There is no second Eye decode call.
Plant plaintext/key provenance, tables and card paths are independently rebuilt.
"""
from m70_990_common import *
import functools,struct

@functools.lru_cache(None)
def move(mechanism,A,a,value):
    result=list(range(83))
    if mechanism=='CL':
        read=list(range(0,3*A,3))
        for group in [read,[p for p in range(83)if p not in read]]:
            n=len(group);route=sorted(range(n),key=lambda r:((r+a+3*value)%5,(r+2*value+a//3)%n))
            for i in range(n):
                source=group[route[(i+1+a%3)%n]];destination=(group[route[i]]-1)%83;result[source]=destination
    else:
        read=[83*a//A for a in range(A)];swap=list(range(83))
        for group in [read[:14],[p for p in range(83)if p not in read][:13]]:
            size=len(group);M=size+size%2;ring=list(range(1,M));at=(a+value)%(M-1)
            positions=[0]+ring[at:]+ring[:at];pairs=[]
            for k in range(M//2):
                i,j=positions[k],positions[-1-k]
                if max(i,j)<size:pairs.extend([i,j])
            pairs.extend(i for i in range(size)if i not in pairs)
            for k in range(0,6,2):
                i,j=group[pairs[k]],group[pairs[k+1]];swap[i],swap[j]=swap[j],swap[i]
        result=[swap[(p-1)%83]for p in range(83)]
    assert sorted(result)==list(range(83));return tuple(result)

def keyparts(label,p):
    A=p['A'];delayed=p['mechanism']!='CL';payload=label.encode()
    priorities=[(hashlib.sha256(b'M70-native-deck\0'+payload+b'\0'+bytes([y])).digest(),y)for y in range(83)]
    deck=[y for _,y in sorted(priorities)];q=[deck.index(y)for y in range(83)]
    if delayed:word=[v%13 for v in hashlib.sha256(b'M70-native-action\0'+payload).digest()[:6]]
    else:
        chars=[abc(A).index(c)for c in label.lower()if c in abc(A)];word=[chars[i%len(chars)]for i in range(4)]
    moves=[move(p['mechanism'],A,a,word[a%len(word)])for a in range(A)]
    return word,q,moves

def encrypt(text,q,moves,p):
    A=p['A'];delayed=p['mechanism']!='CL';read=[83*a//A for a in range(A)]if delayed else list(range(0,3*A,3));out=[]
    for body in text:
        positions=q[:];row=[]
        for t,a in enumerate(body):
            h=sum(x+1 for x in body[max(0,t-3):t])if delayed else 0
            row.append(positions.index(read[(a+h)%A]))
            if delayed and t<3:positions=[(v-1)%83 for v in positions]
            else:positions=[moves[body[t-3]if delayed else a][v]for v in positions]
        out.append(row)
    return out

def source_replay(ans,p,book):
    parent=list(range(1027))
    def root(x):
        while parent[x]!=x:x=parent[x]
        return x
    def join(x,y):parent[root(y)]=root(x)
    for b,c,n in TREE:
        for j in range(n):join(OFF[b]+j,OFF[c]+j)
    for b,s,c,t,n in PAIRS:
        for j in range(-6,n):join(OFF[b]+s+j,OFF[c]+t+j)
    ids=[root(i)for i in range(1027)];adj=collections.defaultdict(set)
    for b,c,n in TREE:
        x,y=ids[OFF[b]+n],ids[OFF[c]+n];assert x!=y;adj[x].add(y);adj[y].add(x)
    stream=[abc(p['A']).index(c)for c in book];rng=random.Random(ans['seed']+100);values={}
    for b in range(9):
        offset=rng.randrange(max(1,len(stream)-L[b]));assert offset==ans['windows'][b]['source_offset']
        for j in range(L[b]):
            node=ids[OFF[b]+j]
            if node in values:continue
            forbidden={values[y]for y in adj[node]if y in values};site=offset+j
            while stream[site%len(stream)]in forbidden:site+=1
            values[node]=stream[site%len(stream)]
    result=[[values[ids[OFF[b]+j]]for j in range(L[b])]for b in range(9)]
    assert result==ans['text'];return result

def audit_tables(config):
    output=[];global_hashes=set();parts={};catalogs={}
    for p in config:
        keys=read(ROOT/p['menu_path']);catalogs[p['id']]=keys;raw=(ROOT/p['binary_path']).read_bytes()
        assert sha(ROOT/p['menu_path'])==p['menu_sha256']and sha(ROOT/p['binary_path'])==p['binary_sha256']
        assert struct.unpack_from('<4I',raw)==(990,len(keys),p['A'],int(p['mechanism']!='CL'))
        cursor=16;hashes=set();real=decoy=0
        for i,key in enumerate(keys):
            word,q,moves=keyparts(key['label'],p);parts[p['id'],i]=(word,q,moves)
            bank=[83*a//p['A']for a in range(p['A'])]if p['mechanism']!='CL'else list(range(0,3*p['A'],3));reader=[0]*83
            for a,pos in enumerate(bank):reader[pos]=a+1
            pulls=[bytes(m.index(dest)for dest in range(83))for m in moves]
            expected=bytes(q)+bytes(reader)+b''.join(pulls)
            assert raw[cursor:cursor+len(expected)]==expected,(p['id'],i,'binary recipe mismatch')
            cursor+=len(expected);kh=hashlib.sha256(bytes([p['A'],int(p['mechanism']!='CL')])+expected).hexdigest();hashes.add(kh);global_hashes.add(kh)
            # The emitted card leaves the entire reader bank at every update.
            assert all(mv[site]not in bank for mv in moves for site in bank)
            if key['kind']=='real':
                real+=1
                assert any(key['label']in (G/'assets'/v['build']/v['path']).read_text(errors='replace')or key['label']==Path(v['path']).stem for v in key['provenance'])
            else:decoy+=1
        assert cursor==len(raw)and real==p['real_keys']and decoy==p['decoy_keys']
        assert len(hashes)==len(keys),'Duplicate complete key within menu'
        output.append(dict(id=p['id'],real=real,decoy=decoy,unique_complete_keys=len(hashes),binary_bytes=len(raw),all_reader_departures_outside_bank=True))
    return output,len(global_hashes),parts,catalogs

def main():
    clock('5 independent recount before');freeze=read(R/'RUN_FREEZE990.json')
    for p,h in {**freeze['scripts'],**freeze['files']}.items():assert sha(ROOT/p)==h,p
    config=[p for p in read(R/'PROPOSALS990.json')['proposals']if p['kind']=='B'];byid={p['id']:p for p in config}
    table_rows,unique,parts,menus=audit_tables(config)
    records=[json.loads(s)for s in(R/'CALLS990.jsonl').read_text().splitlines()];assert len({r['name']for r in records})==len(records)==152
    witnesses=plants=characters=0;seals={}
    for phase in ['PILOT','GATE','EYE','EYE_NULL']:
        for p in config:
            seal=read(R/(phase+'_'+p['id']+'_SEAL990.json'))
            for v in seal['outputs']:
                if v['name']in seals:assert seals[v['name']]==v
                seals[v['name']]=v
    assert len(seals)==152
    for r in records:
        name=r['name'];p=byid[r['proposal']];ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl')
        assert sha(ip)==r['input_sha256']==seals[name]['input_sha256']
        assert sha(op)==r['output_sha256']==seals[name]['output_sha256']
        rows=[json.loads(s)for s in op.read_text().splitlines()];last=rows[-1]
        assert last['summary']and last['exhaustive']and r['exhaustive']
        assert r['domain']==r['keys_checked']==last['keys_checked']==len(menus[p['id']])
        assert r['hits']==last['hits']==len(rows)-1
        if name.startswith(('pilot_','gate_'))and '_n'not in name:
            ans=read(G/'answers'/(name+'.json'));ct=read(G/'inputs'/(name+'.json'))['ciphertext'];j=int(p['id'][1:])-1;i=int(name.rsplit('_',1)[1]);phase='pilot'if name.startswith('pilot')else'gate'
            seed=(990100000 if phase=='pilot'else 990200000)+1000*j+i;assert seed==ans['seed']
            assert random.Random(seed).randrange(p['real_keys'])==ans['hidden']
            bookrow=next(b for b in read(R/'SOURCES990.json')['books']if b['book']==ans['book'])
            assert sha(ROOT/bookrow['path'])==bookrow['normalized_sha256']
            text=source_replay(ans,p,(ROOT/bookrow['path']).read_text());word,q,moves=parts[p['id'],ans['hidden']]
            assert encrypt(text,q,moves,p)==ct;framing(ct)
            assert all(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])for b,s,c,t,n in PAIRS)
            assert len(rows)==2 and rows[0]['key_index']==ans['hidden']and rows[0]['text']==text
            consumers=[json.loads(s)for s in(G/'outputs'/(name+'_h0_consumer.jsonl')).read_text().splitlines()]
            assert consumers[-1]['exhaustive']and consumers[-1]['hits']==1 and consumers[0]['text']==text
            assert consumers[0]['w']==word and consumers[0]['q']==q
            inputseal=read(R/(phase.upper()+'_'+p['id']+'_INPUT_SEAL990.json'));v=next(v for v in inputseal['packets']if v['name']==name)
            assert sha(G/'answers'/(name+'.json'))==v['answer_sha256']and sha(G/'inputs'/(name+'.json'))==v['input_sha256']
            plants+=1;witnesses+=1;characters+=1027
        else:assert not rows[:-1],('Unexpected control/Eye full decode',name)
    consumers=[json.loads(s)for s in(R/'CONSUMER_CALLS990.jsonl').read_text().splitlines()]
    assert len(consumers)==48 and len({v['name']for v in consumers})==48
    for r in consumers:
        assert sha(G/'inputs'/(r['name']+'_consumer.in'))==r['input_sha256']
        assert sha(G/'outputs'/(r['name']+'_consumer.jsonl'))==r['output_sha256']
    gates=[read(R/('GATE_'+p['id']+'990.json'))for p in config]
    assert all(g['passed']and g['recovered']==4 and g['control_keys']==g['caps']==0 for g in gates)
    eyes=read(R/'EYE_RESULTS990.json');assert len(eyes)==8
    for j,e in enumerate(eyes):
        assert e['label']=='EYE_EMPTY'and e['real_keys']==e['decoy_keys']==e['null_keys']==e['caps']==0
        assert len(e['null_certificates'])==4
        for i,cert in enumerate(e['null_certificates']):
            assert cert['seed']==990900000+4*j+i and cert['label']=='NULL_CERTIFIED'
            assert cert['all_detected_parent_isomorphs_and_borders_protected']and any(v['changed']for v in cert['rows'])
    faultchecks=0
    sample=read(G/'answers/pilot_B01_0.json');p=config[0];_,q,moves=parts[p['id'],sample['hidden']];original=encrypt(sample['text'],q,moves,p)
    for fault in ['name','text','move']:
        qq=q[:];tt=[v[:]for v in sample['text']];mm=[list(v)for v in moves]
        if fault=='name':
            first=original[0][0];other=(first+1)%83;qq[first],qq[other]=qq[other],qq[first]
        if fault=='text':tt[0][0]=(tt[0][0]+1)%27
        if fault=='move':mm=[list(range(83))for _ in moves]
        assert encrypt(tt,qq,mm,p)!=original;faultchecks+=1
    summary=dict(passed=True,menu_rows=table_rows,nominal_complete_keys=sum(v['unique_complete_keys']for v in table_rows),globally_distinct_complete_keys=unique,sweeps=len(records),unchanged_consumer_calls=len(consumers),all_calls=len(records)+len(consumers),candidate_checks=sum(v['keys_checked']for v in records),full_witnesses=witnesses,planted_characters=characters,pilots=16,owner_gate_plants=32,owner_gates_passed=8,gate_nulls=64,eye_nulls=32,eye_runs=8,eye_real_entries=sum(p['real_keys']for p in config),eye_decoy_entries=sum(p['decoy_keys']for p in config),eye_null_candidate_checks=sum(v['keys_checked']for v in records if v['name'].startswith('eye_')and'_n'in v['name']),eye_keys=0,control_keys=0,caps=0,fault_checks=faultchecks,all_output_seals_verified=True,all_binary_tables_rebuilt_independently=True,source_key_seed_and_book_provenance_replayed=True,physical_and_unchanged_consumer_witnesses_verified=True,eye_input_values_not_parsed_in_recount=True,charged_sweep_cpu_seconds=sum(v['cpu_seconds']for v in records),sweep_wall_seconds=sum(v['wall_seconds']for v in records),readable_eye_text=False)
    write(R/'RECOUNT990.json',summary);clock('5 independent recount checkpoint',calls=summary['all_calls'],candidate_checks=summary['candidate_checks'],passed=True)
if __name__=='__main__':main()
