#!/usr/bin/env python3
"""One fixed LUMIKKI-output, plus/lag1 plaintext-autokey83 crib screen.

B=indices_P(stableunique(LUMIKKI+P)), S=B inverse. Initial previous plaintext
rank is the single unknown primer k. Emit B[(p+previous)%83], then previous=p.
Canonical c0 is opaque metadata; c1 event0; header15 plaintext/history carries
into c16. Every supported nonempty crib identifies k=S(c1)-rank_P(crib0).
Known p[i]=p[i-2] at i>=2 forces adjacent equal labels (ABA and AAA alike).
Only the finished FI literary packet is eligible; no source/lag/sign menu.
"""
import argparse
import gzip
import hashlib
import json
import platform
import time
from collections import Counter
from pathlib import Path
N=83
WORD='LUMIKKI'
IDS=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[99,103,118,102,137,124,119,120,114]
GROUPS={'G24':['east1','west1','east2'],'G20':['east4','west4','east5']}
CAPS={'G24':24,'G20':20}
REGISTRIES=[('results/plaintext_alphabets_20261011/ALPHABETS.json',78202,
 '1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
 ('results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json',3352,
 'ba593168eba45ac01b1f237abdf127a46142bd63d3d393ffa1416f83c382f027')]
CONTEXT=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/CRIB_ATTACK_PLAN.md','notes/DECRYPTION_ASSUMPTIONS.md','notes/PLAINTEXT_ALPHABETS.md']
OLD_FILES=['results/'+pkg+'/'+name for pkg in ['tier1_crib_quagmire83_20261011',
 'tier1_kalevala_crib_periodic_20261011'] for name in ['RESULT.json','INPUTS.json']]
CANONICAL='data/derived/messages.json'
CANON_PIN=(834847,'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08')
ASSUMPTIONS={
 'family':'fixed keyword-output plus lag1 plaintext-autokey83 adaptation,not new family or Noita attribution',
 'book':'B=indices_P(stableunique(exact LUMIKKI+P));S inverse;known full83 permutation',
 'encoder':'initial previous=k;emit B[(rank_P(char)+previous)%83];previous=rank_P(char)',
 'complete_key':'one residue k=(S(c1)-rank_P(firstcribchar))%83;empty crib leaves83 possibilities',
 'inverse':'p0=S(c1)-k;then p_t=S(c_(t+1))-p_(t-1),allmod83',
 'frame':'c0opaque metadata;c1event0;headerc1..15 decoded;state carries into bodyc16;common reset/key acrossnine',
 'alphabet':'unchanged P83-001..030;every83 symbol ordinary;unsupported chars never repaired',
 'source':'completed FI-only literary packet;all50 FI Kalevala origins and50 A14-normalized Finnish Grimm titles,original/separate uppercase,exact24/20 windows',
 'preclusion':'known char[i]==char[i-2],i>=2 forces adjacent output repeat;ABA andAAA source-only dispositions earn0 Eye credit',
 'old_scope':'identity-coordinate plaintext-autokey and fixed-book periodic masks do not transfer negatives by analogy;finite-prefix mask agreement is not full-rule alias',
 'primer_persistence':'wrong primer delta changes rank_t by(-1)^(t+1)*delta;body not primer-independent',
 'checks':'four fresh exact scalar keys/fulltexts;modest independent book/inverse/boundary/state/corruption checks beforecanonical',
 'reading':'only complete hits get all-nine ordinary c1..end/header15/contextualbody reencryption and actual uncribbed reading',
 'limits':'identical openings reuse imposed constraints;no universal no-repeat/flat/mod101/authorship/blinding claim;isolatedwords0credit;capsUNKNOWN',
 'metadata':'c0 passthrough gives0 marker/plaintext credit;one actual run or skipcanonical if all sourceprecluded'}

def sha(data):return hashlib.sha256(data).hexdigest()
def pin(path):
    data=Path(path).read_bytes();return {'bytes':len(data),'sha256':sha(data)}
def read_pinned(path,size,digest):
    data=Path(path).read_bytes()
    if len(data)!=size or sha(data)!=digest:raise ValueError('input pin mismatch '+str(path))
    return data
def write_json(path,obj):
    Path(path).write_bytes((json.dumps(obj,ensure_ascii=True,indent=2,sort_keys=True)+'\n').encode())
def read_json(path):return json.loads(Path(path).read_bytes())
def write_gz(path,obj):
    data=(json.dumps(obj,ensure_ascii=True,separators=(',',':'))+'\n').encode()
    Path(path).write_bytes(gzip.compress(data,mtime=0))
    return {**pin(path),'raw_bytes':len(data),'raw_sha256':sha(data)}
def read_gz(path):return json.loads(gzip.decompress(Path(path).read_bytes()))
def contexts(root):return {rel:pin(root/rel) for rel in CONTEXT}
def alphabets(root):
    rows=[]
    for rel,size,digest in REGISTRIES:rows.extend(json.loads(read_pinned(root/rel,size,digest))['alphabets'])
    assert [a['id'] for a in rows]==[f'P83-{i:03}' for i in range(1,31)]
    for a in rows:
        p=a['characters']
        assert len(p)==len(set(p))==N and set(WORD)<=set(p)
        assert sha(p.encode())==a['UTF8_sha256']
        assert [f'U+{ord(ch):04X}' for ch in p]==a['codepoints']
    return rows

def book(p):
    b=list(dict.fromkeys([p.index(ch) for ch in WORD]+list(range(N))))
    return b,[b.index(i) for i in range(N)]
def encode(p,text,k):
    if type(k) is not int or not 0<=k<N:raise ValueError('primer outside0..82')
    b,_=book(p);previous=k;out=[]
    for ch in text:
        current=p.index(ch);out.append(b[(current+previous)%N]);previous=current
    return out
def decode(p,labels,k):
    if type(k) is not int or not 0<=k<N or any(type(y) is not int or not 0<=y<N for y in labels):
        raise ValueError('rank/label/primer bounds')
    _,s=book(p);previous=k;out=[]
    for y in labels:
        previous=(s[y]-previous)%N;out.append(p[previous])
    return ''.join(out)
def identify(p,char,y):
    if type(y) is not int or not 0<=y<N:raise ValueError('firstlabel bounds')
    return (book(p)[1][y]-p.index(char))%N
def oracle(p,text,k):
    # Independent literal character book and scanning, not numeric B composition.
    chars=[]
    for ch in WORD+p:
        if ch not in chars:chars.append(ch)
    previous=k;out=[]
    for ch in text:
        rank=next(i for i,c in enumerate(p) if c==ch)
        emitted=chars[(rank+previous)%len(chars)]
        out.append(next(i for i,c in enumerate(p) if c==emitted));previous=rank
    return out

def source_disposition(p,text):
    unsupported=sorted(set(text)-set(p))
    witnesses=[{'index':i,'characters':text[i-2:i+1],'equal_positions':[i-2,i],
        'forced_equal_canonical_labels':[i,i+1]} for i in range(2,len(text)) if text[i]==text[i-2]]
    if unsupported:return {'status':'INELIGIBLE','unsupported':unsupported,'ABA_witnesses':witnesses}
    if witnesses:return {'status':'SOURCE_ABA_PRECLUDED','ABA_witnesses':witnesses,'new_Eye_credit':0}
    if not text:return {'status':'UNIDENTIFIED','free_primers':83}
    return {'status':'ELIGIBLE'}

def crib_check(p,text,labels):
    disposition=source_disposition(p,text)
    if disposition['status']!='ELIGIBLE':return {**disposition,'k':None}
    if len(text)>len(labels):return {'status':'INELIGIBLE','reason':'window overlength','k':None}
    k=identify(p,text[0],labels[0]);prediction=encode(p,text,k)
    bad=next((i for i,(a,b) in enumerate(zip(prediction,labels)) if a!=b),None)
    return {'status':'CRIB_HIT' if bad is None else 'CONTRADICTION','k':k,
        'known_constraints':len(text),'after_identification':len(text)-1,
        'witness':None if bad is None else {'event':bad,'canonical_index':bad+1,
            'predicted':prediction[bad],'observed':labels[bad]}}

def run_controls(root,out):
    aa=alphabets(root);checks=[];fresh=[]
    def ok(name,condition,cases=1,detail=None):
        if not condition:raise AssertionError(name)
        checks.append({'name':name,'status':'PASS','cases':cases,'detail':detail})
    for ident,k in [('P83-004',0),('P83-015',82),('P83-026',37),('P83-030',53)]:
        p=next(a['characters'] for a in aa if a['id']==ident)
        text=''.join(p[(19*t+5)%N] for t in range(137))+p[82]+p[0]+p[82]
        labels=oracle(p,text,k);found=identify(p,text[0],labels[0])
        recovered=decode(p,labels,found)
        ok('fresh_exact_primer_and_fulltext_'+ident,found==k and recovered==text and encode(p,text,found)==labels)
        fresh.append({'P':ident,'primer':k,'text':text,'labels':labels,'recovered_primer':found,
                      'exact_key':True,'exact_fulltext':True})
    for a in aa:
        p=a['characters'];b,s=book(p)
        chars=[]
        for ch in WORD+p:
            if ch not in chars:chars.append(ch)
        assert ''.join(p[i] for i in b)==''.join(chars)
        assert all(b[s[y]]==y and s[b[y]]==y for y in range(N))
    ok('independent_literal_book_all30_B_S_inverses',True,30)
    p=aa[14]['characters'];k=37
    text=''.join(p[(23*t+9)%N] for t in range(121));labels=oracle(p,text,k)
    assert labels==encode(p,text,k) and decode(p,labels,k)==text
    wrong=decode(p,labels,(k+7)%N)
    shifts=[(p.index(wrong[t])-p.index(text[t]))%N for t in range(len(text))]
    ok('wrong_primer_alternating_persistence_beyond_header_and_crib',
       shifts==[(-7 if t%2==0 else 7)%N for t in range(len(text))],detail={
       'P':aa[14]['id'],'correct_primer':k,'wrong_primer':44,'correct_text':text,'wrong_text':wrong})
    for ranks in [(1,2,1),(3,3,3),(0,82,0)]:
        txt=''.join(p[r] for r in ranks);enc=oracle(p,txt,k)
        assert enc[1]==enc[2] and source_disposition(p,txt)['status']=='SOURCE_ABA_PRECLUDED'
    ordinary=''.join(p[r] for r in [1,2,3])
    ok('ABA_AAA_at_i2_preclude_and_ABC_does_not',source_disposition(p,ordinary)['status']=='ELIGIBLE',4)
    ok('prefix_before_i2_not_precluded',source_disposition(p,p[3]*2)['status']=='ELIGIBLE')
    for length in [0,1,2,3,15,16,24,25]:
        txt=''.join(p[(i*11+4)%N] for i in range(length));enc=oracle(p,txt,82)
        assert encode(p,txt,82)==enc and decode(p,enc,82)==txt
    ok('empty_singleton_odd_and_header_boundary_lengths',True,8)
    ok('empty_key_UNIDENTIFIED',crib_check(p,'',[])['status']=='UNIDENTIFIED')
    enc=encode(p,ordinary,k)
    ok('singleton_complete_primer',crib_check(p,ordinary[:1],enc)['k']==k)
    ok('unsupported_literal_retained',source_disposition(p,'\u2603')['unsupported']==['\u2603'])
    for value in [-1,83,True,1.0]:
        try:decode(p,[0],value)
        except ValueError:pass
        else:raise AssertionError('bad primer accepted')
        try:decode(p,[value],0)
        except ValueError:pass
        else:raise AssertionError('bad label accepted')
    ok('label_primer_integer_and_field_bounds',True,8)
    wire1=list(range(16))[:1]+labels;wire2=[82]+labels
    ok('opaque_c0_invariance',decode(p,wire1[1:],k)==decode(p,wire2[1:],k)==text)
    first=decode(p,labels[:15],k)
    carry=decode(p,labels[15:],p.index(first[-1]))
    ok('ordinary_header15_bodycarry_from_decoded_last_rank',first+carry==text and
       encode(p,carry,p.index(first[-1]))==labels[15:])
    reset=decode(p,labels[15:],k)
    ok('body_reset_is_distinct_and_not_selected',reset!=text[15:] and len(reset)==len(text[15:]))
    second=''.join(p[(17*i+3)%N] for i in range(41))
    oracle_second=oracle(p,second,k)
    encode(p,text,3)
    ok('common_full_message_reset_after_different_prior_message',
       encode(p,second,k)==oracle_second and decode(p,oracle_second,k)==second)
    txt=''.join(p[(i*7+1)%N] for i in range(24))
    assert source_disposition(p,txt)['status']=='ELIGIBLE'
    labs=encode(p,txt,k);bad=labs[:];bad[23]=(bad[23]+1)%N
    honest=crib_check(p,txt,labs);corrupt=crib_check(p,txt,bad)
    ok('post_identification_corruption_last_crib_event',honest['status']=='CRIB_HIT' and
       corrupt['status']=='CONTRADICTION' and corrupt['k']==honest['k'] and corrupt['witness']['event']==23)
    write_gz(out/'generated/FRESH_CONTROLS.json.gz',fresh)
    return {'status':'PASS','checks':checks,'check_rows':len(checks),'fresh_exact_keys':4,
            'fresh_exact_fulltexts':4,'canonical_reads':0,'literary_packet_reads':0,
            'source':pin(Path(__file__))}

SOURCE_BASE='results/finnish_literary_cribs_20261012/'
SOURCE_PINS={SOURCE_BASE+name+'.json':(size,digest) for name,size,digest in [
 ('COMPACT_PREFIXES',427705,'883091598f006a8076da8c0d80a4df45f18e2481bc7cbd9f8ac01cc8e0df8719'),
 ('RESULT',7647,'3e46e6890e6751a0a8318a74089066ca287e1e317a58117cddf4bb572b46c6df'),
 ('INPUTS',4636,'e40053a798d776a0c2c1bcab89b0879455a2ab142098c2cda1899d1e60ca6d88'),
 ('MANIFEST',2433,'e0ffde22be79a641dc224283684c9a9ee3e66559c0768a0272b448c6852ad9d0'),
 ('IMPORT_RECEIPT',2118,'dabf659088c9988a97d1ebeb8f21e19976ac211e5f72edcd70fe0d92bbb0b241')]}
PACKET=SOURCE_BASE+'COMPACT_PREFIXES.json'

def parse_packet(obj):
    rows=obj['hypotheses']
    if not isinstance(rows,list):raise ValueError('hypotheses must be array')
    seen=set();sourceids=[]
    for row in rows:
        if row['id'] in seen:raise ValueError('duplicate source hypothesis ID')
        seen.add(row['id'])
        group=row['group'];text=row['text']
        if group not in GROUPS or row['capacity']!=CAPS[group] or row['members']!=GROUPS[group]:
            raise ValueError('source group/frame mismatch')
        if not isinstance(text,str) or row['length']!=len(text) or len(text)>CAPS[group] or sha(text.encode())!=row['UTF8_sha256']:
            raise ValueError('literal source text pin/length mismatch')
        if not row['origins']:raise ValueError('missing source origins')
        for origin in row['origins']:
            if origin['language']!='Finnish' or origin['source_kind'] not in [
                'A14_NORMALIZED_GRIMM_CONTENTS_TITLE','KALEVALA_RUNO_OPENING_PG7000']:
                raise ValueError('origin outside selected FI namespaces')
            sourceids.append(origin['instance_id'])
    assert len(rows)==330 and len(sourceids)==len(set(sourceids))==400
    assert sum(row['new_exact_group_text'] for row in rows)==200
    return rows

def setup_controls(root,out):
    inp={'source':pin(Path(__file__)),'context':contexts(root),'runtime':platform.python_version(),
        'registries':{r:{'bytes':s,'sha256':h} for r,s,h in REGISTRIES},
        'literary_source_pins':{r:{'bytes':s,'sha256':h} for r,(s,h) in SOURCE_PINS.items()},
        'old_scope_metadata':{r:pin(root/r) for r in OLD_FILES},
        'canonical':{CANONICAL:{'bytes':CANON_PIN[0],'sha256':CANON_PIN[1]}},
        'schema_inspection_before_controls':'Root supplied/imported source schema; one allowed source record/count inspection occurred before final controls, no canonical/key access or blinding claim.',
        'assumptions':ASSUMPTIONS}
    (out/'generated/SOURCE_SNAPSHOT.py').write_bytes(Path(__file__).read_bytes())
    write_json(out/'INPUTS.json',inp)
    control=run_controls(root,out)
    write_json(out/'CONTROLS.json',control)
    books=[]
    for a in alphabets(root):
        b,s=book(a['characters'])
        books.append({'P':a['id'],'characters':a['characters'],'UTF8_sha256':a['UTF8_sha256'],'B':b,'S':s})
    write_gz(out/'generated/BOOKS.json.gz',books)
    print(json.dumps({k:v for k,v in control.items() if k!='checks'}))

def gate(root,out):
    co=read_json(out/'CONTROLS.json');inp=read_json(out/'INPUTS.json')
    assert co['status']=='PASS' and co['fresh_exact_keys']==co['fresh_exact_fulltexts']==4
    assert pin(Path(__file__))==co['source']
    assert Path(__file__).read_bytes()==(out/'generated/SOURCE_SNAPSHOT.py').read_bytes()
    assert contexts(root)==inp['context']
    return inp

def load_source(root):
    source=None
    for rel,(size,digest) in SOURCE_PINS.items():
        obj=json.loads(read_pinned(root/rel,size,digest))
        if rel==PACKET:source=obj
    return source,parse_packet(source)

def prepare(root,out):
    gate(root,out)
    if (out/'PREPARED.json').exists():raise ValueError('preparation already done')
    source,rows=load_source(root);aa=alphabets(root)
    eligibility=[];counts=Counter();flags=Counter()
    for a in aa:
        p=a['characters']
        for row in rows:
            result=source_disposition(p,row['text'])
            supported=a['id'] in row['eligible_alphabet_ids']
            assert supported==(not bool(set(row['text'])-set(p)))
            counts[result['status']]+=1
            flags['unsupported_and_ABA']+=bool(result.get('unsupported')) and bool(result.get('ABA_witnesses'))
            eligibility.append({'id':a['id']+':'+row['id'],'P':a['id'],'hypothesis_id':row['id'],
                'text_UTF8_sha256':row['UTF8_sha256'],'old_source_alias':not row['new_exact_group_text'],**result})
    ep=write_gz(out/'generated/ELIGIBILITY.json.gz',eligibility)
    prepared={'status':'SOURCE_ONLY_PREPARED_BEFORE_CANONICAL','source':pin(Path(__file__)),
        'nominal':len(eligibility),'disjoint':dict(counts),'intersection_flags':dict(flags),
        'hypotheses':len(rows),'origin_instances':sum(len(row['origins']) for row in rows),
        'new_title_hypotheses':sum(row['new_exact_group_text'] for row in rows),
        'prior_source_hypotheses':sum(not row['new_exact_group_text'] for row in rows),
        'source_alias_is_not_cipher_negative':True,'source_source_only_credit':0,
        'source_supported_pairs':counts['ELIGIBLE']+counts['SOURCE_ABA_PRECLUDED']+counts['UNIDENTIFIED'],
        'eligibility':ep,'canonical_reads':0,'assumptions':ASSUMPTIONS}
    assert prepared['nominal']==9900 and prepared['source_supported_pairs']==4092
    write_json(out/'PREPARED.json',prepared)
    print(json.dumps({'stage':'prepare','nominal':prepared['nominal'],'disjoint':dict(counts),
        'source_supported_pairs':prepared['source_supported_pairs'],'canonical_reads':0}))

def actual(root,out):
    start=time.monotonic();inp=gate(root,out);prepared=read_json(out/'PREPARED.json')
    if (out/'ACTUAL_STARTED.json').exists():raise ValueError('one actual stage already started; never rerun')
    source,rows=load_source(root);aa=alphabets(root)
    byid={row['id']:row for row in rows};eligibility=read_gz(out/'generated/ELIGIBILITY.json.gz')
    skip=prepared['disjoint'].get('ELIGIBLE',0)==0
    write_json(out/'ACTUAL_STARTED.json',{'status':'CANONICAL_SKIPPED_NO_ELIGIBLE' if skip else 'ACTUAL_STARTED_ONCE',
        'source':inp['source'],'canonical_reads_planned':0 if skip else 1})
    wires={}
    if not skip:
        data=read_pinned(root/CANONICAL,*CANON_PIN);messages=json.loads(data)['messages']
        assert set(messages)==set(IDS)
        wires={i:messages[i]['values'] for i in IDS}
        assert [len(wires[i]) for i in IDS]==LENGTHS
        assert all(type(y) is int and 0<=y<N for w in wires.values() for y in w)
        for group in GROUPS:
            prefix=[wires[i][1:1+CAPS[group]] for i in GROUPS[group]]
            assert all(pfx==prefix[0] for pfx in prefix)
    trials=[];counts=Counter();keys={};known=post=0
    for a in aa:
        p=a['characters']
        for entry in [e for e in eligibility if e['P']==a['id']]:
            row=byid[entry['hypothesis_id']]
            if entry['status']!='ELIGIBLE':result={'k':None,**{k:v for k,v in entry.items() if k not in ['id','P','hypothesis_id']}}
            elif time.monotonic()-start>3600:result={'status':'UNKNOWN_CAP','k':None}
            else:
                labels=wires[GROUPS[row['group']][0]][1:1+row['length']]
                result=crib_check(p,row['text'],labels)
            counts[result['status']]+=1;known+=result.get('known_constraints',0);post+=result.get('after_identification',0)
            trial={'id':entry['id'],'P':a['id'],'P_UTF8_sha256':a['UTF8_sha256'],'hypothesis_id':row['id'],
                'group':row['group'],'text':row['text'],'origins_reference':PACKET+'#'+row['id'],
                'text_UTF8_sha256':row['UTF8_sha256'],'old_source_alias_only':not row['new_exact_group_text'],
                'frame':ASSUMPTIONS['frame'],**result}
            if result['status']=='CRIB_HIT':
                prediction=encode(p,row['text'],result['k'])
                assert all(prediction==wires[i][1:1+row['length']] for i in GROUPS[row['group']])
                keys.setdefault((a['id'],result['k']),[]).append(trial['id'])
            trials.append(trial)
    outputs=[]
    for (ident,k),hits in sorted(keys.items()):
        p=next(a['characters'] for a in aa if a['id']==ident)
        for mid in IDS:
            text=decode(p,wires[mid][1:],k);header=text[:15];body=text[15:]
            assert encode(p,text,k)==wires[mid][1:]
            assert encode(p,header,k)==wires[mid][1:16]
            assert encode(p,body,p.index(header[-1]))==wires[mid][16:]
            outputs.append({'id':ident+':k'+str(k)+':'+mid,'P':ident,'primer':k,'message':mid,
                'text':text,'UTF8_sha256':sha(text.encode()),'header15':header,'body':body,
                'ordinary_full_c1_end':True,'ordinary_header15':True,'ordinary_context_body':True,
                'crib_trial_ids':hits,'c0_opaque':wires[mid][0],'marker_plaintext_credit':0})
    accounting={'nominal':len(trials),'disjoint':dict(counts),'new_checked_tuples':counts['CONTRADICTION']+counts['CRIB_HIT'],
        'new_known_constraints':known,'new_after_identification_constraints':post,
        'source_ABA_preclusions_zero_Eye_credit':counts['SOURCE_ABA_PRECLUDED'],
        'historical_cipher_negative_reuses':0,'whole_trial_aliases':0,'compatible_crib_keys':counts['CRIB_HIT'],
        'unique_complete_keys':len(keys),'key_origin_aliases':sum(max(0,len(v)-1) for v in keys.values()),
        'unknown':counts['UNIDENTIFIED']+counts['UNKNOWN_CAP'],'canonical_reads':0 if skip else 1}
    assert len(trials)==9900==sum(counts.values())
    tp=write_gz(out/'generated/TRIAL_ROWS.json.gz',trials)
    op=write_gz(out/'generated/OUTPUTS.json.gz',outputs)
    write_json(out/'ACCOUNTING.json',accounting)
    result={'status':'READING_PENDING' if outputs else 'UNCLEAR' if accounting['unknown'] else 'NOTHING',
        'source':inp['source'],'source_unchanged':True,'accounting':accounting,'seconds':time.monotonic()-start,
        'generated_full_outputs':len(outputs),'ordinary_full_checks':len(outputs),'ordinary_header_checks':len(outputs),
        'ordinary_body_checks':len(outputs),'displayed_outputs':0,'actually_read_outputs':0,'unread_outputs':len(outputs),
        'coherent_uncribbed':None if outputs else 0,'marker_plaintext_credit':0,'hypothesis_source_packet':PACKET,
        'trials':tp,'outputs':op,'assumptions':ASSUMPTIONS}
    write_json(out/'RESULT.json',result)
    write_json(out/'READING.json',{'status':'PENDING' if outputs else 'NO_COMPLETE_KEYS_NO_OUTPUTS','read':[],
        'generated':len(outputs),'ordinary_full_header_body':len(outputs),'displayed':0,'actually_read':0,
        'unread_ids':[o['id'] for o in outputs],'coherent_ids':[],'isolated_word_credit':0,'marker_plaintext_credit':0})
    write_json(out/'generated/DISPLAY_LOG.json',{'batches':[]})
    lines=['# Fixed LUMIKKI plus lag1 plaintext-autokey83','',
        'Old source aliases do not reuse a cipher negative. Every tuple/key/preclusion/witness is pinned in generated/TRIAL_ROWS.','',
        '| P | Unsupported | Source ABA/AAA | New checks | Contradictions | Hits | Unknown |',
        '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for a in aa:
        c=Counter(t['status'] for t in trials if t['P']==a['id'])
        lines.append(f"| {a['id']} | {c['INELIGIBLE']} | {c['SOURCE_ABA_PRECLUDED']} | {c['CONTRADICTION']+c['CRIB_HIT']} | {c['CONTRADICTION']} | {c['CRIB_HIT']} | {c['UNIDENTIFIED']+c['UNKNOWN_CAP']} |")
    (out/'KEY_TRIAL_ROWS.md').write_bytes(('\n'.join(lines)+'\n').encode())
    fresh_commands(root,out)
    if not outputs:manifest(out)
    print(json.dumps({'stage':'actual','accounting':accounting,'generated_outputs':len(outputs),'source':inp['source']}))

def show(root,out,start,count):
    gate(root,out);rows=read_gz(out/'generated/OUTPUTS.json.gz')[start:start+count]
    bindings=[]
    for row in rows:
        assert sha(row['text'].encode())==row['UTF8_sha256']
        print(row['id']+' | '+row['UTF8_sha256'])
        print('FULL c1..end: '+row['text'])
        print('HEADER15: '+row['header15'])
        print('BODY: '+row['body'])
        bindings.append({'id':row['id'],'UTF8_sha256':row['UTF8_sha256'],'characters':len(row['text'])})
    log=read_json(out/'generated/DISPLAY_LOG.json')
    log['batches'].append({'start':start,'count':len(rows),'encoding':'UTF-8','bindings':bindings,'scientific_rerun':False})
    write_json(out/'generated/DISPLAY_LOG.json',log)
    print(json.dumps({'displayed_records':len(rows),'start':start}))

def record_read(root,out,start,count,judgment):
    gate(root,out);rows=read_gz(out/'generated/OUTPUTS.json.gz')[start:start+count]
    displayed={b['id']:b for batch in read_json(out/'generated/DISPLAY_LOG.json')['batches'] for b in batch['bindings']}
    reading=read_json(out/'READING.json');prior={r['id']:r for r in reading['read']}
    for row in rows:
        assert row['id'] in displayed and displayed[row['id']]['UTF8_sha256']==row['UTF8_sha256']
        prior[row['id']]={**displayed[row['id']],'displayed_UTF8':True,'actually_read_full_header_body':True,
            'uncribbed_judgment':judgment,'isolated_word_credit':0,'marker_plaintext_credit':0}
    reading['read']=list(prior.values());reading['actually_read']=len(prior);reading['displayed']=len(displayed)
    reading['coherent_ids']=[r['id'] for r in prior.values() if r['uncribbed_judgment']=='COHERENT_NEEDS_HANDOFF']
    reading['unread_ids']=[r['id'] for r in read_gz(out/'generated/OUTPUTS.json.gz') if r['id'] not in prior]
    write_json(out/'READING.json',reading)
    print(json.dumps({'marked_actual_read':len(rows),'total':len(prior),'judgment':judgment}))

COMPACT=['INPUTS.json','CONTROLS.json','PREPARED.json','ACTUAL_STARTED.json','ACCOUNTING.json',
         'RESULT.json','READING.json','KEY_TRIAL_ROWS.md','FRESH_REGEN.md']
BULK=['SOURCE_SNAPSHOT.py','FRESH_CONTROLS.json.gz','BOOKS.json.gz','ELIGIBILITY.json.gz',
      'TRIAL_ROWS.json.gz','OUTPUTS.json.gz','DISPLAY_LOG.json']

def fresh_commands(root,out):
    text='''# Fresh reproduction

Never rerun the pinned actual directory. Use the held source, immutable registry
and finished FI-only source pins, Python standard library and a fresh --out.
No random seed or external packages. No old code execution or source fetch.

```powershell
python -X utf8 scripts/tier1_finnish_quagmire_plain_autokey83.py --stage controls --root '{root}' --out '{fresh}'
python -X utf8 scripts/tier1_finnish_quagmire_plain_autokey83.py --stage prepare --root '{root}' --out '{fresh}'
python -X utf8 scripts/tier1_finnish_quagmire_plain_autokey83.py --stage actual --root '{root}' --out '{fresh}'
```

Preparation preserves literal unsupported/ABA/AAA/empty rows. Source aliases
are not cipher negatives. Actual opens canonical once only if eligible rows
remain; otherwise it skips canonical. Complete keys generate allnine ordinary
full/header15/contextualbody reencryption. If outputs exist, display small UTF8
batches with --stage show --start 0 --count 9, actually read FULL/HEADER/BODY
beyond imposed cribs, then --stage read --judgment NO_COHERENT or
COHERENT_NEEDS_HANDOFF. Finalize only after all IDs/hashes genuinely read.

```powershell
python -X utf8 scripts/tier1_finnish_quagmire_plain_autokey83.py --stage finalize --root '{root}' --out '{fresh}'
python -X utf8 scripts/tier1_finnish_quagmire_plain_autokey83.py --stage verify --root '{root}' --out '{fresh}'
```

Verification checks compact/gzip raw hashes without a scientific rerun.
Source packet is referenced by raw pins and hypothesis/origin IDs, not copied.
Bulk remains ignored. c0 passthrough earns0 marker/plaintext credit; shared
starts reuse imposed constraints. No new cipher-family/author/blinding claim.
'''.format(root=str(root).replace('\\','/'),fresh=str(out).replace('\\','/')+'_FRESH')
    (out/'FRESH_REGEN.md').write_bytes(text.encode())

def manifest(out):
    compact={name:pin(out/name) for name in COMPACT};bulk={}
    for name in BULK:
        data=(out/'generated'/name).read_bytes();entry={'bytes':len(data),'sha256':sha(data)}
        if name.endswith('.gz'):
            raw=gzip.decompress(data);entry.update({'raw_bytes':len(raw),'raw_sha256':sha(raw)})
        bulk['generated/'+name]=entry
    write_json(out/'MANIFEST.json',{'schema':'raw_manifest_v1','source':pin(Path(__file__)),
        'compact':compact,'generated':bulk,'compact_count_including_manifest':len(COMPACT)+1,
        'manifest_self_pin':'excluded; MANIFEST included in counts; root import receipt may pin it',
        'fresh_commands':'FRESH_REGEN.md','scientific_reruns':0})

def finalize(root,out):
    gate(root,out);result=read_json(out/'RESULT.json');reading=read_json(out/'READING.json')
    outputs=read_gz(out/'generated/OUTPUTS.json.gz')
    read={r['id']:r for r in reading['read']}
    assert set(read)=={r['id'] for r in outputs}
    for row in outputs:assert read[row['id']]['UTF8_sha256']==row['UTF8_sha256']
    result.update({'status':'SIGNAL_NEEDS_HANDOFF' if reading['coherent_ids'] else 'UNCLEAR' if result['accounting']['unknown'] else 'NOTHING',
        'displayed_outputs':reading['displayed'],'actually_read_outputs':reading['actually_read'],'unread_outputs':0,
        'coherent_uncribbed':len(reading['coherent_ids'])})
    reading['status']='ALL_ACTUALLY_READ' if outputs else 'NO_COMPLETE_KEYS_NO_OUTPUTS'
    write_json(out/'RESULT.json',result);write_json(out/'READING.json',reading);manifest(out)
    print(json.dumps({'status':result['status'],'accounting':result['accounting'],'generated':len(outputs),
        'displayed':reading['displayed'],'actually_read':reading['actually_read'],'coherent':result['coherent_uncribbed']}))

def verify(out):
    m=read_json(out/'MANIFEST.json')
    assert m['source']==pin(Path(__file__))
    assert Path(__file__).read_bytes()==(out/'generated/SOURCE_SNAPSHOT.py').read_bytes()
    for name,entry in {**m['compact'],**m['generated']}.items():
        data=(out/name).read_bytes();assert len(data)==entry['bytes'] and sha(data)==entry['sha256']
        if 'raw_sha256' in entry:
            raw=gzip.decompress(data);assert len(raw)==entry['raw_bytes'] and sha(raw)==entry['raw_sha256']
    compact=sum(e['bytes'] for e in m['compact'].values())+(out/'MANIFEST.json').stat().st_size
    print(json.dumps({'status':'MANIFEST_VERIFIED_WITHOUT_RERUN','source':m['source'],
        'source_LF':b'\r' not in Path(__file__).read_bytes(),'source_ASCII':Path(__file__).read_bytes().isascii(),
        'compact_count_including_manifest':len(m['compact'])+1,'compact_bytes_including_manifest':compact,
        'source_plus_compact_bytes':compact+m['source']['bytes'],'generated_count':len(m['generated']),
        'generated_stored_bytes':sum(e['bytes'] for e in m['generated'].values()),
        'manifest':pin(out/'MANIFEST.json'),'result':pin(out/'RESULT.json'),'scientific_reruns':0}))

def main():
    par=argparse.ArgumentParser()
    par.add_argument('--stage',required=True,choices=['controls','prepare','actual','show','read','finalize','verify'])
    par.add_argument('--root',required=True,type=Path);par.add_argument('--out',required=True,type=Path)
    par.add_argument('--start',type=int,default=0);par.add_argument('--count',type=int,default=9)
    par.add_argument('--judgment',choices=['NO_COHERENT','COHERENT_NEEDS_HANDOFF'])
    args=par.parse_args()
    if args.stage=='controls':
        if args.out.exists():raise ValueError('controls requires absent fresh --out')
        args.out.mkdir(parents=True);(args.out/'generated').mkdir();setup_controls(args.root,args.out)
    elif args.stage=='prepare':prepare(args.root,args.out)
    elif args.stage=='actual':actual(args.root,args.out)
    elif args.stage=='show':show(args.root,args.out,args.start,args.count)
    elif args.stage=='read':
        if args.judgment is None:raise ValueError('actual reading judgment required')
        record_read(args.root,args.out,args.start,args.count,args.judgment)
    elif args.stage=='finalize':finalize(args.root,args.out)
    else:verify(args.out)
if __name__=='__main__':main()
