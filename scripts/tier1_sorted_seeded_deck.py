"""Screen19 sorted dense small ranks; saved17/18 numeric trace transfer.
Prior helper functions copied as TEXT only; no old imports or execution.
Canonical access only for approved unresolved tuples."""
import argparse, collections, datetime as dt, gzip, hashlib, io, json, math
from pathlib import Path
import random, time, unicodedata
P=83
J=tuple([0]+[pow(x,-1,P) for x in range(1,P)])
DEADLINE=dt.datetime(2026,10,14,18,45,18,tzinfo=dt.timezone.utc)
OLD_INVENTORIES={'EN27':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
 'FI30':'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
 'EN31':'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
 'FI34':'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
GROUPS={'G24':(24,['east1','west1','east2']),'G20':(20,['east4','west4','east5'])}
NAMES=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
LENGTHS=dict(zip(NAMES,(99,103,118,102,137,124,119,120,114)))
SOURCE_BASE='results/grimm_small_cribs_20261012'
SOURCE_PINS={
 'COMPACT_PREFIXES.json':(400837,'192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3'),
 'ALPHABETS.json':(3855,'a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08'),
 'RESULT.json':(6146,'50a571e7a8e1b816398a7fef9f6deeb291e5b93df09c29a40dd30c023b16074e'),
 'INPUTS.json':(4745,'731485d2e436efc8cb771fef48676af5d8b218d30c2862caa315278387c841d2'),
 'MANIFEST.json':(2987,'7258a9c096718579ab1bc8e70fab3ac1a27b9a4f532f9532ce76c34b712212a2')}
RAW_PIN=(834847,'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08')
BODY_CAPS={'G24':9,'G20':5}
INVENTORIES={aid+'-UCS':''.join(sorted(chars,key=ord)) for aid,chars in OLD_INVENTORIES.items()}
OLD_IDS=list(OLD_INVENTORIES)
KEY_SOURCE='results/tier1_keyword_autokey_20261010/generated/KEYS.json'
KEY_PIN=(765762,'40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835')
PRIOR_BASES={17:'results/tier1_seeded_inverse_deck_20261014',18:'results/tier1_seeded_dictionary_deck_20261014'}
PRIOR_ALLOWED={17:['RESULT.json','INPUTS.json','MANIFEST.json','generated/TRIALS.jsonl.gz','generated/BODY_CRIBS.json','generated/SEED_BOOKS.json'],18:['RESULT.json','INPUTS.json','MANIFEST.json','FINALIZATION.json','TRIAL_SCHEMA.json','generated/TRIALS.jsonl.gz','generated/BODY_CRIBS.json','generated/KEY_REGISTRY.json.gz']}
OLD_SCRIPT_PINS={'scripts/tier1_seeded_inverse_deck.py':(51624,'9b16b9f37c5ddd7831624eb5fb6672558cf5d12c7a81e1cd1be48b3dcc309f6b'),'scripts/tier1_seeded_dictionary_deck.py':(52163,'24e52b13e83c0b9f5b5dc792459e1e702e0b640e12a2ea3473c4b7793b24b1f6')}
AUTHORITY=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','notes/SORTED_SEEDED_DECK_PLAN_20261014.md','notes/SEEDED_DICTIONARY_DECK_PLAN_20261014.md','notes/SEEDED_INVERSE_DECK_PLAN_20261014.md','notes/CYCLE82.md','data/research-map.json']
ASSUMPTIONS={'ordering':'same27/30/31/34 membership; Unicode-codepoint sort; dense zero-based ranks; separate -UCS IDs; source NFC/uppercase/NFC unchanged','seed':'NFC(word).lower UTF8; CRC32/BZIP2 nonreflected04C11DB7 init/xorFFFFFFFF; seed1+crc%2147483646','sampler':'advance16807*state%2147483647 before each binary64 -int(size*(state*-4.656612875e-10)); ascending0..82 removal,83draws including1','action':'J0=0,Jx=inverseF83; bodyj=p+v; emitD[j]; newD[i]=oldD[j+J(i)]','frame':'c0metadata,c1..15opaque header actions inferred from card; carry tobodyc16; rho erased/unrecovered','zero':'first overall headercut0 allowed; later zero repeats previous card; unused zero-cut letters retained; invalid/repeat stops before update','key':'1176 unchanged public literal representatives; complete(B,v); first bodycrib derivesv; globalv/everymember','transfer':'delta0=r_new(h0)-r_old(h0)mod83; v_new=v_old-delta0; saved q converts to(q+delta0)mod83; inspect full saved prefix/halt; ignore old mismatch stop; compatible ended trace unresolved','credit':'receipt-derived negatives zero new actual/canonical/reading/blind gate credit; source echoes/header replay zero plaintext evidence','budget_seconds':3600,'deadline_UTC':DEADLINE.isoformat()}
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()

def sha(raw):return hashlib.sha256(raw).hexdigest()

def encoded(obj):return (json.dumps(obj,ensure_ascii=True,sort_keys=True,indent=2)+'\n').encode('utf8')

def pin(path):
    raw=Path(path).read_bytes()
    return {'bytes':len(raw),'sha256':sha(raw)}

def checked(path,expected):
    value=pin(path)
    assert (value['bytes'],value['sha256'])==tuple(expected),str(path)
    return value

def write(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(encoded(obj))

def gzwrite(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);raw=encoded(obj)
    with path.open('xb') as stream:
        with gzip.GzipFile(fileobj=stream,mode='wb',mtime=0,filename='') as output:output.write(raw)
    return {'uncompressed_bytes':len(raw),'uncompressed_sha256':sha(raw)}

def no_duplicates(pairs):
    result={}
    for key,value in pairs:
        assert key not in result,'duplicate JSON key'
        result[key]=value
    return result

def load(path):return json.loads(Path(path).read_bytes().decode('utf8'),object_pairs_hook=no_duplicates)

def seed_bytes(word):
    return unicodedata.normalize('NFC',word).lower().encode('utf8')

def crc_bzip2(data):
    value=0xFFFFFFFF
    for byte in data:
        value^=byte<<24
        for _ in range(8):
            value=((value<<1)^(0x04C11DB7 if value&0x80000000 else 0))&0xFFFFFFFF
    return value^0xFFFFFFFF

def crc_oracle(data):
    table=[]
    for byte in range(256):
        value=byte<<24
        for _ in range(8):
            value=((value*2)^(0x04C11DB7 if value&0x80000000 else 0))%4294967296
        table.append(value)
    value=0xFFFFFFFF
    for byte in data:
        value=((value<<8)&0xFFFFFFFF)^table[((value>>24)^byte)&255]
    return value^0xFFFFFFFF

def draw(state,size):
    return -int(float(size)*(float(state)*-RNG_SCALE))

def sampled_book(seed):
    assert type(seed) is int and 1<=seed<RNG_P
    state=seed;pool=list(range(P));result=[];trace=[]
    while pool:
        state=(RNG_A*state)%RNG_P
        size=len(pool);index=draw(state,size)
        assert 0<=index<size
        label=pool.pop(index);result.append(label)
        trace.append({'size':size,'state':state,'index':index,'label':label})
    assert sorted(result)==list(range(P))
    return tuple(result),state,trace

def removal_oracle(source,seed):
    state=seed;indices=list(range(len(source)));result=[];trace=[]
    while indices:
        state=divmod(16807*state,2147483647)[1]
        size=len(indices)
        index=math.floor(float(size)*(float(state)*4.656612875e-10))
        picked=indices[index];indices=indices[:index]+indices[index+1:]
        label=source[picked];result.append(label)
        trace.append({'size':size,'state':state,'index':index,'label':label})
    return tuple(result),state,trace

def seed_record(word):
    assert isinstance(word,str)
    raw=seed_bytes(word);value=crc_bzip2(raw);seed=1+value%(RNG_P-1)
    base,end,trace=sampled_book(seed)
    return {'word':word,'seed_spelling':raw.decode('utf8'),'seed_UTF8_hex':raw.hex(),
            'seed_UTF8_sha256':sha(raw),'crc_unsigned':value,'seed':seed,'terminal_state':end,
            'draw_count':len(trace),'B':list(base),'B_bytes_sha256':sha(bytes(base))}

def cyclic_book(base):
    base=tuple(base);offset=base.index(0)
    return base[offset:]+base[:offset]

def initial(base,rho):return [base[(i+rho)%P] for i in range(P)]

def update(deck,j):return [deck[(j+J[i])%P] for i in range(P)]

def frame(stored,expected):
    assert set(stored)==set(expected)
    result={}
    for name,length in expected.items():
        values=stored[name]['values']
        assert len(values)==length and all(type(x) is int and 0<=x<P for x in values)
        assert all(a!=b for a,b in zip(values[1:],values[2:]))
        result[name]=values[1:]
    for capacity,members in GROUPS.values():
        assert all(result[member][:capacity]==result[members[0]][:capacity] for member in members)
    return result

class JsonLines:
    def __init__(self,path):
        path.parent.mkdir(parents=True,exist_ok=True);self.file=path.open('xb')
        self.output=gzip.GzipFile(fileobj=self.file,mode='wb',mtime=0,filename='')
        self.rows=0;self.bytes=0;self.hash=hashlib.sha256()
    def put(self,row):
        raw=(json.dumps(row,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('utf8')
        self.output.write(raw);self.rows+=1;self.bytes+=len(raw);self.hash.update(raw)
    def close(self):
        self.output.close();self.file.close()
        return {'rows':self.rows,'uncompressed_bytes':self.bytes,'uncompressed_sha256':self.hash.hexdigest()}

def numeric_encrypt(commands,base,rho,kind='direct'):
    deck=initial(base,rho);output=[];states=[list(deck)]
    if kind=='conjugate':f=[base[(J[i]+rho)%P] for i in range(P)]
    for j in commands:
        assert type(j) is int and 0<=j<P
        if kind=='conjugate':
            f=[f[J[(i+j)%P]] for i in range(P)];card=f[0];deck=[f[J[i]] for i in range(P)]
        else:
            card=deck[j]
            if kind=='scatter':
                changed=[None]*P
                for oldpos,value in enumerate(deck):changed[J[(oldpos-j)%P]]=value
                deck=changed
            else:deck=update(deck,j)
        output.append(card);states.append(list(deck))
    return output,states

def bootstrap(base,header):
    assert len(header)==15
    deck=list(base);cuts=[];states=[list(deck)];halt=None
    for index,card in enumerate(header):
        j=deck.index(card)
        if index>0 and j==0:
            halt={'header_event':index,'canonical_index':index+1,'status':'LATER_HEADER_ZERO_CUT_REPEAT','card':card}
            break
        cuts.append(j);deck=update(deck,j);states.append(list(deck))
        if index==0:
            assert deck==[base[(base.index(card)+J[i])%P] for i in range(P)]
    return {'deck':deck,'representative_rho':0,'rho_recovered':False,'cuts_rho0':cuts,
            'states':states,'halt':halt,'complete':halt is None and len(cuts)==15,
            'header_plaintext_credit':0,'header_key_evidence_credit':0}

def encrypt_body(ranks,v,start_deck):
    deck=list(start_deck);output=[];states=[list(deck)]
    for p in ranks:
        assert type(p) is int and 0<=p<P
        j=(p+v)%P;output.append(deck[j]);deck=update(deck,j);states.append(list(deck))
    return output,states

def decode_body(cipher,inventory,v,start_deck):
    deck=list(start_deck);ranks=[];events=[];states=[];halt=None
    for index,card in enumerate(cipher):
        states.append(list(deck));j=deck.index(card);p=(j-v)%P
        event={'body_event':index,'canonical_index':index+16,'card':card,'cut':j,'rank':p}
        if j==0:event['status']='BODY_ZERO_CUT_REPEAT'
        elif p>=len(inventory):event['status']='INVALID_SMALL_ALPHABET_RANK'
        else:event.update(status='VALID',letter=inventory[p])
        events.append(event)
        if event['status']!='VALID':halt=event;break
        ranks.append(p);deck=update(deck,j)
    return {'text':''.join(inventory[p] for p in ranks),'ranks':ranks,'events':events,'halt':halt,
            'complete':halt is None and len(ranks)==len(cipher),'state_after_prefix':deck,'states_before_events':states}

def body_derive(start_deck,first_card,first_rank):return (start_deck.index(first_card)-first_rank)%P

def messages(primary):
    raw=(primary/'data/derived/messages.json').read_bytes();assert (len(raw),sha(raw))==RAW_PIN
    return frame(json.loads(raw.decode('utf8'),object_pairs_hook=no_duplicates)['messages'],LENGTHS)

def evaluate_crib(keyid,aid,h,states,framed):
    row={'k':keyid,'a':aid,'h':h['id'],'f':0,'v':None}
    if aid not in h['eligible_inventory_ids']:row['s']='U';return row,False,None
    inventory=INVENTORIES[aid];ranks=[inventory.index(ch) for ch in h['text']]
    representative=h['members'][0];v=body_derive(states[representative],framed[representative][15],ranks[0]);row['v']=v
    failures=[]
    for member in h['members']:
        d=decode_body(framed[member][15:15+len(ranks)],inventory,v,states[member])
        if not d['complete'] or d['ranks']!=ranks:
            first=next((i for i,(a,b) in enumerate(zip(d['ranks'],ranks)) if a!=b),None)
            failures.append([member,first,d['halt'],d['ranks']])
    row['s']='C' if failures else 'H'
    if failures:row['fail']=failures
    return row,not failures,v

def packet(primary):
    folder=primary/SOURCE_BASE
    for name,expected in SOURCE_PINS.items():checked(folder/name,expected)
    source=load(folder/'COMPACT_PREFIXES.json');alphabets=load(folder/'ALPHABETS.json')
    assert source['schema']=='small_plaintext_cribs_grimm_supplement_v1'
    assert [r['id'] for r in alphabets['inventories']]==list(OLD_INVENTORIES)
    for row in alphabets['inventories']:
        chars=OLD_INVENTORIES[row['id']]
        assert row['characters']==chars and row['size']==len(chars)
        assert row['UTF8_sha256']==sha(chars.encode('utf8'))
        assert row['codepoints']==['U+%04X'%ord(ch) for ch in chars]
    identifiers=set();identities=set();eligibility=collections.Counter()
    assert len(source['hypotheses'])==312
    for h in source['hypotheses']:
        group,text=h['group'],h['text'];cap,members=GROUPS[group]
        assert h['id'] not in identifiers and (group,text) not in identities
        identifiers.add(h['id']);identities.add((group,text))
        assert h['members']==members and h['capacity']==cap and h['canonical_start']==1
        assert len(text)==h['length'] and 0<len(text)<=cap
        assert unicodedata.normalize('NFC',text)==text and unicodedata.normalize('NFC',text.upper())==text
        assert sha(text.encode('utf8'))==h['UTF8_sha256'] and h['shorter_than_group_capacity']==(len(text)<cap)
        expected=[]
        for aid,inventory in OLD_INVENTORIES.items():
            missing=sorted(set(text)-set(inventory))
            assert h['unsupported_by_inventory'].get(aid,[])==missing
            if not missing:expected.append(aid);eligibility[aid]+=1
        assert h['eligible_inventory_ids']==expected and h['origins']
    assert eligibility=={'EN27':126,'FI30':215,'EN31':166,'FI34':272}
    return source,alphabets

def clip_catalog(source):
    bins={};rows=[]
    for original in source['hypotheses']:
        group=original['group'];text=original['text'][:BODY_CAPS[group]]
        identity=(group,text)
        if identity not in bins:
            row={'id':'HB%03d'%(len(rows)+1),'group':group,'members':list(GROUPS[group][1]),
                 'canonical_start':16,'capacity':BODY_CAPS[group],'text':text,'length':len(text),
                 'UTF8_sha256':sha(text.encode('utf8')),'source_rows':[],
                 'eligible_inventory_ids':[],'unsupported_by_inventory':{}}
            for aid,inventory in OLD_INVENTORIES.items():
                missing=sorted(set(text)-set(inventory))
                if missing:row['unsupported_by_inventory'][aid]=missing
                else:row['eligible_inventory_ids'].append(aid)
            bins[identity]=len(rows);rows.append(row)
        rows[bins[identity]]['source_rows'].append({'source_id':original['id'],
            'source_text_UTF8_sha256':original['UTF8_sha256'],'source_length':original['length'],
            'source_capacity':original['capacity'],'source_canonical_start':original['canonical_start'],
            'clip_length':len(text),'origins':original['origins']})
    counts={'original_hypotheses':len(source['hypotheses']),'derived_body_hypotheses':len(rows),
            'clip_aliases':len(source['hypotheses'])-len(rows),
            'retained_source_rows':sum(len(r['source_rows']) for r in rows),
            'retained_origin_references':sum(len(o['origins']) for r in rows for o in r['source_rows']),
            'by_group':dict(collections.Counter(r['group'] for r in rows)),
            'eligibility':{aid:sum(aid in r['eligible_inventory_ids'] for r in rows) for aid in OLD_INVENTORIES}}
    return {'schema':'header_bootstrap_body_cribs_v1','source_packet':SOURCE_BASE+'/COMPACT_PREFIXES.json',
            'source_packet_pin':SOURCE_PINS['COMPACT_PREFIXES.json'],'clip_rule':'source-start Unicode9/5; no repair/padding',
            'hypotheses':rows,'counts':counts}


def loadgz(path):
    with gzip.open(path,'rt',encoding='utf-8') as f:return json.load(f,object_pairs_hook=no_duplicates)

def old_failure(f,aid,screen):
    if screen==17:
        name=f['message'];ranks=[OLD_INVENTORIES[aid].index(c) for c in f['decoded_prefix']]
        assert len(ranks)==f['observed_prefix_length']
        return name,ranks,f['halt'],f['first_mismatch_body_event']
    name,first,halt,ranks=f
    return name,ranks,halt,first

def convert_trace(ranks,halt,wanted,d0,v_old):
    numeric=list(enumerate(ranks));ended=halt is not None
    if halt is not None:
        event=halt['body_event'];assert event==len(ranks) and halt['canonical_index']==16+event
        assert 0<=halt['rank']<P and (halt['rank']+v_old)%P==halt['cut']
        numeric.append((event,halt['rank']))
    witness=None
    for event,q in numeric:
        assert 0<=q<P
        if event>=len(wanted):break
        converted=(q+d0)%P
        if witness is None and converted!=wanted[event]:witness=[event,q,converted,wanted[event],int(halt is not None and event==halt['body_event'])]
    if witness is None and halt is not None and halt['cut']==0 and halt['body_event']<len(wanted):
        witness=[halt['body_event'],halt['rank'],(halt['rank']+d0)%P,wanted[halt['body_event']],2]
    return witness,{'known_events':min(len(numeric),len(wanted)),'trace_ended':ended}

def controls(records):
    tests=[];fixtures=[]
    def passed(name,**numbers):tests.append({'name':name,'status':'PASS',**numbers})
    expected=[' ABCDEFGHIJKLMNOPQRSTUVWXYZ',' ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c4\u00c5\u00d6',' !,.?ABCDEFGHIJKLMNOPQRSTUVWXYZ',' !,.?ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c4\u00c5\u00d6']
    assert list(INVENTORIES.values())==expected
    for aid,inv in INVENTORIES.items():
        assert len(inv)==len(set(inv))==len(OLD_INVENTORIES[aid[:-4]])
        assert set(inv)==set(OLD_INVENTORIES[aid[:-4]]) and list(map(ord,inv))==sorted(map(ord,inv))
    passed('exact_membership_codepoint_orders_dense_ranks',inventories=4)
    shifts=0
    for aid,old in OLD_INVENTORIES.items():
        new=INVENTORIES[aid+'-UCS']
        for ch in old:
            delta=(new.index(ch)-old.index(ch))%P
            for v in range(P):
                nv=(v-delta)%P
                for q in range(P):assert (q+v)%P==((q+delta)%P+nv)%P;shifts+=1
    passed('all83_offsets_all83_numeric_rank_shift',checks=shifts)
    assert crc_bzip2(b'123456789')==crc_oracle(b'123456789')==0xFC891918
    for r in records[::127]:
        base,end,trace=sampled_book(r['seed']);ob,oe,ot=removal_oracle(list(range(P)),r['seed'])
        assert (base,end,trace)==(ob,oe,ot) and len(trace)==83
    passed('independent_CRC_removal_terminal_state',sampled_books=len(records[::127]))
    texts=[('WELCOME TO THE EYE PUZZLE ','THERE IS A SMALL SECRET HERE '),('HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4 \u00c5KE JA \u00d6INEN SALAISUUS ','T\u00c4SS\u00c4 ON PIENI SALAISUUS '),('WELCOME, EYE! THIS IS A SECRET. ','THERE IS A SECRET, YES? '),('HYV\u00c4\u00c4, \u00c5KE! \u00d6INEN SALAISUUS. ','T\u00c4SS\u00c4 ON SALAISUUS, KYLL\u00c4? ')]
    for ordinal,(aid,inv) in enumerate(INVENTORIES.items()):
        target=records[200+ordinal*200];base=sampled_book(target['seed'])[0];v=[17,19,23,29][ordinal]
        rng=random.Random(2200+ordinal);headers=[];bodies=[];starts=[];texts_full=[]
        for text in texts[ordinal]:
            text=(text*5)[:120];ranks=[inv.index(c) for c in text];commands=[0]+[rng.randrange(1,P) for _ in range(14)]
            header,states=numeric_encrypt(commands,base,ordinal+7);boot=bootstrap(base,header);assert boot['complete'] and boot['deck']==states[-1]
            body,bs=encrypt_body(ranks,v,boot['deck']);decoded=decode_body(body,inv,v,boot['deck']);assert decoded['complete'] and decoded['ranks']==ranks and decoded['text']==text
            assert numeric_encrypt(commands,base,ordinal+7,'scatter')==(header,states)
            assert encrypt_body(decoded['ranks'],v,boot['deck'])[0]==body
            headers.append(header);bodies.append(body);starts.append(boot['deck']);texts_full.append(text)
        fit=[]
        for r in records:
            b=sampled_book(r['seed'])[0];a=bootstrap(b,headers[0]);bb=bootstrap(b,headers[1]);cv=body_derive(a['deck'],bodies[0][0],inv.index(texts_full[0][0]))
            da=decode_body(bodies[0][:9],inv,cv,a['deck']);db=decode_body(bodies[1][:5],inv,cv,bb['deck'])
            if da['complete'] and da['text']==texts_full[0][:9] and db['complete'] and db['text']==texts_full[1][:5]:fit.append((r['id'],cv))
        assert fit==[(target['id'],v)],fit
        fixtures.append({'id':'SORTED-F%02d'%(ordinal+1),'rng_seed':2200+ordinal,'key_id':target['id'],'word':target['word'],'inventory':aid,'v':v,'B':list(base),'headers':headers,'bodies':bodies,'body_start':starts,'plaintext':texts_full,'recovered_exact':True,'full_body_reencrypted':True})
        passed('fresh_complete_key_full_body_fixture_%d'%(ordinal+1),dictionary_keys=1176,crib_lengths=[9,5],full_body_lengths=[120,120],unique_exact_keys=1)
    f=fixtures[0];base=f['B'];header=f['headers'][0];start=f['body_start'][0]
    for rho in range(P):assert bootstrap(initial(base,rho),header)['deck']==start
    passed('all83_initial_rotations_same_opaque_header_state',states=83)
    assert bootstrap(base,[header[0]]*15)['halt']['header_event']==1
    zero=decode_body([start[0]],INVENTORIES['EN27-UCS'],17,start)
    assert zero['halt']['status']=='BODY_ZERO_CUT_REPEAT' and zero['state_after_prefix']==start
    invalid=decode_body([start[(70+17)%P]],INVENTORIES['EN27-UCS'],17,start)
    assert invalid['halt']['rank']==70 and invalid['state_after_prefix']==start
    passed('header_zero_body_zero_invalid_stop_before_update')
    inv=INVENTORIES['EN27-UCS'];unused=encrypt_body([0,2],82,start)[0]
    assert decode_body(unused,inv,82,start)['text']==' B' and inv[1]=='A' and (1+82)%P==0
    passed('unused_zero_cut_letter_is_retained')
    h='A B';v=17;d0=1;cipher=encrypt_body([inv.index(c) for c in h],v,start)[0]
    old=decode_body(cipher,OLD_INVENTORIES['EN27'],v+d0,start)
    assert old['ranks']==[0] and old['halt']['rank']==82
    w,_=convert_trace(old['ranks'],old['halt'],[inv.index(c) for c in h],d0,v+d0)
    assert w is None and decode_body(cipher,inv,v,start)['text']==h
    passed('old_invalid_new_valid_ended_trace_stays_unresolved')
    inv=INVENTORIES['FI30-UCS'];h='\u00d6\u00c4A';actual='\u00d6\u00c4B';v=17;d0=1
    cipher=encrypt_body([inv.index(c) for c in actual],v,start)[0];old=decode_body(cipher,OLD_INVENTORIES['FI30'],v+d0,start)
    assert old['complete'] and old['ranks']==[28,26,1]
    assert next(i for i,(q,c) in enumerate(zip(old['ranks'],h)) if q!=OLD_INVENTORIES['FI30'].index(c))==1
    w,_=convert_trace(old['ranks'],None,[inv.index(c) for c in h],d0,v+d0)
    assert w[0]==2 and (old['ranks'][1]+d0)%P==inv.index(h[1])
    passed('do_not_stop_at_old_first_mismatch_accent_case')
    checks=0
    for aid,old in OLD_INVENTORIES.items():
        new=INVENTORIES[aid+'-UCS'];h='SAMMA';delta=(new.index(h[0])-old.index(h[0]))%P
        for v in range(P):assert encrypt_body([old.index(c) for c in h],v,start)==encrypt_body([new.index(c) for c in h],(v-delta)%P,start);checks+=1
    passed('constant_delta_literal_cipher_and_state_equivalence',cases=checks)
    cases=0
    for aid,old in OLD_INVENTORIES.items():
        new=INVENTORIES[aid+'-UCS'];d0=(new.index('A')-old.index('A'))%P
        for truth in ['A B','ACB','ABB','AB A','A A A']:
            cipher=encrypt_body([new.index(c) for c in truth],17,start)[0];trace=decode_body(cipher,old,(17+d0)%P,start)
            for h in ['A B','ACB','ABB','AB A','A A A']:
                wanted=[new.index(c) for c in h];w,_=convert_trace(trace['ranks'],trace['halt'],wanted,d0,(17+d0)%P)
                if w is not None:assert encrypt_body(wanted,17,start)[0]!=cipher[:len(wanted)] or w[4]==2
                if h==truth:assert w is None
                cases+=1
    passed('converted_negative_vs_literal_encoder_and_positive_controls',cases=cases)
    members=['east4','west4','east5'];body=fixtures[0]['bodies'][1];s=fixtures[0]['body_start'][1];inv=INVENTORIES['EN27-UCS'];v=fixtures[0]['v']
    assert all(decode_body(body[:5],inv,v,s)['text']==fixtures[0]['plaintext'][1][:5] for m in members)
    corrupt=list(body[:5]);corrupt[2]=s[(s.index(corrupt[0])+1)%P]
    assert decode_body(corrupt,inv,v,s)['text']!=fixtures[0]['plaintext'][1][:5]
    assert decode_body(body[:5],inv,(v+1)%P,s)['text']!=fixtures[0]['plaintext'][1][:5]
    passed('all_members_corruption_global_v_controls',members=3)
    rows=[{'q':[0,26,82],'w':None},{'q':[28,26,1],'w':[2,1,2,1,0]}];raw=b''.join((json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode() for x in rows)
    assert [json.loads(x) for x in gzip.decompress(gzip.compress(raw,mtime=0)).splitlines()]==rows
    passed('streaming_small_reference_roundtrip',rows=2)
    return {'schema':'sorted_seeded_controls_v1','UTC_finished':utc(),'status':'PASS','tests':tests,'passed':len(tests),'fresh_known_complete_effective_key_fixtures':4,'fixture_rng_seeds':[2200,2201,2202,2203],'blind_fitted_recovery_gate_credit':0,'canonical_reads':0},fixtures

RNG_P,RNG_A,RNG_SCALE=2147483647,16807,4.656612875e-10

def prepare(primary,out):
    started=time.monotonic();assert dt.datetime.now(dt.timezone.utc)<DEADLINE and not (out/'INPUTS.json').exists()
    sourcepin=pin(__file__);source,oldalphas=packet(primary);catalog=clip_catalog(source)
    assert catalog['counts']=={'original_hypotheses':312,'derived_body_hypotheses':239,'clip_aliases':73,'retained_source_rows':312,'retained_origin_references':760,'by_group':{'G24':134,'G20':105},'eligibility':{'EN27':171,'FI30':222,'EN31':179,'FI34':230}}
    held={}
    for rel,expected in OLD_SCRIPT_PINS.items():held[rel]=checked(primary/rel,expected)
    checked(primary/KEY_SOURCE,KEY_PIN);held[KEY_SOURCE]=pin(primary/KEY_SOURCE)
    public=load(primary/KEY_SOURCE);assert len(public['keys'])==1176;records=[];aliases=0
    for i,k in enumerate(public['keys']):
        assert k['id']=='K%04d'%(i+1) and sha(k['normalized'].encode())==k['normalization_sha256']
        raw=seed_bytes(k['literal']);assert raw==seed_bytes(k['normalized'])
        for alias in k['literal_aliases']:assert seed_bytes(alias)==raw;aliases+=1
        rec=seed_record(k['literal']);rec['id']=k['id'];records.append(rec)
    assert aliases==1201 and len({r['seed_UTF8_hex'] for r in records})==len({r['crc_unsigned'] for r in records})==len({r['seed'] for r in records})==len({cyclic_book(r['B']) for r in records})==1176
    prior={}
    for screen,base in PRIOR_BASES.items():
        folder=primary/base;manifest_data=load(folder/'MANIFEST.json');entries={r['path']:r for r in manifest_data['files']}
        for rel in PRIOR_ALLOWED[screen]:
            if rel=='MANIFEST.json':held[base+'/'+rel]=pin(folder/rel);continue
            entry=entries[rel];held[base+'/'+rel]=checked(folder/rel,(entry['bytes'],entry['sha256']))
        result=load(folder/'RESULT.json');inputs=load(folder/'INPUTS.json')
        assert result['status']=='COMPLETED' and result['actual_runs']==1 and not result['is_SIGNAL']
        assert result['source']==inputs['source']==manifest_data['source']==held['scripts/tier1_seeded_'+('inverse' if screen==17 else 'dictionary')+'_deck.py']
        for field in ['seed','sampler','action','header','body','zero','invalid']:assert result['settings'][field]==inputs['settings'][field]
        assert result['counts']['contradicted_pairs']==(6416 if screen==17 else 936736)
        assert result['counts']['eligible_complete_key_pairs']==result['counts']['contradicted_pairs']
        assert result['counts']['nominal_pairs']==(7648 if screen==17 else 1116608)
        assert load(folder/'generated/BODY_CRIBS.json')==json.loads(json.dumps(catalog))
        if screen==17:
            oldbooks=load(folder/'generated/SEED_BOOKS.json')['books'];assert len(oldbooks)==8
            for r,saved in zip(records[:8],oldbooks):
                assert seed_bytes(r['word'])==seed_bytes(saved['word'])
                for field in ['seed_UTF8_sha256','crc_unsigned','seed','B_bytes_sha256','terminal_state','B']:assert r[field]==saved[field]
        else:
            oldregistry=loadgz(folder/'generated/KEY_REGISTRY.json.gz')['records'];assert len(oldregistry)==1168
            for r,saved in zip(records[8:],oldregistry):
                assert r['id']==saved['id']
                for field in ['word','seed_UTF8_sha256','crc_unsigned','seed','B_bytes_sha256','terminal_state']:assert r[field]==saved[field]
            assert load(folder/'FINALIZATION.json')['order_and_cartesian_coverage_verified']
        prior[screen]={'result':result,'entries':entries,'path':base}
    tests,fixtures=controls(records)
    tests['tests'].append({'name':'source_clipping_dedup_origins_prior_catalog_identity','status':'PASS','rows':239,'original_rows':312,'origins':760});tests['passed']+=1
    for name,expected in SOURCE_PINS.items():held[SOURCE_BASE+'/'+name]=checked(primary/SOURCE_BASE/name,expected)
    assert pin(__file__)==sourcepin
    out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir(exist_ok=True)
    (out/'generated/SOURCE_SNAPSHOT.py').write_bytes(Path(__file__).read_bytes())
    write(out/'CONTROLS.json',tests);decoded={'generated/CONTROLS_TRUTH.json.gz':gzwrite(out/'generated/CONTROLS_TRUTH.json.gz',fixtures)}
    alphabets={'schema':'sorted_small_plaintext_inventories_v1','membership_source_pin':held[SOURCE_BASE+'/ALPHABETS.json'],'deck_size':83,'inventories':[{'id':aid,'characters':inv,'size':len(inv),'codepoints':['U+%04X'%ord(c) for c in inv],'UTF8_sha256':sha(inv.encode()),'old_membership_id':aid[:-4],'ordering':'ascending Unicode codepoint; zero-based dense ranks'} for aid,inv in INVENTORIES.items()]}
    write(out/'ALPHABETS.json',alphabets)
    newcatalog=json.loads(json.dumps(catalog))
    for h in newcatalog['hypotheses']:
        h['eligible_inventory_ids']=[a+'-UCS' for a in h['eligible_inventory_ids']]
        h['unsupported_by_inventory']={a+'-UCS':v for a,v in h['unsupported_by_inventory'].items()}
    newcatalog['counts']['eligibility']={a+'-UCS':v for a,v in catalog['counts']['eligibility'].items()}
    write(out/'generated/BODY_CRIBS.json',newcatalog)
    decoded['generated/KEY_REGISTRY.json.gz']=gzwrite(out/'generated/KEY_REGISTRY.json.gz',{'records':records,'public_packet_pin':held[KEY_SOURCE],'alias_forms':aliases})
    write(out/'TRANSFER_SCHEMA.json',{'schema':'sorted_seeded_transfer_v1','fields':{'k':'public keyID','a':'new -UCS inventoryID','h':'HB cribID; registry gives ordered three members','p':'prior screen17/18','l':'one-based prior stream line','v':'new effective offset','d':'first-character rank delta','c':'constantdelta flag','s':'U unsupported,T transferrednegative,N needsactual','w':'ordered member witnesses [event,oldq,convertedq,wantedrank,kind]; kind0prefix/1halt/2zero-cut; null is compatible trace','e':'known event count per member'},'transfer_credit':'zero new actual/canonical/reading/gate credit'})
    streams={n:JsonLines(out/('generated/'+n+'.jsonl.gz')) for n in ['TRANSFERS','NEEDS_ACTUAL']}
    counts=collections.Counter();byinv={aid:collections.Counter() for aid in INVENTORIES};byprior={};literal_counts={r['id']:collections.Counter() for r in records};hb=catalog['hypotheses'];pre={}
    for aid,old in OLD_INVENTORIES.items():
        new=INVENTORIES[aid+'-UCS']
        for h in hb:
            if aid in h['eligible_inventory_ids']:
                ds=[(new.index(c)-old.index(c))%P for c in h['text']];pre[(aid,h['id'])]=(ds[0],len(set(ds))==1,[new.index(c) for c in h['text']])
    assert sum(x[1] for x in pre.values())==310 and len(pre)==802
    wordids={r['seed_UTF8_hex']:r['id'] for r in records}
    try:
        for screen in [17,18]:
            pc=collections.Counter();prior[screen]['checked_stream_bytes']=0;hh=hashlib.sha256();line_count=0;ids=records[:8] if screen==17 else records[8:];perkey=collections.Counter();lastkey=None
            with gzip.open(primary/PRIOR_BASES[screen]/'generated/TRIALS.jsonl.gz','rb') as f:
                for line in f:
                    if line_count%8192==0:assert time.monotonic()-started<3600 and dt.datetime.now(dt.timezone.utc)<DEADLINE,'UNKNOWN cap/deadline; preserve receipts'
                    hh.update(line);prior[screen]['checked_stream_bytes']+=len(line);oldrow=json.loads(line);ordinal=line_count;line_count+=1
                    ki=((ordinal//239)%8) if screen==17 else ordinal//956;ai=(ordinal//1912) if screen==17 else (ordinal%956)//239;hi=ordinal%239;rec=ids[ki];aid=OLD_IDS[ai];h=hb[hi]
                    if screen==17:
                        assert wordids[seed_bytes(oldrow['word']).hex()]==rec['id'] and oldrow['inventory']==aid and oldrow['body_crib_id']==h['id']
                        status='U' if oldrow['status']=='UNSUPPORTED_BODY_CRIB' else 'C';assert oldrow['status'] in ['UNSUPPORTED_BODY_CRIB','BODY_CRIB_CONTRADICTION']
                        assert oldrow['group']==h['group'] and oldrow['crib_length']==h['length'];failures=oldrow.get('failures',[])
                    else:
                        assert oldrow['k']==rec['id'] and oldrow['a']==aid and oldrow['h']==h['id'] and oldrow['f']==0
                        status=oldrow['s'];assert status in ['U','C'];failures=oldrow.get('fail',[])
                    lastkey=rec['id'];row={'k':rec['id'],'a':aid+'-UCS','h':h['id'],'p':screen,'l':line_count};assert (status=='U')==(aid not in h['eligible_inventory_ids'])
                    if status=='U':row['s']='U';counts['unsupported']+=1;pc['unsupported']+=1
                    else:
                        d0,constant,wanted=pre[(aid,h['id'])];v_old=oldrow['v'];assert type(v_old)is int and 0<=v_old<P
                        row.update(d=d0,c=int(constant),v=(v_old-d0)%P);witnesses=[];known=[];names=[];assert len(failures)==3
                        for failure in failures:
                            name,ranks,halt,first=old_failure(failure,aid,screen);names.append(name)
                            assert all(type(q)is int and 0<=q<len(OLD_INVENTORIES[aid]) for q in ranks) and len(ranks)<=h['length']
                            oldwanted=[OLD_INVENTORIES[aid].index(c) for c in h['text']]
                            assert first==next((i for i,(q,w) in enumerate(zip(ranks,oldwanted)) if q!=w),None)
                            w,meta=convert_trace(ranks,halt,wanted,d0,v_old);witnesses.append(w);known.append(meta['known_events'])
                        assert names==h['members'];row.update(w=witnesses,e=known);negative=any(w is not None for w in witnesses)
                        if constant:assert negative,'constantdelta cannot rescue verified prior full-crib contradiction'
                        row['s']='T' if negative else 'N';category=('constant_delta_negative' if constant else 'changed_delta_trace_negative') if negative else 'needs_actual'
                        counts[category]+=1;pc[category]+=1;byinv[aid+'-UCS'][category]+=1;counts['members_accounted']+=3;pc['members_accounted']+=3
                        counts['member_negative_witnesses']+=sum(w is not None for w in witnesses);counts['halt_rank_witnesses']+=sum(w is not None and w[4]==1 for w in witnesses)
                        counts['eligible']+=1;pc['eligible']+=1
                        if not negative:streams['NEEDS_ACTUAL'].put(row)
                    counts['nominal']+=1;pc['nominal']+=1;literal_counts[rec['id']][row['s']]+=1;streams['TRANSFERS'].put(row)
                    if line_count%61184==0:print(json.dumps({'screen':screen,'prior_rows':line_count,'transferred':counts['constant_delta_negative']+counts['changed_delta_trace_negative'],'needs_actual':counts['needs_actual'],'elapsed_seconds':round(time.monotonic()-started,2)}),flush=True)
            saved=prior[screen]['entries']['generated/TRIALS.jsonl.gz']
            assert line_count==prior[screen]['result']['decoded_pins']['generated/TRIALS.jsonl.gz']['rows']
            assert prior[screen]['checked_stream_bytes']==saved['uncompressed_bytes'] and hh.hexdigest()==saved['uncompressed_sha256'];byprior[str(screen)]=dict(pc)
    finally:
        for n,s in streams.items():decoded['generated/'+n+'.jsonl.gz']=s.close()
    literal=[{'key_id':r['id'],'prior_screen':17 if int(r['id'][1:])<=8 else 18,'counts':dict(literal_counts[r['id']])} for r in records]
    assert counts['nominal']==1124256 and counts['unsupported']==181104 and counts['eligible']==943152
    assert counts['constant_delta_negative']==364560 and counts['changed_delta_trace_negative']+counts['needs_actual']==578592
    assert counts['members_accounted']==2829456 and len(literal)==1176 and pin(__file__)==sourcepin
    for rel,pinned in held.items():assert pin(primary/rel)==pinned
    context={rel:{'pin':pin(primary/rel),'text':(primary/rel).read_text(encoding='utf-8')} for rel in AUTHORITY};decoded['generated/CONTEXT_SNAPSHOT.json.gz']=gzwrite(out/'generated/CONTEXT_SNAPSHOT.json.gz',context)
    inputs={'schema':'sorted_seeded_inputs_v1','UTC_prepared':utc(),'source':sourcepin,'held_scientific_inputs':held,'context_provenance':{k:v['pin'] for k,v in context.items()},'settings':ASSUMPTIONS,'controls_pin':pin(out/'CONTROLS.json'),'canonical_expected_pin_not_read':{'path':'data/derived/messages.json','bytes':RAW_PIN[0],'sha256':RAW_PIN[1]},'canonical_reads':0,'actual_runs':0,'source_reuse':'selected17/18 helpers copied as text only; no old execution/import','decoded_pins':decoded,'counts':dict(counts)};write(out/'INPUTS.json',inputs)
    summary={'schema':'sorted_seeded_transfer_summary_v1','counts':dict(counts),'by_inventory':{k:dict(v) for k,v in byinv.items()},'by_prior_screen':byprior,'source_counts':catalog['counts'],'controls_passed':tests['passed'],'fresh_known_fixtures':4,'canonical_reads':0,'new_actual_trials':0,'new_reading_items':0,'blind_gate_credit':0,'elapsed_seconds':round(time.monotonic()-started,3)};write(out/'TRANSFER_SUMMARY.json',summary)
    decoded['generated/KEY_TRIAL_ROWS.json.gz']=gzwrite(out/'generated/KEY_TRIAL_ROWS.json.gz',literal)
    reproduce='Python3.12 standard library, from geometry worktree:\n\npython scripts/tier1_sorted_seeded_deck.py --root C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle --out results/tier1_sorted_seeded_deck_FRESH --mode prepare\n\nNamed17/18 ignored generated trace packets are pinned dependencies; a fresh clone alone lacks them. Historical17/18 reproduction commands retain their hard deadline; a future actual regeneration requires a newly authorized window. This command performs only finite saved-receipt conversion, not historical actual reruns. Fixtures RNG2200..2203 use K0201/K0401/K0601/K0801 and9/5 cribs/full bodies. Every saved numeric prefix and halt is converted; all three ordered members, Cartesian coverage and decoded SHA/size are checked. Bulk stays under generated/. No family exclusion or blind gate credit. If unresolved remains, root must approve modeactual --root-approved for the sole canonical read; cap3600s/deadline18:45:18UTC apply.\n'
    (out/'REPRODUCE.md').write_text(reproduce,encoding='utf-8',newline='\n')
    if counts['needs_actual']==0:
        write(out/'RESULT.json',{'schema':'sorted_seeded_deck_result_v1','status':'COMPLETED_METADATA_ONLY_NOTHING','UTC_finished':utc(),'counts':dict(counts),'source':sourcepin,'source_unchanged':True,'settings':ASSUMPTIONS,'controls_passed_before_transfer':tests['passed'],'fresh_known_complete_key_fixtures':4,'canonical_physical_reads':0,'actual_runs':0,'new_actual_trial_credit':0,'receipt_transferred_negatives':943152,'complete_crib_hits':0,'outputs':0,'reading_items':0,'blind_fitted_recovery_gate_credit':0,'is_SIGNAL':False,'decoded_pins':decoded,'limits':['Only1176 pinned book/sorted small ranks/239 body crib/inverseJ/opaque carry tuple closed.','All negatives from preserved17/18 traces; no new canonical test.','No nativeNoita/Eye seed provenance or general deck-family exclusion.']})
    manifest(out,sourcepin,decoded)
    print(json.dumps({'prepared':True,'source':sourcepin,'controls':tests['passed'],'fixtures':4,'counts':dict(counts),'metadata_complete':counts['needs_actual']==0,'canonical_reads':0}),flush=True)

def manifest(out,sourcepin,decoded):
    names=['CONTROLS.json','ALPHABETS.json','TRANSFER_SCHEMA.json','INPUTS.json','TRANSFER_SUMMARY.json','REPRODUCE.md','RESULT.json','ACTUAL_STARTED.json','READING_HANDOFF.json','generated/SOURCE_SNAPSHOT.py','generated/PRE_CONTROL_EPOCH01_SOURCE.py','generated/PRE_CONTROL_EPOCH02_SOURCE.py','generated/PRE_CONTROL_EPOCH03_SOURCE.py','IMPLEMENTATION.json','generated/BODY_CRIBS.json','generated/KEY_REGISTRY.json.gz','generated/CONTROLS_TRUTH.json.gz','generated/CONTEXT_SNAPSHOT.json.gz','generated/TRANSFERS.jsonl.gz','generated/NEEDS_ACTUAL.jsonl.gz','generated/KEY_TRIAL_ROWS.json.gz','generated/ACTUAL_TRIALS.jsonl.gz','generated/KEYS.jsonl.gz','generated/OUTPUTS.jsonl.gz','generated/READINGS.jsonl.gz']
    names+=load(out/'IMPLEMENTATION.json').get('preserved_owned_files',[])
    files=[]
    for name in names:
        path=out/name
        if path.exists():files.append({'path':name,**pin(path),**decoded.get(name,{})})
    target=out/'MANIFEST.json'
    if target.exists():target=out/'ACTUAL_MANIFEST.json'
    write(target,{'schema':'sorted_seeded_raw_manifest_v1','UTC_created':utc(),'source':sourcepin,'files':files,'generated_must_remain_ignored':True,'regeneration':'REPRODUCE.md','dependencies':'Python3.12 standard library','fixture_rng_seeds':[2200,2201,2202,2203]})

def actual(primary,out,approved):
    assert approved and not (out/'RESULT.json').exists() and not (out/'ACTUAL_STARTED.json').exists()
    inputs=load(out/'INPUTS.json');assert pin(__file__)==inputs['source'] and inputs['counts']['needs_actual']>0
    assert pin(out/'CONTROLS.json')==inputs['controls_pin']
    for rel,pinned in inputs['held_scientific_inputs'].items():assert pin(primary/rel)==pinned
    assert dt.datetime.now(dt.timezone.utc)<DEADLINE
    write(out/'ACTUAL_STARTED.json',{'UTC_start':utc(),'source':inputs['source'],'root_approved':True,'actual_run':1})
    started=time.monotonic();framed=messages(primary);catalog=load(out/'generated/BODY_CRIBS.json');hb={h['id']:h for h in catalog['hypotheses']};records={r['id']:r for r in loadgz(out/'generated/KEY_REGISTRY.json.gz')['records']}
    streams={n:JsonLines(out/('generated/'+n+'.jsonl.gz')) for n in ['ACTUAL_TRIALS','KEYS','OUTPUTS','READINGS']};counts=collections.Counter();hits={};state_cache={}
    try:
        with gzip.open(out/'generated/NEEDS_ACTUAL.jsonl.gz','rt',encoding='utf-8') as f:
            for line in f:
                assert time.monotonic()-started<3600 and dt.datetime.now(dt.timezone.utc)<DEADLINE,'UNKNOWN cap/deadline; preserve partial rows'
                saved=json.loads(line);key=saved['k'];aid=saved['a'];h=hb[saved['h']]
                if key not in state_cache:
                    b=tuple(records[key]['B']);state_cache={key:{name:bootstrap(b,values[:15])['deck'] for name,values in framed.items()}}
                states=state_cache[key];row,fit,v=evaluate_crib(key,aid,h,states,framed);assert v==saved['v'];streams['ACTUAL_TRIALS'].put(row);counts['actual_eligible_tuples']+=1;counts['shared_member_checks']+=3
                if fit:hits.setdefault((key,aid,v),[]).append(h['id']);counts['crib_hits']+=1
                else:counts['contradictions']+=1
        assert counts['actual_eligible_tuples']==inputs['counts']['needs_actual']
        for (key,aid,v),origins in hits.items():
            states={name:bootstrap(tuple(records[key]['B']),values[:15])['deck'] for name,values in framed.items()};inv=INVENTORIES[aid];kid='%s/%s/V%02d'%(key,aid,v)
            decoded={name:decode_body(values[15:],inv,v,states[name]) for name,values in framed.items()}
            streams['KEYS'].put({'id':kid,'source_key_id':key,'inventory':aid,'v':v,'crib_ids':origins,'complete_effective_key':True,'all_nine_valid':all(d['complete'] for d in decoded.values())})
            for name,d in decoded.items():
                assert encrypt_body(d['ranks'],v,states[name])[0]==framed[name][15:15+len(d['ranks'])]
                streams['OUTPUTS'].put({'id':kid+'/'+name,'key':kid,'message':name,'text':d['text'],'ranks':d['ranks'],'body_complete':d['complete'],'halt':d['halt'],'prefix_reencrypted':True});counts['outputs']+=1;counts['ordinary_full_body_checks']+=int(d['complete'])
                seen={}
                for hid in origins:
                    h=hb[hid];known=h['length'] if name in h['members'] else 0;text=d['text'][known:]
                    if text:seen.setdefault(text,[]).append({'crib_id':hid,'known_body_events':known})
                for text,refs in seen.items():streams['READINGS'].put({'id':'R%07d'%(counts['readings']+1),'text':text,'length':len(text),'key':kid,'message':name,'origin_refs':refs,'body_complete':d['complete'],'halt':d['halt']});counts['readings']+=1
    finally:
        pins={'generated/'+n+'.jsonl.gz':s.close() for n,s in streams.items()}
    write(out/'RESULT.json',{'schema':'sorted_seeded_deck_result_v1','status':'COMPLETED_ACTUAL_PENDING_READING','UTC_finished':utc(),'source':inputs['source'],'counts':dict(counts),'canonical_physical_reads':1,'actual_runs':1,'receipt_transferred_negatives':inputs['counts']['constant_delta_negative']+inputs['counts']['changed_delta_trace_negative'],'settings':ASSUMPTIONS,'decoded_pins':pins,'is_SIGNAL':False,'blind_fitted_recovery_gate_credit':0})
    write(out/'READING_HANDOFF.json',{'reading_items':counts['readings'],'all_surviving_keys':len(hits),'required':'root reads every saved uncribbed FI/EN item; source echoes/header replay zero independent plaintext credit'})
    manifest(out,inputs['source'],{**inputs['decoded_pins'],**pins})
    print(json.dumps({'actual_completed':True,'counts':dict(counts),'canonical_reads':1}),flush=True)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True);parser.add_argument('--out',type=Path,required=True);parser.add_argument('--mode',choices=['prepare','actual'],required=True);parser.add_argument('--root-approved',action='store_true');args=parser.parse_args()
    primary=args.root.resolve();out=args.out.resolve()
    assert out.parent.name=='results' and out.parent.parent==Path(__file__).resolve().parent.parent
    if args.mode=='prepare':assert not args.root_approved;prepare(primary,out)
    else:actual(primary,out,args.root_approved)

if __name__=='__main__':main()
