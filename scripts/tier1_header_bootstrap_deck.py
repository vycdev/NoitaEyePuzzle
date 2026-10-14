"""Tier1 screen15: opaque inverse-pull header bootstrap and complete body key.
Book/schema/helper scaffold copied as TEXT from source14; no old import/run."""
import argparse
import collections
import datetime as dt
import gzip
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

P=83
J=tuple([0]+[pow(x,-1,P) for x in range(1,P)])
DEADLINE=dt.datetime(2026,10,14,18,45,18,tzinfo=dt.timezone.utc)
WORDS=('LUMIKKI','KOLMISILM\u00c4','NOITA','SAMPO','KALEVALA','V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN','LOUHI')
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
AUTHORITY=('AGENTS.md','notes/SOLVE_GOAL.md','notes/HEADER_BOOTSTRAP_DECK_PLAN_20261013.md')
BODY_CAPS={'G24':9,'G20':5}
COPIED_SOURCE={'path': 'scripts/tier1_keyword_inverse_deck.py', 'bytes': 35360, 'sha256': '7ab60fe52afdeb423e64e981b1b17b8593c75cb697b15f514aaf23e3efeddba5', 'reuse': 'book/schema/utilities as TEXT only; new bootstrap/body framing/controls; no old import/run'}
ASSUMPTIONS={'deck':'keyword completeB; initialrho erased by first opaque header output',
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
ARTIFACTS=('CONTROLS.json','INPUTS.json','generated/BODY_CRIBS.json','ACTUAL_STARTED.json','RESULT.json',
 'READING_HANDOFF.json','REPRODUCE.md','generated/SOURCE_SNAPSHOT.py','generated/CONTROLS_TRUTH.json.gz',
 'generated/PACKET_SNAPSHOT.json.gz','generated/CONTEXT_SNAPSHOT.json.gz','generated/TRIALS.jsonl.gz',
 'generated/KEYS.json.gz','generated/OUTPUTS.json.gz','generated/READINGS.json.gz','generated/HEADER_STATES.json.gz')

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


def book(word,inventory):
    assert unicodedata.normalize('NFC',word)==word and word.upper()==word
    missing=sorted(set(word)-set(inventory))
    if missing:return None,missing
    prefix=list(dict.fromkeys(inventory.index(ch) for ch in word))
    deck=prefix+[label for label in range(P) if label not in prefix]
    assert sorted(deck)==list(range(P))
    return tuple(deck),[]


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


def packet(primary):
    folder=primary/SOURCE_BASE
    for name,expected in SOURCE_PINS.items():checked(folder/name,expected)
    source=load(folder/'COMPACT_PREFIXES.json');alphabets=load(folder/'ALPHABETS.json')
    assert source['schema']=='small_plaintext_cribs_grimm_supplement_v1'
    assert [item['id'] for item in alphabets['inventories']]==list(INVENTORIES)
    for item in alphabets['inventories']:
        chars=INVENTORIES[item['id']]
        assert item['characters']==chars and item['size']==len(chars)
        assert item['UTF8_sha256']==sha(chars.encode('utf8'))
        assert item['codepoints']==['U+%04X'%ord(ch) for ch in chars]
    hypotheses=source['hypotheses'];assert len(hypotheses)==312
    identifiers=set();pairs=set();eligibility=collections.Counter();counts=collections.Counter()
    word_rows=[]
    for inventory_id,inventory in INVENTORIES.items():
        for word in WORDS:
            base,missing=book(word,inventory)
            word_rows.append({'inventory':inventory_id,'word':word,'unsupported':missing,'base':base})
    for hypothesis in hypotheses:
        group,text=hypothesis['group'],hypothesis['text'];cap,members=GROUPS[group]
        assert hypothesis['id'] not in identifiers and (group,text) not in pairs
        identifiers.add(hypothesis['id']);pairs.add((group,text))
        assert hypothesis['members']==members and hypothesis['capacity']==cap and hypothesis['canonical_start']==1
        assert len(text)==hypothesis['length'] and 0<len(text)<=cap
        assert unicodedata.normalize('NFC',text)==text and unicodedata.normalize('NFC',text.upper())==text
        assert sha(text.encode('utf8'))==hypothesis['UTF8_sha256']
        assert hypothesis['shorter_than_group_capacity']==(len(text)<cap)
        expected_eligible=[]
        for inventory_id,inventory in INVENTORIES.items():
            missing=sorted(set(text)-set(inventory))
            assert hypothesis['unsupported_by_inventory'].get(inventory_id,[])==missing
            if not missing:expected_eligible.append(inventory_id);eligibility[inventory_id]+=1
        assert hypothesis['eligible_inventory_ids']==expected_eligible
        assert hypothesis['origins']
        for row in word_rows:
            counts['nominal_word_inventory_crib_pairs']+=1
            if row['unsupported']:counts['unsupported_word_pairs']+=1
            elif row['inventory'] not in expected_eligible:counts['unsupported_crib_pairs']+=1
            elif len(text)<2:counts['underidentified_short_pairs']+=1
            else:counts['eligible_complete_key_pairs']+=1
    assert eligibility=={'EN27':126,'FI30':215,'EN31':166,'FI34':272}
    assert counts=={'nominal_word_inventory_crib_pairs':9984,'unsupported_word_pairs':1248,
                    'unsupported_crib_pairs':3088,'eligible_complete_key_pairs':5648}
    return source,alphabets,dict(counts),word_rows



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
    source,alphabets,oldcounts,wordrows=packet(primary)
    catalog=clip_catalog(source);counts=dict(catalog['counts'])
    tally=collections.Counter()
    for w in wordrows:
        for h in catalog['hypotheses']:
            tally['nominal_word_inventory_body_crib_pairs']+=1
            if w['unsupported']:tally['unsupported_word_pairs']+=1
            elif w['inventory'] not in h['eligible_inventory_ids']:tally['unsupported_body_crib_pairs']+=1
            elif not h['text']:tally['underidentified_empty_pairs']+=1
            else:tally['eligible_complete_effective_key_pairs']+=1
    counts.update(tally)
    assert counts['retained_source_rows']==312 and counts['retained_origin_references']==760
    assert sum(tally[k] for k in ('unsupported_word_pairs','unsupported_body_crib_pairs',
        'underidentified_empty_pairs','eligible_complete_effective_key_pairs'))==tally['nominal_word_inventory_body_crib_pairs']
    return source,alphabets,catalog,counts,wordrows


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
    tests=[];fixtures=[]
    def passed(name,**numbers):tests.append({'name':name,'status':'PASS',**numbers})
    specs=(('EN27','LUMIKKI',12,'HELLO WORLD THIS IS THE EYE MESSAGE ','WELCOME TO THE MOUNTAIN WE CAN SEE YOU '),
      ('FI30','KOLMISILM\u00c4',82,'TERVE KULKIJA T\u00c4M\u00c4 ON SALAISUUS ','TERVETULOA VUORELLE SILM\u00c4 KATSOO SINUA '),
      ('EN31','SAMPO',0,'HELLO WORLD, THIS IS THE EYE.!','WELCOME TO THE MOUNTS, WE SEE YOU.!'),
      ('FI34','V\u00c4IN\u00c4M\u00d6INEN',77,'TERVEYS KULKIJA, SILM\u00c4 N\u00c4KEE SINUT.!','TERVETULOA VUORELLE, SALAISUUS ODOTTA A.!'))
    # The fourth source fixture is ordinary declared FI text, not a candidate source key.
    for ordinal,(aid,word,v,textA,textB) in enumerate(specs):
        rng=random.Random(202610131500+ordinal);inventory=INVENTORIES[aid];base,missing=book(word,inventory)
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
        fixtures.append({'seed':202610131500+ordinal,'inventory':aid,'word':word,'v':v,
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
    assert book('KOLMISILM\u00c4',INVENTORIES['EN27'])[0] is None
    assert book('KOLMISILM\u00c4',INVENTORIES['EN27'])[1]==['\u00c4']
    assert book('LUMIKKI',INVENTORIES['FI30'])[0][:5]==(11,20,12,8,10)
    try:book('VA\u0308INA\u0308MO\u0308INEN',INVENTORIES['FI30'])
    except AssertionError:pass
    else:raise AssertionError('decomposed unsupported keyword repaired')
    passed('exact_word_NFC_unsupported_intact_stable_index_book')
    source,alphabets,catalog,counts,wordrows=preparation_data(primary)
    assert counts['derived_body_hypotheses']==239 and counts['eligible_complete_effective_key_pairs']==5716
    passed('strict_original_packet_and_new_clip_counts',source_rows=312,derived_hypotheses=239,origin_references=760)
    truth=gzwrite(out/'generated/CONTROLS_TRUTH.json.gz',{'fixtures':fixtures,'known_not_blind':True})
    write(out/'CONTROLS.json',{'status':'PASS','created_UTC':utc(),'source':pin(Path(__file__)),
        'controls_passed':len(tests),'tests':tests,'fresh_complete_effective_key_fixtures':4,
        'fixture_seeds':[202610131500+i for i in range(4)],'truth_decoded':truth,
        'canonical_reads':0,'actual_runs':0,'rho_recovery_credit':0,'blind_fitted_recovery_gate_credit':0,
        'source_reuse':COPIED_SOURCE,'header_plaintext_credit':0,'header_key_evidence_credit':0})
    print(json.dumps({'mode':'controls','status':'PASS','checks':len(tests),'fresh_fixtures':4,'canonical_reads':0}))


def prepare(primary,out):
    assert not (out/'INPUTS.json').exists() and not (out/'ACTUAL_STARTED.json').exists()
    control=load(out/'CONTROLS.json');assert control['status']=='PASS' and control['fresh_complete_effective_key_fixtures']==4
    assert pin(Path(__file__))==control['source']
    source,alphabets,catalog,counts,wordrows=preparation_data(primary)
    catalog_path=out/'generated/BODY_CRIBS.json'
    if catalog_path.exists():assert catalog_path.read_bytes()==encoded(catalog),'packaging changed catalog bytes'
    else:write(catalog_path,catalog)
    held={relative:pin(primary/relative) for relative in AUTHORITY+tuple(SOURCE_BASE+'/'+name for name in SOURCE_PINS)}
    context={relative:(primary/relative).read_text(encoding='utf8') for relative in AUTHORITY+('notes/IDEAS.md',)}
    packet_decoded=gzwrite(out/'generated/PACKET_SNAPSHOT.json.gz',{'original':source,'alphabets':alphabets})
    context_decoded=gzwrite(out/'generated/CONTEXT_SNAPSHOT.json.gz',context)
    (out/'generated/SOURCE_SNAPSHOT.py').write_bytes(Path(__file__).read_bytes())
    write(out/'INPUTS.json',{'status':'READY_ZERO_CANONICAL_READS','created_UTC':utc(),'source':pin(Path(__file__)),
      'controls':pin(out/'CONTROLS.json'),'held':held,'body_catalog_pin':pin(out/'generated/BODY_CRIBS.json'),'source_counts':counts,
      'word_rows':wordrows,'packet_snapshot_decoded':packet_decoded,'context_snapshot_decoded':context_decoded,
      'canonical_expected_pin_not_read':{'path':'data/derived/messages.json','bytes':RAW_PIN[0],'sha256':RAW_PIN[1]},
      'canonical_reads':0,'actual_runs':0,'settings':ASSUMPTIONS,'source_reuse':COPIED_SOURCE,
      'IDEAS_progress_provenance':pin(primary/'notes/IDEAS.md'),'no_rho_sweep_or_recovery':True})
    reproduce(out);manifest(out,prepared=True)
    print(json.dumps({'mode':'prepare','status':'READY',**counts,'canonical_reads':0}))


def held_verify(primary,out):
    inputs=load(out/'INPUTS.json')
    assert pin(Path(__file__))==inputs['source']==pin(out/'generated/SOURCE_SNAPSHOT.py')
    assert pin(out/'CONTROLS.json')==inputs['controls'] and pin(out/'generated/BODY_CRIBS.json')==inputs['body_catalog_pin']
    assert inputs['settings']==ASSUMPTIONS
    for relative,expected in inputs['held'].items():assert pin(primary/relative)==expected,relative
    return inputs


def messages(primary):
    raw=(primary/'data/derived/messages.json').read_bytes();assert (len(raw),sha(raw))==RAW_PIN
    return frame(json.loads(raw.decode('utf8'),object_pairs_hook=no_duplicates)['messages'],LENGTHS)


def actual(primary,out,approved):
    assert approved and not (out/'ACTUAL_STARTED.json').exists() and not (out/'RESULT.json').exists()
    inputs=held_verify(primary,out);assert dt.datetime.now(dt.timezone.utc)<DEADLINE
    write(out/'ACTUAL_STARTED.json',{'UTC_start':utc(),'source':inputs['source'],'root_approved':True,'actual_run':1})
    start=time.monotonic();framed=messages(primary);catalog=load(out/'generated/BODY_CRIBS.json')
    counts=collections.Counter();statuscounts=collections.Counter();headers={};header_rows=[];keys=[];registry={}
    def cap():
        if time.monotonic()-start>=3600 or dt.datetime.now(dt.timezone.utc)>=DEADLINE:
            raise TimeoutError('UNKNOWN actual cap/deadline; no retry or complete exclusion')
    for wordrow in inputs['word_rows']:
        if wordrow['unsupported']:continue
        aid=wordrow['inventory'];word=wordrow['word'];base=tuple(wordrow['base']);states={}
        for name,values in framed.items():
            cap();got=bootstrap(base,values[:15]);assert got['complete']
            assert numeric_encrypt(got['cuts_rho0'],base,0)[0]==values[:15]
            states[name]=got['deck'];counts['opaque_header_replay_checks']+=1;counts['opaque_header_events']+=15
        headers[(aid,word)]=states
        header_rows.append({'inventory':aid,'word':word,'B':list(base),'body_states':states,
            'rho_recovered':False,'header_plaintext_credit':0,'header_key_evidence_credit':0})
    trials=JsonLines(out/'generated/TRIALS.jsonl.gz')
    for wordrow in inputs['word_rows']:
        aid=wordrow['inventory'];word=wordrow['word'];inventory=INVENTORIES[aid]
        for h in catalog['hypotheses']:
            cap();row={'inventory':aid,'word':word,'body_crib_id':h['id'],'group':h['group'],'crib_length':h['length']}
            counts['nominal_pairs']+=1
            if wordrow['unsupported']:
                row.update(status='UNSUPPORTED_WORD',characters=wordrow['unsupported']);counts['unsupported_word_pairs']+=1
            elif aid not in h['eligible_inventory_ids']:
                row.update(status='UNSUPPORTED_BODY_CRIB',characters=h['unsupported_by_inventory'].get(aid,[]));counts['unsupported_body_crib_pairs']+=1
            else:
                base=tuple(wordrow['base']);ranks=[inventory.index(ch) for ch in h['text']]
                states=headers[(aid,word)];representative=h['members'][0]
                v=body_derive(states[representative],framed[representative][15],ranks[0])
                zeroletter=(-v)%P;row.update(v=v,unused_zero_letter=inventory[zeroletter] if zeroletter<len(inventory) else None)
                failures=[];counts['eligible_complete_key_pairs']+=1
                counts['known_constraints_after_derivation']+=max(len(ranks)-1,0)
                for member in h['members']:
                    decoded=decode_body(framed[member][15:15+len(ranks)],inventory,v,states[member])
                    counts['shared_body_member_checks']+=1
                    if not decoded['complete'] or decoded['ranks']!=ranks:
                        first=next((i for i,(a,b) in enumerate(zip(decoded['ranks'],ranks)) if a!=b),None)
                        failures.append({'message':member,'first_mismatch_body_event':first,'halt':decoded['halt'],
                            'decoded_prefix':decoded['text'],'observed_prefix_length':len(decoded['ranks'])})
                if failures:
                    row.update(status='BODY_CRIB_CONTRADICTION',failures=failures);counts['contradicted_pairs']+=1
                else:
                    identity=(aid,base,v)
                    if identity not in registry:
                        kid='K%04d'%(len(keys)+1);registry[identity]=len(keys)
                        keys.append({'id':kid,'inventory':aid,'B':list(base),'v':v,'effective_key_complete':True,
                                     'rho_recovered':False,'words':[],'origins':[]})
                    key=keys[registry[identity]]
                    if word not in key['words']:key['words'].append(word)
                    key['origins'].append({'body_crib_id':h['id'],'group':h['group'],'word':word,
                        'source_rows':h['source_rows'],'crib_text':h['text'],'crib_length':h['length']})
                    row.update(status='COMPLETE_EFFECTIVE_CRIB_HIT',key_id=key['id']);counts['compatible_pairs']+=1
            statuscounts[row['status']]+=1;trials.put(row)
    decodedpins={'generated/TRIALS.jsonl.gz':trials.close()}
    assert counts['nominal_pairs']==inputs['source_counts']['nominal_word_inventory_body_crib_pairs']
    assert counts['eligible_complete_key_pairs']==inputs['source_counts']['eligible_complete_effective_key_pairs']
    outputs=[];readings={}
    for key in keys:
        cap();aid=key['inventory'];inventory=INVENTORIES[aid];base=tuple(key['B']);v=key['v'];word=key['words'][0]
        states=headers[(aid,word)];decoded={name:decode_body(values[15:],inventory,v,states[name]) for name,values in framed.items()}
        matches={group:[] for group in GROUPS}
        for h in catalog['hypotheses']:
            if aid not in h['eligible_inventory_ids']:continue
            if all(decoded[m]['text'].startswith(h['text']) and len(decoded[m]['ranks'])>=h['length'] for m in h['members']):
                matches[h['group']].append(h['id'])
        key['matching_groups']=matches;key['all_nine_complete_bodies']=all(d['complete'] for d in decoded.values())
        counts['joint_source_pair_matches']+=len(matches['G24'])*len(matches['G20'])
        counts['all_nine_complete_body_keys']+=int(key['all_nine_complete_bodies'])
        for name,d in decoded.items():
            observed=framed[name][15:];prefix=len(d['ranks'])
            assert encrypt_body(d['ranks'],v,states[name])[0]==observed[:prefix]
            counts['identified_body_prefix_reencrypt_checks']+=1
            counts['ordinary_full_body_checks']+=int(d['complete'])
            counts['identified_body_characters']+=prefix;counts['invalid_body_halts']+=int(d['halt'] is not None)
            text=d['text'];refs=[]
            for origin in key['origins']:
                known=origin['crib_length'] if name in GROUPS[origin['group']][1] else 0
                uncribbed=text[known:]
                if uncribbed:
                    readings.setdefault(uncribbed,[]).append({'key':key['id'],'message':name,'known_body_events':known,
                        'word':origin['word'],'body_crib_id':origin['body_crib_id'],'group':origin['group'],
                        'source_ids':[r['source_id'] for r in origin['source_rows']],
                        'body_complete':d['complete'],'halt':d['halt']})
                refs.append({'body_crib_id':origin['body_crib_id'],'known_body_events':known})
            outputs.append({'id':key['id']+'/'+name,'key':key['id'],'message':name,'body_prefix_text':text,
                'body_prefix_UTF8_sha256':sha(text.encode('utf8')),'ranks':d['ranks'],'body_complete':d['complete'],
                'halt':d['halt'],'body_start_deck':states[name],'state_after_prefix':d['state_after_prefix'],
                'prefix_reencrypted':True,'origin_refs':refs,'header_plaintext_credit':0,'header_key_evidence_credit':0,
                'c0_plaintext_credit':0,'first_body_canonical_index':16})
    readingrows=[{'id':'R%04d'%(i+1),'text':text,'length':len(text),'UTF8_sha256':sha(text.encode('utf8')),'origins':origins}
                 for i,(text,origins) in enumerate(sorted(readings.items()))]
    for filename,obj in (('KEYS.json.gz',keys),('OUTPUTS.json.gz',outputs),('READINGS.json.gz',{'readings':readingrows}),
                         ('HEADER_STATES.json.gz',header_rows)):
        decodedpins['generated/'+filename]=gzwrite(out/'generated'/filename,obj)
    counts.update(unique_complete_effective_keys=len(keys),output_bodies=len(outputs),reading_items=len(readingrows),
        distinct_reading_characters=sum(len(r['text']) for r in readingrows),canonical_physical_reads=1,
        rho_recovered=0,rho_alias_trials=0,ordinary_header_plaintext_checks=0,ordinary_full_message_plaintext_checks=0)
    held_verify(primary,out)
    result={'schema':'header_bootstrap_deck_result_v1','status':'COMPLETED','UTC_finished':utc(),
        'elapsed_seconds':round(time.monotonic()-start,3),'counts':dict(counts),'statuses':dict(statuscounts),
        'source':inputs['source'],'source_unchanged':True,'source_counts':inputs['source_counts'],'decoded_pins':decodedpins,
        'actual_runs':1,'controls_passed_before_actual':load(out/'CONTROLS.json')['controls_passed'],
        'fresh_complete_effective_key_fixtures':4,'producer_displayed_readings':0,'producer_genuinely_read_readings':0,
        'blind_fitted_recovery_gate_credit':0,'is_SIGNAL':False,'settings':ASSUMPTIONS,
        'limits':['Header replay fits by construction; zero plaintext/key evidence.',
          'Effective key(B,v) is complete; rho is erased and unrecovered.',
          'Crib compatibility and reused shared starts are not independent plaintext confirmation.',
          'Negatives cover only the declared literal-books/clipped-body-crib/inverse-action/header bootstrap tuple.']}
    write(out/'RESULT.json',result)
    write(out/'READING_HANDOFF.json',{'status':'PENDING_ROOT_READING' if readingrows else 'NO_NONEMPTY_UNCRIBBED_BODY_TEXT',
        'file':'generated/READINGS.json.gz','output_file':'generated/OUTPUTS.json.gz',
        'rows':len(readingrows),'characters':counts['distinct_reading_characters'],'displayed':0,'read':0,
        'automatic_language_claim':False,'header_plaintext_credit':0})
    manifest(out)
    print(json.dumps({'mode':'actual','status':'COMPLETED','elapsed_seconds':result['elapsed_seconds'],
        'counts':dict(counts),'statuses':dict(statuscounts)}))


def reproduce(out):
    text=('Status: Tier1 complete effective body-key screen; no verified plaintext claim.\n\n'
      'Python3.9+ standard library. Fresh known fixture seeds202610131500..503.\n'
      'The original five grimm_small_cribs source files remain immutable; generated/BODY_CRIBS is a new derived catalog.\n'
      'Use a NEW output folder. No historical ignored epoch/audit inputs are required.\n\n'
      'python scripts/tier1_header_bootstrap_deck.py --primary PRIMARY --out results/FRESH --mode controls\n'
      'python scripts/tier1_header_bootstrap_deck.py --primary PRIMARY --out results/FRESH --mode prepare\n'
      'python scripts/tier1_header_bootstrap_deck.py --primary PRIMARY --out results/FRESH --mode actual --root-approved\n'
      'python scripts/tier1_header_bootstrap_deck.py --primary PRIMARY --out results/FRESH --mode verify\n\n'
      'Actual needs separate launch approval, is never retried, and respects the October14 deadline.\n'
      'Header replay is by construction and has zero plaintext/key evidence credit.\n'
      'Header firstcut0 is allowed; a body-first cut0 repeats c15 and is rejected.\n'
      'Effective keys are(B,v); rho is erased, not recovered or counted as83aliases.\n'
      'TRIALS is gzipped JSONL; other bulk/snapshot files are gzipped JSON.\n'
      'Controls are known complete effective-key fixtures, not blind fitted-key recovery.\n')
    (out/'REPRODUCE.md').write_bytes(text.encode('ascii'))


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
    result={'schema':'header_bootstrap_raw_manifest_v1','UTC_created':utc(),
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
                raw=gzip.decompress((out/row['path']).read_bytes())
                assert len(raw)==row['uncompressed_bytes'] and sha(raw)==row['uncompressed_sha256']
        print(json.dumps({'mode':'verify','status':'PASS','scientific_reruns':0}))


if __name__=='__main__':main()
