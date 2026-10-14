"""Tier1 screen16: codepoint-residue actions and complete keyword inverse deck."""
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
AUTHORITY=('AGENTS.md','notes/SOLVE_GOAL.md','notes/CODEPOINT_INVERSE_DECK_PLAN_20261013.md')
ARTIFACTS=('CONTROLS.json','INPUTS.json','ACTUAL_STARTED.json','RESULT.json','READING_HANDOFF.json','REPRODUCE.md',
 'generated/SOURCE_SNAPSHOT.py','generated/CONTROLS_TRUTH.json.gz',
 'generated/PACKET_SNAPSHOT.json.gz','generated/CONTEXT_SNAPSHOT.json.gz',
 'generated/TRIALS.jsonl.gz','generated/KEYS.json.gz','generated/OUTPUTS.json.gz','generated/READINGS.json.gz')
ASSUMPTIONS={'deck':'D0(i)=B[(i+rho)mod83]; B=stableunique ord(keywordcharacter)%83 then unused labels0..82; key membership independent of plaintext',
 'action':'j=g(character)+v; emit D[j]; rotateleft j; pullJ; newD[i]=D[j+J(i)]',
 'J':'J0=0; nonzero inverse in F83; all positions/cards ordinary',
 'slope':'fixed1, no scale gauge or multiplier menu',
 'key_derivation':'b1=B^-1(c1),b2=B^-1(c2);v=J(b2-b1)-g(crib1);rho=b1-g(crib0)-v',
 'zero':'firstcut0 allowed; unused zero-cut letter allowed; later use0 repeats previous card',
 'frame':'c0 metadata; commonreset beforec1/event0; header15 carries into body',
 'invalid':'missing exact residue->character dictionary entry or later zero-cut repeat stops BEFORE update; no chr/modN repair',
 'overlap':'historical inverse mechanism, codepoint mapping differs dense14; old14 read as TEXT only, no execution/import',
 'encoding':'g(ch)=ord(ch)%83; exact EN27/FI30/EN31/FI34 dictionaries; Latin1 values, not UTF8 bytes',
 'TEXT_reuse_source14':{'path':'scripts/tier1_keyword_inverse_deck.py','bytes':35360,'sha256':'7ab60fe52afdeb423e64e981b1b17b8593c75cb697b15f514aaf23e3efeddba5'},
 'budget_seconds':3600,'deadline_UTC':DEADLINE.isoformat()}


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


def code(character):
    assert len(character)==1
    return ord(character)%P


def alphabet_maps(inventory):
    forward={character:code(character) for character in inventory}
    assert all(ord(character)<=255 for character in inventory)
    assert len(set(forward.values()))==len(inventory)
    inverse={residue:character for character,residue in forward.items()}
    return forward,inverse


def book(word,inventory):
    assert unicodedata.normalize('NFC',word)==word and word.upper()==word
    missing=sorted({character for character in word if ord(character)>255})
    if missing:return None,missing
    prefix=list(dict.fromkeys(code(character) for character in word))
    deck=prefix+[label for label in range(P) if label not in prefix]
    assert sorted(deck)==list(range(P))
    return tuple(deck),[]


def initial(base,rho):return [base[(i+rho)%P] for i in range(P)]
def update(deck,j):return [deck[(j+J[i])%P] for i in range(P)]
def derive(base,cipher,ranks):
    if len(cipher)<2 or len(ranks)<2:return None
    inverse={label:i for i,label in enumerate(base)}
    b1,b2=inverse[cipher[0]],inverse[cipher[1]]
    v=(J[(b2-b1)%P]-ranks[1])%P
    rho=(b1-ranks[0]-v)%P
    return v,rho


def encrypt(ranks,base,v,rho,start_deck=None):
    deck=initial(base,rho) if start_deck is None else list(start_deck)
    output=[];states=[]
    for rank in ranks:
        assert type(rank) is int and 0<=rank<P
        states.append(list(deck));j=(rank+v)%P
        output.append(deck[j]);deck=update(deck,j)
    states.append(list(deck))
    return output,states


def decode(cipher,inventory,base,v,rho):
    forward,inverse=alphabet_maps(inventory)
    deck=initial(base,rho);ranks=[];letters=[];events=[];states=[];halt=None
    for index,card in enumerate(cipher):
        states.append(list(deck));j=deck.index(card);rank=(j-v)%P
        event={'event':index,'canonical_index':index+1,'cut':j,'rank':rank,'card':card}
        if index>0 and j==0:
            assert card==cipher[index-1]
            event['status']='LATER_ZERO_CUT_REPEAT'
        elif rank not in inverse:event['status']='INVALID_CHARACTER_RESIDUE'
        else:event['status']='VALID';event['letter']=inverse[rank]
        events.append(event)
        if event['status']!='VALID':
            halt=event;break
        ranks.append(rank);letters.append(inverse[rank]);deck=update(deck,j)
    return {'text':''.join(letters),'ranks':ranks,'events':events,'halt':halt,
            'complete':halt is None and len(ranks)==len(cipher),'state_after_prefix':deck,'states_before_events':states}


def literal_oracle(ranks,base,v,rho):
    deck=list(base[rho:]+base[:rho]);output=[];states=[]
    for p in ranks:
        states.append(list(deck));j=(p+v)%P;output.append(deck[j])
        rotated=deck[j:]+deck[:j]
        deck=[rotated[0 if i==0 else pow(i,-1,P)] for i in range(P)]
    states.append(list(deck));return output,states


def conjugate_oracle(ranks,base,v,rho):
    f=[base[(J[i]+rho)%P] for i in range(P)]
    states=[];output=[]
    for p in ranks:
        states.append([f[J[i]] for i in range(P)])
        j=(p+v)%P
        f=[f[J[(i+j)%P]] for i in range(P)]
        output.append(f[0])
    states.append([f[J[i]] for i in range(P)])
    return output,states


def recover_words(cipher,ranks,inventory):
    fits=[]
    for word in WORDS:
        base,missing=book(word,inventory)
        if missing:continue
        key=derive(base,cipher,ranks)
        if key is None:continue
        v,rho=key
        decoded=decode(cipher[:len(ranks)],inventory,base,v,rho)
        if decoded['complete'] and decoded['ranks']==list(ranks):
            fits.append({'word':word,'v':v,'rho':rho})
    return fits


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
    counts['unsupported_word_pairs']=counts.get('unsupported_word_pairs',0)
    assert counts=={'nominal_word_inventory_crib_pairs':9984,'unsupported_word_pairs':0,
                    'unsupported_crib_pairs':3752,'eligible_complete_key_pairs':6232}
    return source,alphabets,dict(counts),word_rows


def controls(primary,out):
    assert not (out/'CONTROLS.json').exists() and not (out/'ACTUAL_STARTED.json').exists()
    tests=[];fixtures=[]
    def passed(name,**values):tests.append({'name':name,'status':'PASS',**values})
    base_letters=set(range(65,83))|set(range(8))
    for inventory_id,inventory in INVENTORIES.items():
        forward,inverse=alphabet_maps(inventory)
        expected=base_letters|{32}
        if inventory_id.startswith('FI'):expected|={31,30,48}
        if inventory_id.endswith(('31','34')):expected|={46,44,33,63}
        assert set(inverse)==expected and len(inverse)==len(inventory)
        assert all(character.encode('latin1')[0]==ord(character) for character in inventory)
        assert all(inverse[forward[character]]==character for character in inventory)
        passed('exact_small_inventory_codepoint_injection_'+inventory_id,characters=len(inventory),residues=sorted(inverse))
    for character in '\u00c5\u00c4\u00d6':
        assert character.encode('utf8')!=character.encode('latin1') and len(character.encode('utf8'))==2
        assert code(character)!=character.encode('utf8')[0]%P
    passed('Latin1_equals_Unicode_UTF8_bytes_are_distinct',accented_characters=3)
    for index,(inventory_id,inventory) in enumerate(INVENTORIES.items()):
        rng=random.Random(202610131600+index)
        word=WORDS[(1,0,5,3)[index]];base,missing=book(word,inventory);assert not missing
        forward,inverse=alphabet_maps(inventory)
        v=(0,52,50,13)[index];rho=rng.randrange(P)
        zero=(-v)%P
        allowed=[residue for residue in forward.values() if residue!=zero]
        length=24 if index%2==0 else 20
        first=0 if index==0 else rng.choice(allowed)
        ranks=[first]+[rng.choice(allowed) for _ in range(length-1)]+allowed+[rng.choice(allowed) for _ in range(65)]
        cipher,states=encrypt(ranks,base,v,rho)
        independent,independent_states=literal_oracle(ranks,base,v,rho)
        conjugate,conjugate_states=conjugate_oracle(ranks,base,v,rho)
        assert cipher==independent==conjugate and states==independent_states==conjugate_states
        assert all(left!=right for left,right in zip(cipher,cipher[1:]))
        passed('NEW_complete_codepoint_literal_conjugate_fixture_%d'%index,events=len(ranks),state_cells=len(states)*P)
        assert derive(base,cipher[:2],ranks[:2])==(v,rho)
        recovered=recover_words(cipher[:length],ranks[:length],inventory)
        planted={'word':word,'v':v,'rho':rho};assert planted in recovered
        fullfits=[]
        for candidate in recovered:
            cb,_=book(candidate['word'],inventory)
            result=decode(cipher,inventory,cb,candidate['v'],candidate['rho'])
            if result['complete'] and result['ranks']==ranks:fullfits.append(candidate)
        assert planted in fullfits
        decoded=decode(cipher,inventory,base,v,rho)
        expected_text=''.join(inverse[residue] for residue in ranks)
        assert decoded['complete'] and decoded['ranks']==ranks and decoded['text']==expected_text
        assert encrypt([code(character) for character in decoded['text']],base,v,rho)[0]==cipher
        assert encrypt(decoded['ranks'][15:],base,v,rho,start_deck=decoded['states_before_events'][15])[0]==cipher[15:]
        passed('finite_dictionary_complete_codepoint_key_and_plaintext_%d'%index,
               planted=planted,prefix_fits=recovered,full_knowntext_fits=fullfits,
               complete_plaintext_chars=len(ranks),no_blind_recovery_gate_credit=True)
        inverse_checks=0
        for j in range(P):
            before=initial(base,rho);after=update(before,j)
            assert sorted(after)==list(range(P)) and after[0]==before[j]
            for old_position in range(P):
                new_position=J[(old_position-j)%P]
                assert after[new_position]==before[old_position]
                inverse_checks+=1
        passed('all_physical_actions_inverse_positions_%d'%index,actions=P,position_checks=inverse_checks)
        formula_checks=0
        for p0 in forward.values():
            for p1 in allowed:
                pair=encrypt([p0,p1],base,v,rho)[0]
                assert derive(base,pair,[p0,p1])==(v,rho)
                formula_checks+=1
        passed('two_symbol_exact_codepoint_derivation_%d'%index,pairs=formula_checks)
        corrupt=list(cipher[:length]);corrupt[5]=(corrupt[5]+1)%P
        changed=decode(corrupt,inventory,base,v,rho)
        assert not changed['complete'] or changed['ranks']!=ranks[:length]
        passed('nonbasis_corruption_rejects_true_plaintext_%d'%index)
        fixtures.append({'seed':202610131600+index,'inventory':inventory_id,'word':word,
                         'v':v,'rho':rho,'B':base,'residues':ranks,'text':expected_text,
                         'cipher':cipher,'crib_length':length,'prefix_fits':recovered,'full_knowntext_fits':fullfits})
    fixture=fixtures[0];base=tuple(fixture['B']);inventory=INVENTORIES[fixture['inventory']]
    forward,inverse=alphabet_maps(inventory)
    assert fixture['text'][0]=='S' and fixture['residues'][0]==0 and fixture['v']==0
    assert decode(fixture['cipher'],inventory,base,0,fixture['rho'])['complete']
    passed('first_cut0_positive_codepoint_S_not_dense_A',zero_letter='S')
    fixture2=fixtures[1]
    assert (-fixture2['v'])%P==31 and 31 not in fixture2['residues']
    assert decode(fixture2['cipher'],INVENTORIES[fixture2['inventory']],tuple(fixture2['B']),fixture2['v'],fixture2['rho'])['complete']
    passed('unused_zero_cut_letter_positive_no_global_rejection',zero_letter='\u00c5')
    repeated=encrypt([code('A'),code('S')],base,0,fixture['rho'])[0]
    assert repeated[0]==repeated[1]
    repeat_decode=decode(repeated,inventory,base,0,fixture['rho'])
    assert repeat_decode['halt']['status']=='LATER_ZERO_CUT_REPEAT' and repeat_decode['halt']['event']==1
    assert repeat_decode['state_after_prefix']==encrypt([code('A')],base,0,fixture['rho'])[1][-1]
    passed('later_zero_repeat_negative_stop_before_update',halt_event=1)
    ordinary_zero_rho=(base.index(0)-code('A'))%P
    ordinary_zero=encrypt([code('A')],base,0,ordinary_zero_rho)[0]
    assert ordinary_zero==[0] and decode(ordinary_zero,inventory,base,0,ordinary_zero_rho)['text']=='A'
    assert derive(base,ordinary_zero,[code('A')]) is None
    passed('cardlabel0_ordinary_nonzero_codepoint_cut_shortcrib_unknown')
    invalid_residue=next(residue for residue in range(P) if residue not in inverse)
    invalid=encrypt([invalid_residue],base,0,fixture['rho'])[0]
    invalid_decode=decode(invalid,inventory,base,0,fixture['rho'])
    assert invalid_decode['halt']['status']=='INVALID_CHARACTER_RESIDUE'
    assert invalid_decode['ranks']==[] and invalid_decode['state_after_prefix']==initial(base,fixture['rho'])
    passed('invalid_residue_stop_no_chr_or_modN_repair',invalid_residue=invalid_residue)
    # Residue0 means S and residue65 means A, not control0 or dense index13.
    literal_two=encrypt([code('S'),code('A')],base,1,fixture['rho'])[0]
    assert decode(literal_two,inventory,base,1,fixture['rho'])['text']=='SA'
    passed('exact_character_dictionary_not_chr_or_dense_modulo')
    markers=(0,1,2,3,4,5,6,7,82)
    synthetic={name:{'values':[marker]+fixture['cipher']} for name,marker in zip(NAMES,markers)}
    framed=frame(synthetic,{name:len(fixture['cipher'])+1 for name in NAMES})
    assert all(values==fixture['cipher'] for values in framed.values())
    assert decode(fixture['cipher'][15:],inventory,base,0,fixture['rho'])['ranks']!=fixture['residues'][15:]
    passed('metadata_c0_commonreset_header15carry',markers=9)
    assert book('KOLMISILM\u00c4',INVENTORIES['EN27'])[0]==book('KOLMISILM\u00c4',INVENTORIES['FI30'])[0]
    assert book('V\u00c4IN\u00c4M\u00d6INEN',INVENTORIES['EN31'])[0] is not None
    assert book('LUMIKKI',inventory)[0][:5]==(76,2,77,73,75)
    bad='LUMIKKI\u0100';bad_book,missing=book(bad,inventory)
    assert bad_book is None and missing==['\u0100']
    try:book('Va\u0308ina\u0308mo\u0308inen',INVENTORIES['EN27'])
    except AssertionError:pass
    else:raise AssertionError('non-NFC/lowercase keyword repaired')
    passed('accented_EN_keywords_intact_stableunique_no_drops')
    source,alphabets,source_counts,word_rows=packet(primary)
    assert all(not row['unsupported'] for row in word_rows)
    passed('strict_source_9984_pairs_zero_unsupported_words',**source_counts)
    truth_decoded=gzwrite(out/'generated/CONTROLS_TRUTH.json.gz',{'fixtures':fixtures,'not_blind':True})
    write(out/'CONTROLS.json',{'status':'PASS','created_UTC':utc(),'source':pin(Path(__file__)),
          'tests':tests,'controls_passed':len(tests),'fresh_complete_key_fixtures':4,
          'truth_decoded':truth_decoded,'canonical_reads':0,'actual_runs':0,
          'blind_fitted_recovery_gate_credit':0,
          'implementation':'explicit TEXT adaptation of pinned screen14 source; new codepoint dictionaries/books, fresh16 controls; no14 import/execution',
          'TEXT_reuse_source14':ASSUMPTIONS['TEXT_reuse_source14']})
    print(json.dumps({'mode':'controls','status':'PASS','tests':len(tests),'fresh_fixtures':4,'canonical_reads':0}))


def prepare(primary,out):
    assert not (out/'INPUTS.json').exists() and not (out/'ACTUAL_STARTED.json').exists()
    control=load(out/'CONTROLS.json');assert control['status']=='PASS'
    assert pin(Path(__file__))==control['source']
    source,alphabets,counts,word_rows=packet(primary)
    held={relative:pin(primary/relative) for relative in AUTHORITY+tuple(SOURCE_BASE+'/'+name for name in SOURCE_PINS)}
    context={relative:(primary/relative).read_text(encoding='utf8') for relative in AUTHORITY+('notes/IDEAS.md',)}
    packet_decoded=gzwrite(out/'generated/PACKET_SNAPSHOT.json.gz',{'packet':source,'alphabets':alphabets})
    context_decoded=gzwrite(out/'generated/CONTEXT_SNAPSHOT.json.gz',context)
    (out/'generated/SOURCE_SNAPSHOT.py').write_bytes(Path(__file__).read_bytes())
    write(out/'INPUTS.json',{'status':'READY_ZERO_CANONICAL_READS','created_UTC':utc(),'source':pin(Path(__file__)),
       'controls':pin(out/'CONTROLS.json'),'held':held,'source_counts':counts,'word_rows':word_rows,
       'packet_snapshot_decoded':packet_decoded,'context_snapshot_decoded':context_decoded,
       'canonical_expected_pin_not_read':{'path':'data/derived/messages.json','bytes':RAW_PIN[0],'sha256':RAW_PIN[1]},
       'canonical_reads':0,'actual_runs':0,'settings':ASSUMPTIONS,
       'keywords_and_inventories_literal':True,'v_sweep_executions':0,'scale_gauge_claim':False,
       'source_reuse':ASSUMPTIONS['TEXT_reuse_source14'],
       'IDEAS_progress_provenance':pin(primary/'notes/IDEAS.md')})
    print(json.dumps({'mode':'prepare','status':'READY',**counts,'canonical_reads':0}))


def held_verify(primary,out):
    inputs=load(out/'INPUTS.json')
    assert pin(Path(__file__))==inputs['source'] and pin(out/'generated/SOURCE_SNAPSHOT.py')==inputs['source']
    assert pin(out/'CONTROLS.json')==inputs['controls']
    for relative,expected in inputs['held'].items():assert pin(primary/relative)==expected,relative
    return inputs


def messages(primary):
    raw=(primary/'data/derived/messages.json').read_bytes()
    assert (len(raw),sha(raw))==RAW_PIN
    stored=json.loads(raw.decode('utf8'),object_pairs_hook=no_duplicates)['messages']
    return frame(stored,LENGTHS)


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


def actual(primary,out,approved):
    assert approved,'root launch approval required'
    assert not (out/'ACTUAL_STARTED.json').exists() and not (out/'RESULT.json').exists()
    inputs=held_verify(primary,out);assert dt.datetime.now(dt.timezone.utc)<DEADLINE
    write(out/'ACTUAL_STARTED.json',{'started_UTC':utc(),'source':pin(Path(__file__)),
          'prepared_inputs':pin(out/'INPUTS.json'),'root_approved':True,'actual_run':1})
    started=time.monotonic();ciphertexts=messages(primary)
    source,alphabets,source_counts,word_rows=packet(primary)
    hypotheses=source['hypotheses'];byid={hyp['id']:hyp for hyp in hypotheses}
    trials=JsonLines(out/'generated/TRIALS.jsonl.gz');counts=collections.Counter();statuses=collections.Counter()
    keys=[];key_lookup={};capped=False
    for word_row in word_rows:
        inventory_id=word_row['inventory'];inventory=INVENTORIES[inventory_id]
        for hypothesis in hypotheses:
            if time.monotonic()-started>=3600 or dt.datetime.now(dt.timezone.utc)>=DEADLINE:
                capped=True;break
            row={'inventory':inventory_id,'word':word_row['word'],'crib':hypothesis['id'],'group':hypothesis['group']}
            if word_row['unsupported']:
                row['status']='UNSUPPORTED_WORD';row['unsupported']=word_row['unsupported']
            elif inventory_id not in hypothesis['eligible_inventory_ids']:
                row['status']='UNSUPPORTED_CRIB';row['unsupported']=hypothesis['unsupported_by_inventory'][inventory_id]
            elif len(hypothesis['text'])<2:
                row['status']='UNDERIDENTIFIED_SHORT_CRIB'
            else:
                base=tuple(word_row['base']);ranks=[code(ch) for ch in hypothesis['text']]
                representative=hypothesis['members'][0];v,rho=derive(base,ciphertexts[representative],ranks)
                row.update(v=v,rho=rho,first_cut=(ranks[0]+v)%P,
                           zero_cut_rank=(-v)%P,zero_cut_letter=alphabet_maps(inventory)[1].get((-v)%P))
                counts['eligible_pairs_executed']+=1;counts['complete_candidate_key_derivations']+=1
                failures=[]
                for member in hypothesis['members']:
                    decoded=decode(ciphertexts[member][:len(ranks)],inventory,base,v,rho)
                    counts['shared_member_crib_decodes']+=1
                    mismatch=next((index for index,(got,wanted) in enumerate(zip(decoded['ranks'],ranks)) if got!=wanted),None)
                    if mismatch is not None:
                        failures.append({'message':member,'event':mismatch,'canonical_index':mismatch+1,
                                         'status':'KNOWN_PLAINTEXT_MISMATCH','expected_rank':ranks[mismatch],
                                         'decoded_rank':decoded['ranks'][mismatch]})
                    elif decoded['halt'] is not None:
                        failures.append({'message':member,'event':decoded['halt']['event'],
                                         'canonical_index':decoded['halt']['canonical_index'],
                                         'status':decoded['halt']['status'],'expected_rank':ranks[decoded['halt']['event']],
                                         'decoded_rank':decoded['halt']['rank']})
                    else:assert decoded['complete'] and decoded['ranks']==ranks
                if failures:
                    row['status']='CRIB_CONTRADICTION';row['first_failures_by_member']=failures
                else:
                    row['status']='CRIB_FIT_COMPLETE_KEY'
                    signature=(inventory_id,base,v,rho)
                    if signature not in key_lookup:
                        identifier='K%05d'%(len(keys)+1);key_lookup[signature]=identifier
                        keys.append({'id':identifier,'inventory':inventory_id,'B':base,'v':v,'rho':rho,
                                     'origins':[],'zero_cut_rank':(-v)%P,
                                     'zero_cut_letter':alphabet_maps(inventory)[1].get((-v)%P)})
                    identifier=key_lookup[signature]
                    keys[int(identifier[1:])-1]['origins'].append({'word':word_row['word'],'crib':hypothesis['id'],
                                         'group':hypothesis['group'],'origin_ids':[entry['id'] for entry in hypothesis['origins']]})
                    row['key']=identifier
            counts['nominal_pairs_recorded']+=1;statuses[row['status']]+=1;trials.put(row)
        if capped:break
    decodedpins={'generated/TRIALS.jsonl.gz':trials.close()};outputs=[];readings={}
    for key in keys:
        if time.monotonic()-started>=3600 or dt.datetime.now(dt.timezone.utc)>=DEADLINE:
            capped=True;break
        inventory=INVENTORIES[key['inventory']];base=tuple(key['B']);v,rho=key['v'],key['rho']
        key['catalog_matches_by_group']={group:[] for group in GROUPS}
        # Both opening groups checked under this same complete key, without tuning it.
        for hypothesis in hypotheses:
            if key['inventory'] not in hypothesis['eligible_inventory_ids']:continue
            expected=[code(ch) for ch in hypothesis['text']]
            observed=ciphertexts[hypothesis['members'][0]][:len(expected)]
            got=decode(observed,inventory,base,v,rho)
            counts['second_group_catalog_checks']+=1
            if got['complete'] and got['ranks']==expected:
                for member in hypothesis['members']:
                    checked_member=decode(ciphertexts[member][:len(expected)],inventory,base,v,rho)
                    assert checked_member['complete'] and checked_member['ranks']==expected
                    counts['catalog_match_shared_member_checks']+=1
                key['catalog_matches_by_group'][hypothesis['group']].append(hypothesis['id'])
        full_valid=0
        for name,cipher in ciphertexts.items():
            decoded=decode(cipher,inventory,base,v,rho);text=decoded['text'];prefix=len(decoded['ranks'])
            prefix_replay=encrypt(decoded['ranks'],base,v,rho)[0]
            assert prefix_replay==cipher[:prefix]
            counts['ordinary_valid_prefix_reencrypt_checks']+=1
            header_check=False;body_check=False
            if prefix>=15:
                assert encrypt(decoded['ranks'][:15],base,v,rho)[0]==cipher[:15]
                counts['ordinary_header15_checks']+=1;header_check=True
            if decoded['complete']:
                assert prefix_replay==cipher
                counts['ordinary_full_message_checks']+=1;full_valid+=1
                if len(cipher)>=15:
                    assert encrypt(decoded['ranks'][15:],base,v,rho,
                                   start_deck=decoded['states_before_events'][15])[0]==cipher[15:]
                    counts['ordinary_carried_body_checks']+=1;body_check=True
            else:counts['halted_message_outputs']+=1
            counts['message_outputs']+=1;counts['valid_plaintext_characters']+=prefix
            known_prefix=max([byid[origin['crib']]['length'] for origin in key['origins']
                              if name in byid[origin['crib']]['members']]+[0])
            uncribbed=text[known_prefix:]
            output={'key':key['id'],'message':name,'text':text,'valid_prefix_length':prefix,
                    'source_imposed_prefix_length':known_prefix,'uncribbed_text':uncribbed,
                    'complete':decoded['complete'],'halt':decoded['halt'],
                    'unprocessed_events':len(cipher)-len(decoded['events']),
                    'zero_cut_rank':key['zero_cut_rank'],'zero_cut_letter':key['zero_cut_letter'],
                    'zero_cut_use_events':[event['event'] for event in decoded['events'] if event['cut']==0],
                    'event_trace':decoded['events'],'ordinary_prefix_replay':True,
                    'ordinary_full_replay':decoded['complete'],'ordinary_header_check':header_check,
                    'ordinary_carried_body_check':body_check,'metadata_c0_not_plaintext':True}
            outputs.append(output)
            if uncribbed:
                readings.setdefault(uncribbed,[]).append({'key':key['id'],'message':name,
                    'start_event':known_prefix,'end_event_exclusive':prefix,'complete_message':decoded['complete'],
                    'halt':decoded['halt'],'origins':key['origins']})
        key['all_nine_valid_plaintext']=full_valid==9
        counts['complete_keys_fully_read_out']+=1
        if full_valid==9:counts['all_nine_valid_plaintext_keys']+=1
    reading_rows=[{'id':'R%05d'%(index+1),'text':text,'length':len(text),'origins':origins}
                  for index,(text,origins) in enumerate(sorted(readings.items()))]
    decodedpins['generated/KEYS.json.gz']=gzwrite(out/'generated/KEYS.json.gz',{'keys':keys})
    decodedpins['generated/OUTPUTS.json.gz']=gzwrite(out/'generated/OUTPUTS.json.gz',{'outputs':outputs})
    decodedpins['generated/READINGS.json.gz']=gzwrite(out/'generated/READINGS.json.gz',{'readings':reading_rows})
    counts['unique_complete_crib_keys']=len(keys)
    counts['complete_key_alias_rows']=statuses['CRIB_FIT_COMPLETE_KEY']-len(keys)
    counts['pairs_not_examined']=source_counts['nominal_word_inventory_crib_pairs']-counts['nominal_pairs_recorded']
    counts['complete_keys_not_read_out']=len(keys)-counts['complete_keys_fully_read_out']
    counts['unique_nonempty_reading_items']=len(reading_rows)
    counts['distinct_reading_characters']=sum(row['length'] for row in reading_rows)
    counts['canonical_physical_reads']=1;counts['v_sweep_executions']=0
    result={'schema':'codepoint_inverse_deck_result_v1','status':'CAPPED_UNKNOWN' if capped else 'COMPLETED',
      'created_UTC':utc(),'elapsed_seconds':round(time.monotonic()-started,3),'actual_runs':1,
      'source':pin(Path(__file__)),'source_unchanged_after_controls':pin(Path(__file__))==inputs['source'],
      'counts':dict(counts),'statuses':dict(statuses),'source_counts':source_counts,'assumptions':ASSUMPTIONS,
      'decoded_pins':decodedpins,'controls_passed_before_actual':load(out/'CONTROLS.json')['controls_passed'],
      'fresh_complete_key_fixtures':4,'blind_fitted_recovery_gate_credit':0,
      'producer_displayed_readings':0,'producer_genuinely_read_readings':0,'is_SIGNAL':False,
      'limits':['fixed eight literal initial books and fixed slope1 only; no all-GAK exclusion',
                'no universal no-repeat assertion when zero-cut letter exists',
                'imposed/shared opening compatibility is not verified plaintext',
                'all nine messages public/exposed, no fresh holdout or blind claim'],
      'regeneration':'See REPRODUCE.md: three exact fresh-directory controls/prepare/actual commands; no historical artifact dependency.'}
    write(out/'RESULT.json',result)
    write(out/'READING_HANDOFF.json',{'status':'PENDING_ROOT_GENUINE_READING','path':'generated/READINGS.json.gz',
          'rows':len(reading_rows),'characters':counts['distinct_reading_characters'],'displayed':0,'read':0,
          'warning':'Source imposed prefixes excluded; complete numeric keys are not language evidence.'})
    reproduce(out)
    manifest(out)
    print(json.dumps({'mode':'actual','status':result['status'],'elapsed_seconds':result['elapsed_seconds'],
                      'counts':dict(counts),'statuses':dict(statuses)}))


def reproduce(out):
    text='''Status: fully keyed Tier1 codepoint inverse-pull screen; no verified plaintext claim.

Python3.9+ standard library. Fresh complete-key fixture seeds202610131600..603.
The packet is the pinned grimm_small_cribs_20261012 source package. All eight
literal words, inventories, zero convention and frame are in INPUTS.json.

Exact PowerShell commands from a clone with a NEW output directory:

```powershell
$researchPrimary = 'C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle'
$researchSource = Join-Path $researchPrimary 'scripts/tier1_codepoint_inverse_deck.py'
$researchOut = Join-Path $researchPrimary 'results/tier1_codepoint_inverse_deck_FRESH'
python $researchSource --primary $researchPrimary --out $researchOut --mode controls
python $researchSource --primary $researchPrimary --out $researchOut --mode prepare
python $researchSource --primary $researchPrimary --out $researchOut --mode actual --root-approved
python $researchSource --primary $researchPrimary --out $researchOut --mode verify
```

No ignored historical epoch archives are needed. Actual replay requires root
authorization and respects the recorded October14,2026 18:45:18UTC deadline.
Never bypass that stop or reuse an ACTUAL_STARTED output directory. Controls
are known deterministic complete-key fixtures, not blind fitted-key recovery.
Source snapshots, trial rows and outputs are ignored/generated with exact pins.
Timestamps/context progress are not expected to reproduce byte-identically.
'''
    (out/'REPRODUCE.md').write_bytes(text.encode('utf8'))


def manifest(out):
    records=[]
    for relative in ARTIFACTS:
        path=out/relative;assert path.is_file(),relative
        record={'path':relative,**pin(path)}
        if relative.endswith('.gz'):
            raw=gzip.decompress(path.read_bytes())
            record.update(uncompressed_bytes=len(raw),uncompressed_sha256=sha(raw))
        records.append(record)
    write(out/'MANIFEST.json',{'schema':'codepoint_inverse_deck_manifest_v1','created_UTC':utc(),
          'files':records,'source':pin(Path(__file__)),'generated_must_remain_ignored':True,
          'reproduction':'Exact commands/dependencies/seeds in REPRODUCE.md; self-contained final source.'})


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--primary',type=Path,required=True);parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--mode',choices=('controls','prepare','actual','verify'),required=True)
    parser.add_argument('--root-approved',action='store_true');args=parser.parse_args()
    primary,out=args.primary.resolve(),args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if args.mode=='controls':controls(primary,out)
    elif args.mode=='prepare':prepare(primary,out)
    elif args.mode=='actual':actual(primary,out,args.root_approved)
    else:
        for record in load(out/'MANIFEST.json')['files']:
            checked(out/record['path'],(record['bytes'],record['sha256']))
            if 'uncompressed_sha256' in record:
                raw=gzip.decompress((out/record['path']).read_bytes())
                assert len(raw)==record['uncompressed_bytes'] and sha(raw)==record['uncompressed_sha256']
        print(json.dumps({'status':'VERIFY_PASS','science_reruns':0}))


if __name__=='__main__':main()
