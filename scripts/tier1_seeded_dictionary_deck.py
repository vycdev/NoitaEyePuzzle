"""Tier1 screen18: source-ID dictionary extension of exact screen17 rules.
Source17 copied as TEXT only; streaming receipts; no old imports/execution."""
import argparse
import collections
import datetime as dt
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import time
import unicodedata

P=83
J=tuple([0]+[pow(x,-1,P) for x in range(1,P)])
DEADLINE=dt.datetime(2026,10,14,18,45,18,tzinfo=dt.timezone.utc)
WORDS=() # Controls initialize from the exact1168 expanded source representatives.
INVENTORIES={'EN27':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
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
AUTHORITY=('AGENTS.md','notes/SOLVE_GOAL.md','notes/SEEDED_DICTIONARY_DECK_PLAN_20261014.md')
TEXT_HELPERS=('scripts/tier1_seeded_inverse_deck.py',)
BODY_CAPS={'G24':9,'G20':5}
COPIED_SOURCE={'path': 'scripts/tier1_seeded_inverse_deck.py', 'bytes': 51624, 'sha256': '9b16b9f37c5ddd7831624eb5fb6672558cf5d12c7a81e1cd1be48b3dcc309f6b', 'reuse': 'exact source17 seed/encoder/decoder/clipping as TEXT only; new dictionary/streaming/controls; no import/run'}
ASSUMPTIONS={'deck':'one BZIP2/lowerUTF8/PM removal completeB; initialrho erased by first opaque header output',
 'seed':'NFC(word).lower().encode(utf8); CRC32/BZIP2 nonreflected poly04C11DB7 init/xorFFFFFFFF; 1+unsignedCRC%2147483646',
 'sampler':'advance16807*state%2147483647; j=-int(float(size)*(float(state)*-4.656612875e-10)); ascending0..82 remove/append,83draws inclsize1',
 'word_membership':'1168 source-ID-ordered public literal representatives, independent of plaintext; K0001..8 excluded with zero credit',
 'dictionary':'exact historical1176-row PUBLIC packet; preserve literal/aliases/origins; one seed recipe; exclude prior8 rotations',
 'receipt':'compact gzJSONL with shared sourceID/cribID/frame registry; one book/header-state block at a time; no dropped rows',
 'alias':'cyclic rotations exact;1176 unique seedbytes/CRC/seeds/books;8 prior17 aliases excluded; no scale/reflection gauge',
 'action':'headerj=D^-1(c); bodyj=p+v; newD[i]=oldD[j+J(i)]',
 'J':'J0=0; nonzero inverses in F83; all cards/positions ordinary',
 'key':'effective complete key(B,v); no recoveredrho/83rhoaliases/scalegauge',
 'header':'c0 metadata; c1..15 opaque actions; firstj0 permitted; laterj0 repeats previouscard',
 'body':'c16 bodyevent0; exact carried headerstate; firstcribchar derivesv; no bodyreset',
 'zero':'unused zero-cut bodyletter retained; any actual bodycut0 repeats preceding header/body output',
 'invalid':'outside fixed inventory/repeatedoutput stop BEFOREupdate; no rankrepair',
 'crib':'new dedup(group,source-start9/5 clip) catalog; original IDs/hashes/origins preserved',
 'credit':'opaque header replay by construction gives zero plaintext/key evidence; body checks separate',
 'budget_seconds':3600,'deadline_UTC':DEADLINE.isoformat()}
KEY_SOURCE='results/tier1_keyword_autokey_20261010/generated/KEYS.json'
KEY_PIN=(765762,'40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835')
PRIOR_SOURCE='results/tier1_seeded_inverse_deck_20261014/generated/SEED_BOOKS.json'
PRIOR_PIN=(136787, '77fc0752dbc8d2165b4e281dcdaaefde5e1f38b252ff6642606b0b18026eb080')
ARTIFACTS=('CONTROLS.json','INPUTS.json','ACTUAL_STARTED.json','RESULT.json','READING_HANDOFF.json',
 'REPRODUCE.md','KEY_TRIAL_ROWS.json','TRIAL_SCHEMA.json',
 'generated/BODY_CRIBS.json','generated/KEY_REGISTRY.json.gz','generated/KEY_PACKET.json.gz',
 'generated/SOURCE_SNAPSHOT.py','generated/PACKET_SNAPSHOT.json.gz','generated/CONTEXT_SNAPSHOT.json.gz',
 'generated/CONTROLS_TRUTH.json.gz','generated/CONTROLS_STREAM.jsonl.gz',
 'generated/TRIALS.jsonl.gz','generated/KEYS.jsonl.gz','generated/OUTPUTS.jsonl.gz','generated/READINGS.jsonl.gz')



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


RNG_P,RNG_A,RNG_SCALE=2147483647,16807,4.656612875e-10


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


def book(word,inventory):
    # Inventory is intentionally irrelevant to seed-word eligibility.
    return tuple(seed_record(word)['B']),[]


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


def dictionary(primary):
    checked(primary/KEY_SOURCE,KEY_PIN);checked(primary/PRIOR_SOURCE,PRIOR_PIN)
    public=load(primary/KEY_SOURCE);old=load(primary/PRIOR_SOURCE)['books']
    rows=public['keys'];assert len(rows)==public['unique_normalized_keys']==1176
    prior={cyclic_book(r['B']):r['word'] for r in old};assert len(prior)==8
    seenbytes=set();seencrc=set();seenseed=set();seenbooks=set();records=[];excluded=[];aliases=0
    for index,row in enumerate(rows):
        assert row['id']=='K%04d'%(index+1)
        assert sha(row['normalized'].encode('utf8'))==row['normalization_sha256']
        raw=seed_bytes(row['literal']);assert raw==seed_bytes(row['normalized'])
        for alias in row['literal_aliases']:assert seed_bytes(alias)==raw;aliases+=1
        rec=seed_record(row['literal']);normal=cyclic_book(rec['B'])
        assert raw not in seenbytes and rec['crc_unsigned'] not in seencrc and rec['seed'] not in seenseed and normal not in seenbooks
        seenbytes.add(raw);seencrc.add(rec['crc_unsigned']);seenseed.add(rec['seed']);seenbooks.add(normal)
        if normal in prior:
            excluded.append({'id':row['id'],'prior_word':prior[normal],'new_credit':0});continue
        records.append({'id':row['id'],'word':row['literal'],'seed_UTF8_sha256':rec['seed_UTF8_sha256'],
            'crc_unsigned':rec['crc_unsigned'],'seed':rec['seed'],'B_bytes_sha256':rec['B_bytes_sha256'],
            'cyclic_book_bytes_sha256':sha(bytes(normal)),'terminal_state':rec['terminal_state'],
            'packet_source_id':row['id'],'literal_alias_count':len(row['literal_aliases']),'origin_count':len(row['origins'])})
    assert aliases==1201 and len(records)==1168 and [r['id'] for r in excluded]==['K%04d'%i for i in range(1,9)]
    meta={'public_key_representatives':1176,'literal_alias_forms':1201,'unique_seed_bytes':1176,
        'unique_crc32':1176,'unique_folded_seeds':1176,'unique_cyclic_book_classes':1176,
        'prior17_excluded_books':8,'new_unique_books':1168,'excluded':excluded,'normalization_mismatches':0}
    return records,public,meta


def packet(primary):
    folder=primary/SOURCE_BASE
    for name,expected in SOURCE_PINS.items():checked(folder/name,expected)
    source=load(folder/'COMPACT_PREFIXES.json');alphabets=load(folder/'ALPHABETS.json')
    assert source['schema']=='small_plaintext_cribs_grimm_supplement_v1'
    assert [r['id'] for r in alphabets['inventories']]==list(INVENTORIES)
    for row in alphabets['inventories']:
        chars=INVENTORIES[row['id']]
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
        for aid,inventory in INVENTORIES.items():
            missing=sorted(set(text)-set(inventory))
            assert h['unsupported_by_inventory'].get(aid,[])==missing
            if not missing:expected.append(aid);eligibility[aid]+=1
        assert h['eligible_inventory_ids']==expected and h['origins']
    assert eligibility=={'EN27':126,'FI30':215,'EN31':166,'FI34':272}
    return source,alphabets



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
            for aid,inventory in INVENTORIES.items():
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
            'eligibility':{aid:sum(aid in r['eligible_inventory_ids'] for r in rows) for aid in INVENTORIES}}
    return {'schema':'header_bootstrap_body_cribs_v1','source_packet':SOURCE_BASE+'/COMPACT_PREFIXES.json',
            'source_packet_pin':SOURCE_PINS['COMPACT_PREFIXES.json'],'clip_rule':'source-start Unicode9/5; no repair/padding',
            'hypotheses':rows,'counts':counts}


def preparation_data(primary):
    source,alphabets=packet(primary);catalog=clip_catalog(source);records,public,meta=dictionary(primary)
    counts=dict(catalog['counts']);counts.update(meta)
    assert counts['derived_body_hypotheses']==239 and counts['retained_source_rows']==312 and counts['retained_origin_references']==760
    assert counts['eligibility']=={'EN27':171,'FI30':222,'EN31':179,'FI34':230}
    counts.update(nominal_pairs=1168*239*4,unsupported_body_crib_pairs=1168*(956-802),
                  eligible_complete_key_pairs=1168*802,unsupported_word_pairs=0)
    assert counts['nominal_pairs']==1116608 and counts['unsupported_body_crib_pairs']==179872 and counts['eligible_complete_key_pairs']==936736
    return source,alphabets,catalog,counts,records,public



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


def finite_fixture_recovery(headerA,bodyA,ranksA,headerB,bodyB,ranksB,inventory):
    fits=[]
    for word in WORDS:
        base,missing=book(word,inventory)
        if missing:continue
        a=bootstrap(base,headerA);b=bootstrap(base,headerB)
        if not a['complete'] or not b['complete']:continue
        v=body_derive(a['deck'],bodyA[0],ranksA[0])
        da=decode_body(bodyA[:len(ranksA)],inventory,v,a['deck'])
        db=decode_body(bodyB[:len(ranksB)],inventory,v,b['deck'])
        if da['complete'] and db['complete'] and da['ranks']==list(ranksA) and db['ranks']==list(ranksB):
            fits.append({'word':word,'v':v,'B':list(base)})
    return fits


def controls(primary,out):
    global WORDS
    records,public,meta=dictionary(primary);WORDS=tuple(r['word'] for r in records)
    tests=[];fixtures=[]
    def passed(name,**numbers):tests.append({'name':name,'status':'PASS',**numbers})
    specs=(('EN27',WORDS[0],12,'HELLO WORLD THIS IS THE EYE MESSAGE ','WELCOME TO THE MOUNTAIN WE CAN SEE YOU '),
      ('FI30',WORDS[1],82,'TERVE KULKIJA T\u00c4M\u00c4 ON SALAISUUS ','TERVETULOA VUORELLE SILM\u00c4 KATSOO SINUA '),
      ('EN31',WORDS[2],0,'HELLO WORLD, THIS IS THE EYE.!','WELCOME TO THE MOUNTS, WE SEE YOU.!'),
      ('FI34',WORDS[3],77,'TERVEYS KULKIJA, SILM\u00c4 N\u00c4KEE SINUT.!','TERVETULOA VUORELLE, SALAISUUS ODOTTA A.!'))
    # The fourth source fixture is ordinary declared FI text, not a candidate source key.
    for ordinal,(aid,word,v,textA,textB) in enumerate(specs):
        rng=random.Random(202610141800+ordinal);inventory=INVENTORIES[aid];base,missing=book(word,inventory)
        assert not missing;rho=rng.randrange(P)
        validcuts={(p+v)%P for p in range(len(inventory))}
        nonletter=next(j for j in range(1,P) if j not in validcuts)
        commandsA=[0,nonletter]+[rng.randrange(1,P) for _ in range(13)]
        commandsB=commandsA[:2]+[rng.randrange(1,P) for _ in range(13)]
        headerA,hsA=numeric_encrypt(commandsA,base,rho)
        headerB,hsB=numeric_encrypt(commandsB,base,rho)
        for kind in ('scatter','conjugate'):
            w,s=numeric_encrypt(commandsA,base,rho,kind);assert w==headerA and s==hsA
            w,s=numeric_encrypt(commandsB,base,rho,kind);assert w==headerB and s==hsB
        passed('NEW_numeric_header_independent_oracles_%d'%ordinal,state_cells=2*16*P)
        ba=bootstrap(base,headerA);bb=bootstrap(base,headerB)
        assert ba['complete'] and bb['complete'] and ba['deck']==hsA[-1] and bb['deck']==hsB[-1]
        cells=0
        for trialrho in range(P):
            for header,b in ((headerA,ba),(headerB,bb)):
                first=initial(base,trialrho).index(header[0]);commands=[first]+b['cuts_rho0'][1:]
                wire,states=numeric_encrypt(commands,base,trialrho,'scatter')
                assert wire==header and states[1:]==b['states'][1:]
                assert states[1]==[base[(base.index(header[0])+J[i])%P] for i in range(P)]
                cells+=15*P
        passed('all83rho_entire_header_erasure_%d'%ordinal,rho_cases=166,state_cells=cells)
        assert commandsA[0]==0 and headerA[0]==initial(base,rho)[0] and nonletter not in validcuts
        passed('first_header_zero_and_nonletter_actions_%d'%ordinal,firstcut=0,nonlettercut=nonletter)
        ranksA=[inventory.index(ch) for ch in textA];ranksB=[inventory.index(ch) for ch in textB]
        assert all((p+v)%P!=0 for p in ranksA+ranksB)
        bodyA,bsA=encrypt_body(ranksA,v,ba['deck']);bodyB,bsB=encrypt_body(ranksB,v,bb['deck'])
        allcommands=commandsA+[(p+v)%P for p in ranksA]
        wire,states=numeric_encrypt(allcommands,base,rho,'conjugate')
        assert wire==headerA+bodyA and states[15:]==bsA
        da=decode_body(bodyA,inventory,v,ba['deck']);db=decode_body(bodyB,inventory,v,bb['deck'])
        assert da['complete'] and db['complete'] and da['text']==textA and db['text']==textB
        assert encrypt_body(da['ranks'],v,ba['deck'])[0]==bodyA
        assert encrypt_body(db['ranks'],v,bb['deck'])[0]==bodyB
        assert numeric_encrypt(ba['cuts_rho0'],base,0)[0]==headerA
        assert body_derive(ba['deck'],bodyA[0],ranksA[0])==body_derive(bb['deck'],bodyB[0],ranksB[0])==v
        fits=finite_fixture_recovery(headerA,bodyA,ranksA[:9],headerB,bodyB,ranksB[:5],inventory)
        planted={'word':word,'v':v,'B':list(base)};assert planted in fits
        fullmatches=[]
        for fit in fits:
            cb=tuple(fit['B']);ca=bootstrap(cb,headerA);cc=bootstrap(cb,headerB)
            aa=decode_body(bodyA,inventory,fit['v'],ca['deck']);ab=decode_body(bodyB,inventory,fit['v'],cc['deck'])
            if aa['complete'] and ab['complete'] and aa['text']==textA and ab['text']==textB:fullmatches.append(fit)
        assert planted in fullmatches
        passed('NEW_complete_effective_word_v_and_bodies_%d'%ordinal,prefix_fits=len(fits),full_truth_matches=len(fullmatches))
        assert encrypt_body(ranksA,v,initial(base,rho))[0]!=bodyA
        changedv=(v+1)%P
        changed=decode_body(bodyB[:5],inventory,changedv,bb['deck'])
        assert changed['ranks']!=ranksB[:5]
        passed('carried_not_reset_and_global_v_%d'%ordinal)
        badcard=ba['deck'][(len(inventory)+v)%P]
        bad=decode_body([badcard],inventory,v,ba['deck'])
        assert bad['halt']['status']=='INVALID_SMALL_ALPHABET_RANK' and bad['ranks']==[] and bad['state_after_prefix']==ba['deck']
        repeated=decode_body([ba['deck'][0]],inventory,v,ba['deck'])
        assert repeated['halt']['status']=='BODY_ZERO_CUT_REPEAT' and repeated['state_after_prefix']==ba['deck']
        corrupt=list(bodyA);corrupt[2]=ba['deck'][0]
        wrong=decode_body(corrupt[:9],inventory,v,ba['deck'])
        assert wrong['ranks']!=ranksA[:9]
        passed('invalid_stop_timing_first_body_repeat_corruption_%d'%ordinal)
        fixtures.append({'seed':202610141800+ordinal,'inventory':aid,'word':word,'v':v,
          'plant_rho_not_recovered':rho,'B':list(base),'header_commandsA':commandsA,'header_commandsB':commandsB,
          'headerA':headerA,'headerB':headerB,'body_startA':ba['deck'],'body_startB':bb['deck'],
          'bodyA_text':textA,'bodyB_text':textB,'bodyA':bodyA,'bodyB':bodyB,'prefix_fits':fits,
          'full_truth_matches':fullmatches,'rho_recovery_claim':False})
    return finish_controls(primary,out,tests,fixtures)


def finish_controls(primary,out,tests,fixtures):
    def passed(name,**numbers):tests.append({'name':name,'status':'PASS',**numbers})
    for fixture in fixtures:
        base=tuple(fixture['B']);rho=fixture['plant_rho_not_recovered'];deck=initial(base,rho)
        for j in range(P):
            direct=update(deck,j);wire,scatterstates=numeric_encrypt([j],base,rho,'scatter')
            assert direct==scatterstates[-1] and direct[0]==wire[0]==deck[j]
        assert all(J[J[i]]==i for i in range(P))
    passed('all83_inverse_positions_and_hold',physical_positions=332,state_cells=332*P)
    f=fixtures[0];base=tuple(f['B']);h=f['headerA']
    repeated=bootstrap(base,[h[0],h[0]]+h[2:])
    assert not repeated['complete'] and repeated['halt']['canonical_index']==2 and len(repeated['cuts_rho0'])==1
    assert repeated['deck']==update(list(base),base.index(h[0]))
    passed('later_header_zero_repeat_stops_before_update')
    unused=[]
    for fixture in fixtures:
        inventory=INVENTORIES[fixture['inventory']];p=(-fixture['v'])%P
        if p<len(inventory):
            letter=inventory[p];assert letter not in fixture['bodyA_text']+fixture['bodyB_text'];unused.append(letter)
            assert decode_body(fixture['bodyA'],inventory,fixture['v'],fixture['body_startA'])['complete']
    assert len(unused)>=2
    passed('unused_zero_cut_body_letters_allowed',fixtures=len(unused))
    commands=[base.index(0)]+[1]*14
    wire,states=numeric_encrypt(commands,base,0)
    assert wire[0]==0 and bootstrap(base,wire)['complete']
    passed('ordinary_cardlabel0_not_physical_cut0')
    stored={};expected={}
    for index,name in enumerate(NAMES):
        isB=name in GROUPS['G20'][1]
        values=(f['headerB']+f['bodyB']) if isB else (f['headerA']+f['bodyA'])
        stored[name]={'values':[(0,1,2,3,4,5,6,7,82)[index]]+values};expected[name]=len(values)+1
    framed=frame(stored,expected)
    assert all(bootstrap(base,values[:15])['complete'] for values in framed.values())
    assert all(values[15:]==(f['bodyB'] if name in GROUPS['G20'][1] else f['bodyA']) for name,values in framed.items())
    passed('distinct_c0_metadata_sharedheaders_and_body_geometry',messages=9,distinct_markers=9)
    dummy=[]
    for sid,text in (('X','ABCDE\u00c4'),('Y','ABCDE\u00d6'),('Z','ABCD!')):
        dummy.append({'id':sid,'group':'G20','text':text,'UTF8_sha256':sha(text.encode('utf8')),
            'length':len(text),'capacity':20,'canonical_start':1,'origins':[{'id':sid}]})
    clipped=clip_catalog({'hypotheses':dummy});rows=clipped['hypotheses']
    assert len(rows)==2 and rows[0]['text']=='ABCDE' and len(rows[0]['source_rows'])==2
    assert 'EN27' in rows[0]['eligible_inventory_ids'] and 'EN27' not in rows[0]['unsupported_by_inventory']
    assert 'EN27' not in rows[1]['eligible_inventory_ids'] and rows[1]['unsupported_by_inventory']['EN27']==['!']
    assert rows[0]['source_rows'][0]['source_text_UTF8_sha256']==sha(dummy[0]['text'].encode('utf8'))
    assert clipped['counts']['retained_origin_references']==3
    passed('clip_dedup_aliases_unicode_tail_eligibility_not_repair')
    assert crc_bzip2(b'123456789')==crc_oracle(b'123456789')==0xFC891918
    assert crc_bzip2(b'')==crc_oracle(b'')==0
    drawchecks=0
    for state in (1,2,16807,RNG_P//2,RNG_P-2,RNG_P-1):
        for size in range(1,84):
            expected=math.floor(float(size)*(float(state)*RNG_SCALE))
            assert draw(state,size)==expected and 0<=expected<size
            drawchecks+=1
    passed('independent_CRC_checkvectors_and_binary64_draw_boundaries',draw_checks=drawchecks)
    for word in WORDS:
        record=seed_record(word);raw=seed_bytes(word)
        assert crc_bzip2(raw)==crc_oracle(raw)
        oracle,end,trace=removal_oracle(tuple(range(P)),record['seed'])
        base,finish,actualtrace=sampled_book(record['seed'])
        assert oracle==base==tuple(record['B']) and end==finish==record['terminal_state'] and trace==actualtrace
        assert finish==record['seed']*pow(RNG_A,83,RNG_P)%RNG_P and len(trace)==83 and trace[-1]['size']==1
        for inventory in INVENTORIES.values():assert book(word,inventory)==(base,[])
    assert removal_oracle((42,),1)==((42,),RNG_A,[{'size':1,'state':RNG_A,'index':0,'label':42}])
    assert removal_oracle((),1)==((),1,[])
    assert seed_bytes('VA\u0308INA\u0308MO\u0308INEN')==seed_bytes('V\u00c4IN\u00c4M\u00d6INEN')
    assert seed_bytes('KOLMISILM\u00c4')==b'kolmisilm\xc3\xa4'
    assert seed_bytes('LUMIKKI')==b'lumikki'
    passed('all1168_seed_books_independent_removal_83steps_size1_unicode_plaintext_independence',books=len(WORDS))
    for fixture in fixtures:
        base=tuple(fixture['B']);header=fixture['headerA'];canonical=bootstrap(base,header)
        for offset in range(P):
            rotated=base[offset:]+base[:offset]
            assert cyclic_book(rotated)==cyclic_book(base)
            assert bootstrap(rotated,header)['states'][1:]==canonical['states'][1:]
    passed('all83_cyclic_book_aliases_postheader',book_cases=332)
    # Common action streams preserve a fixed card-label isomorphism for THIS operator.
    commands=[1,2,82,9,4,33,1,57,8]
    renamed=tuple((17*x+5)%P for x in base)
    original,os=numeric_encrypt(commands,base,0,'scatter')
    changed,cs=numeric_encrypt(commands,renamed,0,'conjugate')
    assert changed==[(17*x+5)%P for x in original]
    assert all(a!=b for a,b in zip(original,original[1:]))
    passed('selected_operator_common_actions_label_isomorphism_and_nonzero_no_repeat',events=len(commands))
    source,alphabets,catalog,counts,records,public=preparation_data(primary)
    passed('strict_expanded_packet_clipping_aliases_counts',source_rows=312,body_hypotheses=239,
        new_books=1168,eligible_pairs=936736,prior17_skipped=8)
    f=fixtures[0];base=tuple(f['B']);inventory=INVENTORIES[f['inventory']]
    framed={name:(f['headerB']+f['bodyB'] if name in GROUPS['G20'][1] else f['headerA']+f['bodyA']) for name in NAMES}
    states={name:bootstrap(base,values[:15])['deck'] for name,values in framed.items()}
    small=[]
    for gid,text in (('G24',f['bodyA_text'][:9]),('G20',f['bodyB_text'][:5]),
                     ('G24',f['bodyA_text'][:1]+'Z'+f['bodyA_text'][2:9]),('G20','AB\u00c4')):
        h={'id':'CONTROL%02d'%len(small),'group':gid,'members':GROUPS[gid][1],'text':text,
           'eligible_inventory_ids':[aid for aid,inv in INVENTORIES.items() if not set(text)-set(inv)]}
        row,fit,v=evaluate_crib('CONTROL',f['inventory'],h,states,framed);small.append(row)
    assert [r['s'] for r in small]==['H','H','C','U']
    stream=JsonLines(out/'generated/CONTROLS_STREAM.jsonl.gz')
    for row in small:stream.put(row)
    stream_pin=stream.close()
    with gzip.open(out/'generated/CONTROLS_STREAM.jsonl.gz','rt',encoding='utf8') as inp:restored=[json.loads(line) for line in inp]
    assert restored==small and collections.Counter(r['s'] for r in restored)=={'H':2,'C':1,'U':1}
    passed('streamed_vs_small_reference_order_values_counts',rows=4,decoded=stream_pin)
    repeated=decode_body([f['bodyA'][0],f['bodyA'][0]],inventory,f['v'],states['east1'])
    assert repeated['ranks']==[inventory.index(f['bodyA_text'][0])] and repeated['halt']['body_event']==1
    assert repeated['halt']['status']=='BODY_ZERO_CUT_REPEAT' and repeated['state_after_prefix']==update(states['east1'],(repeated['ranks'][0]+f['v'])%P)
    passed('later_body_zero_repeat_stops_before_update')
    truth=gzwrite(out/'generated/CONTROLS_TRUTH.json.gz',{'fixtures':fixtures,'known_not_blind':True})
    write(out/'CONTROLS.json',{'status':'PASS','created_UTC':utc(),'source':pin(Path(__file__)),
        'controls_passed':len(tests),'tests':tests,'fresh_complete_effective_key_fixtures':4,
        'fixture_seeds':[202610141800+i for i in range(4)],'truth_decoded':truth,
        'canonical_reads':0,'actual_runs':0,'rho_recovery_credit':0,'blind_fitted_recovery_gate_credit':0,
        'source_reuse':COPIED_SOURCE,'header_plaintext_credit':0,'header_key_evidence_credit':0})
    print(json.dumps({'mode':'controls','status':'PASS','checks':len(tests),'fresh_fixtures':4,'canonical_reads':0}))


def prepare(primary,out):
    assert not (out/'INPUTS.json').exists() and not (out/'ACTUAL_STARTED.json').exists()
    control=load(out/'CONTROLS.json');assert control['status']=='PASS' and control['fresh_complete_effective_key_fixtures']==4
    assert pin(Path(__file__))==control['source']
    source,alphabets,catalog,counts,records,public=preparation_data(primary)
    write(out/'generated/BODY_CRIBS.json',catalog)
    keysdecoded=gzwrite(out/'generated/KEY_REGISTRY.json.gz',{'records':records,'source_metadata':counts})
    publicdecoded=gzwrite(out/'generated/KEY_PACKET.json.gz',public)
    heldpaths=AUTHORITY+TEXT_HELPERS+(KEY_SOURCE,PRIOR_SOURCE)+tuple(SOURCE_BASE+'/'+name for name in SOURCE_PINS)
    held={relative:pin(primary/relative) for relative in heldpaths}
    assert held[COPIED_SOURCE['path']]=={k:COPIED_SOURCE[k] for k in ('bytes','sha256')}
    context={relative:(primary/relative).read_text(encoding='utf8') for relative in AUTHORITY+('notes/IDEAS.md',)}
    packetdecoded=gzwrite(out/'generated/PACKET_SNAPSHOT.json.gz',{'original':source,'alphabets':alphabets})
    contextdecoded=gzwrite(out/'generated/CONTEXT_SNAPSHOT.json.gz',context)
    (out/'generated/SOURCE_SNAPSHOT.py').write_bytes(Path(__file__).read_bytes())
    schema={'schema':'seeded_dictionary_trial_v1','frame_codes':{'0':'c0metadata,c1..15opaque,carrybodyc16'},
      'status_codes':{'U':'UNSUPPORTED_BODY_CRIB','C':'BODY_CRIB_CONTRADICTION','H':'COMPLETE_EFFECTIVE_CRIB_HIT'},
      'fields':{'k':'public key/sourceID; KEY_REGISTRY and KEY_PACKET','a':'inventory ID','h':'BODY_CRIBS ID; source_rows preserve original sourceIDs',
        'f':'frame code','s':'status code','v':'derived complete offset, null for unsupported',
        'fail':'all failed members: [name,first mismatch index,halt dict,identified rank prefix]'}}
    write(out/'TRIAL_SCHEMA.json',schema)
    write(out/'INPUTS.json',{'status':'READY_ZERO_CANONICAL_READS','created_UTC':utc(),'source':pin(Path(__file__)),
      'controls':pin(out/'CONTROLS.json'),'held':held,'body_catalog_pin':pin(out/'generated/BODY_CRIBS.json'),
      'key_registry_pin':pin(out/'generated/KEY_REGISTRY.json.gz'),'trial_schema_pin':pin(out/'TRIAL_SCHEMA.json'),
      'source_counts':counts,'key_registry_decoded':keysdecoded,'public_packet_decoded':publicdecoded,
      'packet_snapshot_decoded':packetdecoded,'context_snapshot_decoded':contextdecoded,
      'canonical_expected_pin_not_read':{'path':'data/derived/messages.json','bytes':RAW_PIN[0],'sha256':RAW_PIN[1]},
      'canonical_reads':0,'actual_runs':0,'settings':ASSUMPTIONS,'source_reuse':COPIED_SOURCE,
      'IDEAS_progress_provenance':pin(primary/'notes/IDEAS.md'),'no_rho_sweep_or_recovery':True})
    reproduce(out);manifest(out,prepared=True)
    print(json.dumps({'mode':'prepare','status':'READY','canonical_reads':0,'source_counts':counts}))



def held_verify(primary,out):
    inputs=load(out/'INPUTS.json')
    assert pin(Path(__file__))==inputs['source']==pin(out/'generated/SOURCE_SNAPSHOT.py')
    assert pin(out/'CONTROLS.json')==inputs['controls'] and pin(out/'generated/BODY_CRIBS.json')==inputs['body_catalog_pin']
    assert inputs['settings']==ASSUMPTIONS
    assert pin(out/'generated/KEY_REGISTRY.json.gz')==inputs['key_registry_pin']
    assert pin(out/'TRIAL_SCHEMA.json')==inputs['trial_schema_pin']
    for relative,expected in inputs['held'].items():assert pin(primary/relative)==expected,relative
    return inputs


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


def actual(primary,out,approved):
    assert approved and not (out/'ACTUAL_STARTED.json').exists() and not (out/'RESULT.json').exists()
    inputs=held_verify(primary,out);assert dt.datetime.now(dt.timezone.utc)<DEADLINE
    write(out/'ACTUAL_STARTED.json',{'UTC_start':utc(),'source':inputs['source'],'root_approved':True,'actual_run':1})
    start=time.monotonic();framed=messages(primary);catalog=load(out/'generated/BODY_CRIBS.json')
    registry=json.loads(gzip.decompress((out/'generated/KEY_REGISTRY.json.gz').read_bytes()).decode('utf8'))['records']
    assert len(registry)==1168
    counts=collections.Counter();statuscounts=collections.Counter();summaries=[]
    streams={name:JsonLines(out/('generated/'+name+'.jsonl.gz')) for name in ('TRIALS','KEYS','OUTPUTS','READINGS')}
    def cap():
        if time.monotonic()-start>=3600 or dt.datetime.now(dt.timezone.utc)>=DEADLINE:
            raise TimeoutError('UNKNOWN cap/deadline; preserve partial rows; no retry/exclusion')
    try:
        for ordinal,record in enumerate(registry):
            cap();keyid=record['id'];base,end,_=sampled_book(record['seed'])
            assert sha(bytes(base))==record['B_bytes_sha256'] and end==record['terminal_state']
            states={}
            for name,values in framed.items():
                got=bootstrap(base,values[:15]);assert got['complete']
                assert numeric_encrypt(got['cuts_rho0'],base,0)[0]==values[:15]
                states[name]=got['deck'];counts['opaque_header_replay_checks']+=1;counts['opaque_header_events']+=15
            perword=collections.Counter();hits={}
            for aid in INVENTORIES:
                for h in catalog['hypotheses']:
                    cap();row,fit,v=evaluate_crib(keyid,aid,h,states,framed)
                    counts['nominal_pairs']+=1;statuscounts[row['s']]+=1;perword[row['s']]+=1
                    if row['s']=='U':counts['unsupported_body_crib_pairs']+=1
                    else:
                        counts['eligible_complete_key_pairs']+=1;counts['shared_body_member_checks']+=len(h['members'])
                        counts['known_constraints_after_derivation']+=max(len(h['text'])-1,0)
                        if fit:hits.setdefault((aid,v),[]).append(h['id']);counts['compatible_pairs']+=1
                        else:counts['contradicted_pairs']+=1
                    streams['TRIALS'].put(row)
            for (aid,v),originids in hits.items():
                cap();inventory=INVENTORIES[aid]
                kid='%s/%s/V%02d'%(keyid,aid,v);counts['unique_complete_effective_keys']+=1
                origins=[h for h in catalog['hypotheses'] if h['id'] in originids]
                decoded={name:decode_body(values[15:],inventory,v,states[name]) for name,values in framed.items()}
                matches={group:[] for group in GROUPS}
                for h in catalog['hypotheses']:
                    if aid in h['eligible_inventory_ids'] and all(decoded[m]['text'].startswith(h['text']) and len(decoded[m]['ranks'])>=h['length'] for m in h['members']):
                        matches[h['group']].append(h['id'])
                counts['joint_source_pair_matches']+=len(matches['G24'])*len(matches['G20'])
                complete=all(d['complete'] for d in decoded.values());counts['all_nine_complete_body_keys']+=int(complete)
                streams['KEYS'].put({'id':kid,'source_key_id':keyid,'inventory':aid,'v':v,'origin_crib_ids':originids,
                  'matching_groups':matches,'effective_key_complete':True,'rho_recovered':False,'B_bytes_sha256':record['B_bytes_sha256'],
                  'all_nine_complete_bodies':complete})
                for name,d in decoded.items():
                    observed=framed[name][15:];prefix=len(d['ranks'])
                    assert encrypt_body(d['ranks'],v,states[name])[0]==observed[:prefix]
                    counts['identified_body_prefix_reencrypt_checks']+=1;counts['ordinary_full_body_checks']+=int(d['complete'])
                    counts['identified_body_characters']+=prefix;counts['invalid_body_halts']+=int(d['halt'] is not None)
                    streams['OUTPUTS'].put({'id':kid+'/'+name,'key':kid,'message':name,'text':d['text'],'ranks':d['ranks'],
                        'body_complete':d['complete'],'halt':d['halt'],'prefix_reencrypted':True,
                        'origin_crib_ids':originids,'header_plaintext_credit':0,'header_key_evidence_credit':0,'canonical_body_start':16})
                    counts['output_bodies']+=1
                    texts={}
                    for h in origins:
                        known=h['length'] if name in h['members'] else 0;text=d['text'][known:]
                        if text:texts.setdefault(text,[]).append({'crib_id':h['id'],'known_body_events':known})
                    for text,refs in texts.items():
                        rid='R%07d'%(counts['reading_items']+1)
                        streams['READINGS'].put({'id':rid,'text':text,'length':len(text),'key':kid,'message':name,
                          'source_key_id':keyid,'origin_refs':refs,'body_complete':d['complete'],'halt':d['halt']})
                        counts['reading_items']+=1;counts['reading_characters']+=len(text)
            summaries.append({'source_key_id':keyid,'literal':record['word'],'crc_unsigned':record['crc_unsigned'],
                'seed':record['seed'],'B_bytes_sha256':record['B_bytes_sha256'],'counts':dict(perword),
                'complete_effective_keys':len(hits),'source_packet_id':keyid})
            counts['books_processed']+=1
            if (ordinal+1)%64==0:print(json.dumps({'progress_books':ordinal+1,'of':1168,'elapsed_seconds':round(time.monotonic()-start,2),
                'crib_hits':counts['compatible_pairs'],'reading_rows':counts['reading_items']}),flush=True)
    finally:
        decodedpins={'generated/'+name+'.jsonl.gz':stream.close() for name,stream in streams.items()}
    assert counts['books_processed']==1168 and counts['nominal_pairs']==1116608
    assert counts['unsupported_body_crib_pairs']==179872 and counts['eligible_complete_key_pairs']==936736
    assert sum(statuscounts.values())==counts['nominal_pairs']
    counts.update(canonical_physical_reads=1,rho_recovered=0,rho_alias_trials=0,ordinary_header_plaintext_checks=0,
        ordinary_full_message_plaintext_checks=0,prior17_new_credit=0)
    held_verify(primary,out)
    write(out/'KEY_TRIAL_ROWS.json',{'schema':'seeded_dictionary_literal_rows_v1','rows':summaries,'shared_trial_schema':'TRIAL_SCHEMA.json'})
    result={'schema':'seeded_dictionary_deck_result_v1','status':'COMPLETED','UTC_finished':utc(),
        'elapsed_seconds':round(time.monotonic()-start,3),'counts':dict(counts),'statuses':dict(statuscounts),
        'source':inputs['source'],'source_unchanged':True,'source_counts':inputs['source_counts'],'decoded_pins':decodedpins,
        'actual_runs':1,'controls_passed_before_actual':load(out/'CONTROLS.json')['controls_passed'],
        'fresh_complete_effective_key_fixtures':4,'producer_displayed_readings':0,'producer_genuinely_read_readings':0,
        'blind_fitted_recovery_gate_credit':0,'is_SIGNAL':False,'settings':ASSUMPTIONS,
        'limits':['Header replay is constructed initialization,zero plaintext/key evidence.',
          'Complete effective key(word,v);rho erased/unrecovered.',
          'K0001..8 prior17 books excluded withzero new credit.',
          'Shared/imposed openings are compatibility,not independent plaintext confirmation.',
          'Only this1168-public-literal/one-recipe/book/operator/header-frame/239-crib tuple is closed.']}
    write(out/'RESULT.json',result)
    write(out/'READING_HANDOFF.json',{'status':'PENDING_ROOT_READING' if counts['reading_items'] else 'NO_NONEMPTY_UNCRIBBED_BODY_TEXT',
        'file':'generated/READINGS.jsonl.gz','output_file':'generated/OUTPUTS.jsonl.gz','rows':counts['reading_items'],
        'characters':counts['reading_characters'],'displayed':0,'read':0,'automatic_language_claim':False,'header_plaintext_credit':0})
    manifest(out)
    print(json.dumps({'mode':'actual','status':'COMPLETED','elapsed_seconds':result['elapsed_seconds'],'counts':dict(counts),
        'statuses':dict(statuscounts)}))



def reproduce(out):
    text=("Status: Tier1 dictionary extension of exact screen17; no verified plaintext claim.\n\n"
      "Python3.9+ standard library. NEW known fixture seeds202610141800..1803,sourceID K0009..K0012.\n"
      "Exact PUBLIC1176-key packet and source312-crib packet are named/pinned in INPUTS;prior17 excludes K0001..8.\n"
      "All bulk/catalog/snapshots start under ignored generated/. Use a NEW output folder.\n\n"
      "python scripts/tier1_seeded_dictionary_deck.py --primary PRIMARY --out results/FRESH --mode controls\n"
      "python scripts/tier1_seeded_dictionary_deck.py --primary PRIMARY --out results/FRESH --mode prepare\n"
      "python scripts/tier1_seeded_dictionary_deck.py --primary PRIMARY --out results/FRESH --mode actual --root-approved\n"
      "python scripts/tier1_seeded_dictionary_deck.py --primary PRIMARY --out results/FRESH --mode verify\n\n"
      "Actual requires root launch approval,is never retried,and respects October14 18:45:18UTC/3600s cap.\n"
      "One recipe:BZIP2(NFC(literal).lower UTF8),seed1+CRC%2147483646,83 PM removal draws including size1.\n"
      "One book/header block at a time;compact gzJSONL trials/keys/output/readings;no missing/dropped rows.\n"
      "TRIAL_SCHEMA describes shared source/key/crib/frame references;KEY_TRIAL_ROWS gives1168 literal rows.\n"
      "c0metadata,c1..15opaque infer-cut initialization,carry tobodyc16;J0=0 and nonzero field inverses.\n"
      "bodyj=p+v;emitD[j];newD[i]=oldD[j+J(i)]. Invalid rank/repeat stops BEFORE update;no repair.\n"
      "Header replay supplieszero plaintext/key evidence;rho erased,unrecovered;prior8 givezero new credit.\n"
      "Effective keys are(word,v);known controls are implementation checks,no blind fitted-key gate credit.\n")
    (out/'REPRODUCE.md').write_bytes(text.encode('utf8'))



def manifest(out,prepared=False):
    rows=[];names=list(ARTIFACTS)
    if (out/'PACKAGING_NOTE.json').exists():names.append('PACKAGING_NOTE.json')
    for filename in ('CONTROLS.json','INPUTS.json','MANIFEST.json','PREPARATION_MANIFEST.json','REPRODUCE.md',
                     'SOURCE.py','CONTROLS_TRUTH.json.gz','PACKET_SNAPSHOT.json.gz','CONTEXT_SNAPSHOT.json.gz'):
        oldpath='generated/PACKAGING_EPOCH01_'+filename
        if (out/oldpath).exists():names.append(oldpath)
    if not prepared:names.append('PREPARATION_MANIFEST.json')
    if (out/'ACTUAL_FAILED.json').exists():names.append('ACTUAL_FAILED.json')
    for epoch in range(1,101):
        for template in ('generated/CONTROL_EPOCH%02d_SOURCE.py','generated/CONTROL_EPOCH%02d_FAILURE.json'):
            name=template%epoch
            if (out/name).exists():names.append(name)
    for name in names:
        path=out/name
        if not path.is_file():
            assert prepared or (out/'ACTUAL_FAILED.json').exists(),name
            continue
        row={'path':name,**pin(path)}
        if name.endswith('.gz'):
            size=0;digest=hashlib.sha256()
            with gzip.open(path,'rb') as stream:
                while True:
                    chunk=stream.read(1048576)
                    if not chunk:break
                    size+=len(chunk);digest.update(chunk)
            row.update(uncompressed_bytes=size,uncompressed_sha256=digest.hexdigest())
        rows.append(row)
    result={'schema':'seeded_dictionary_raw_manifest_v1','UTC_created':utc(),
            'phase':'PREPARED_ZERO_CANONICAL' if prepared else 'FINAL','source':pin(Path(__file__)),
            'files':rows,'reproduction':'REPRODUCE.md','generated_must_remain_ignored':True,
            'historical_ignored_audit_dependencies':False}
    if prepared:write(out/'PREPARATION_MANIFEST.json',result)
    (out/'MANIFEST.json').write_bytes(encoded(result))


def control_epoch(primary,out):
    epoch=1
    while (out/('generated/CONTROL_EPOCH%02d_SOURCE.py'%epoch)).exists():epoch+=1
    path=out/('generated/CONTROL_EPOCH%02d_SOURCE.py'%epoch);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(Path(__file__).read_bytes())
    try:controls(primary,out)
    except Exception as error:
        write(out/('generated/CONTROL_EPOCH%02d_FAILURE.json'%epoch),
            {'status':'FAILED_BEFORE_CANONICAL','source':pin(path),'exception':repr(error),
             'canonical_reads':0,'actual_runs':0,'blind_recovery_gate_credit':0})
        raise


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--primary',type=Path,required=True);parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--mode',choices=('controls','prepare','actual','verify'),required=True)
    parser.add_argument('--root-approved',action='store_true');args=parser.parse_args()
    primary,out=args.primary.resolve(),args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if args.mode=='controls':control_epoch(primary,out)
    elif args.mode=='prepare':prepare(primary,out)
    elif args.mode=='actual':
        try:actual(primary,out,args.root_approved)
        except Exception as error:
            write(out/'ACTUAL_FAILED.json',{'status':'UNKNOWN','exception':repr(error),'source':pin(Path(__file__)),
                'actual_marker_present':(out/'ACTUAL_STARTED.json').exists(),'no_retry':True,'no_exclusion':True})
            manifest(out);raise
    else:
        for row in load(out/'MANIFEST.json')['files']:
            checked(out/row['path'],(row['bytes'],row['sha256']))
            if 'uncompressed_sha256' in row:
                size=0;digest=hashlib.sha256()
                with gzip.open(out/row['path'],'rb') as inp:
                    while True:
                        chunk=inp.read(1048576)
                        if not chunk:break
                        size+=len(chunk);digest.update(chunk)
                assert size==row['uncompressed_bytes'] and digest.hexdigest()==row['uncompressed_sha256']
        print(json.dumps({'mode':'verify','status':'PASS','scientific_reruns':0}))


if __name__=='__main__':main()
