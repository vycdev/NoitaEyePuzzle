#!/usr/bin/env python3
"""ONE exact Work/+1 full83 body-reset screen; unconditional suffix reading.

All metadata c0..15 remains opaque. Fixed P, B=indices_P(stableunique(Work+P)),
Q=B inverse, q_next=q_prev+rank_P(plaintext)+1 mod83; emit B[q_next].
The first known body character identifies theta; subsequent body characters
are independent of theta. Rank82 is an ordinary zero-step character.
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
WORD='Work'
IDS=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[99,103,118,102,137,124,119,120,114]
GROUPS={'BODY9':{'ids':['east1','west1','east2'],'cap':9},
        'BODY5':{'ids':['east4','west4','east5'],'cap':5}}
REGISTRIES=[('results/plaintext_alphabets_20261011/ALPHABETS.json',78202,
 '1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
 ('results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json',3352,
 'ba593168eba45ac01b1f237abdf127a46142bd63d3d393ffa1416f83c382f027')]
SELECTED='results/sampo_description_cribs_20261012/generated/SELECTED_FIELDS.json.gz'
SOURCE_PINS={SELECTED:(1866,'3be24f11c7e3314d421ff300a1d44113b1c091d763cfcb043502d26092e64165')}
for name,size,digest in [
 ('MANIFEST',7818,'f2a2e1f7b1835b7bbfa2fd9c9f67cc394646e4bc0a94947b5327c59085d7b6ea'),
 ('INPUTS',11979,'1f2b9f81428c547e02211e07534e95fc07bbed0b47cadf1f946f69abf8296124'),
 ('RESULT',6698,'4c6caed76989d22699e6dd36ba8fae27be82db2d5c3696a0ef588d5042b52b6e'),
 ('IMPORT_RECEIPT',1855,'4d7428cbeacbb4062e62b7e91641cd696d9382767a22f90c2d97e48842e23c9d')]:
    SOURCE_PINS['results/sampo_description_cribs_20261012/'+name+'.json']=(size,digest)
OLD='results/tier1_crib_keyword_affine_wheel_20261011/'
OLD_FILES=[OLD+name for name in ['RESULT.json','INPUTS.json','KEY_TRIAL_ROWS.md']]
OLD_WORDS=['LUMIKKI','KOLMISILM\u00c4','NOITA','SAMPO','KALEVALA',
           'V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN','LOUHI']
CONTEXT=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/CRIB_ATTACK_PLAN.md','notes/DECRYPTION_ASSUMPTIONS.md','notes/PLAINTEXT_ALPHABETS.md',
 'notes/SAMPO_DESCRIPTION_CRIBS_20261012.md','notes/HUTTON_BODY_PREFLIGHT_20261012.md']
CANONICAL='data/derived/messages.json'
CANON_PIN=(834847,'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08')
ASSUMPTIONS={
 'family':'cyclic full83 ciphertext-autokey; exact affine keyword-wheel subcase a1/b82, not new family',
 'book':'B=indices_P(stableunique(exactcase Work+P));Q inverse;one deterministic book per fixed order',
 'encoder':'q_next=(q_prev+rank_P(p)+1)%83;emit B[q_next]',
 'key':'theta=(Q(c16)-rank_P(firstcribchar)-1)%83;83 possible primers for empty crib only',
 'decoder':'event0=P[(Q(c16)-theta-1)%83];t>=1=P[(Q(c16+t)-Q(c15+t)-1)%83]',
 'frame':'forward;c0..15 opaque metadata;c16 event0;common body reset theta;every final label retained',
 'crib':'every Sampo0..13 matched declaration;existing original/uppercase whole-field variants;source-start min9/min5, all origins',
 'normalization':'consume pinned variants verbatim;no placeholder/whitespace/case/source repairs',
 'full83':'rank82 ordinary zero step, never reserved/dropped;later known rank82 forces repeat and gives zero-credit source preclusion',
 'reading':'all270 conditional suffixes genuinely displayed/read absent exact completed alias;event0 UNKNOWN;complete hits all-nine fullBODY checks/read',
 'metadata_credit':'opaque-header passthrough earns0 header/full-message plaintext credit',
 'historical':'old eight books/P001..029/c2text/header14carry/old cribs produced0 readouts;identity-book lag1 differs;no old negative transfer by analogy',
 'shared_constraints':'equal group openings reuse evidence, not independent plaintext confirmation',
 'source_provenance':'current/unverified-October game wording;Work supplied word, not evidence of actual Eye key',
 'limits':'no universal no-repeat/flatness/mod101/authorship/blinding claim;no solver/scorer/statistical menu;capsUNKNOWN'}


def sha(data):
    return hashlib.sha256(data).hexdigest()
def pin(path):
    data=Path(path).read_bytes()
    return {'bytes':len(data),'sha256':sha(data)}
def read_pinned(path,size,digest):
    data=Path(path).read_bytes()
    if len(data)!=size or sha(data)!=digest:
        raise ValueError('input pin mismatch '+str(path))
    return data
def write_json(path,obj):
    Path(path).write_bytes((json.dumps(obj,ensure_ascii=True,indent=2,sort_keys=True)+'\n').encode())
def read_json(path):
    return json.loads(Path(path).read_bytes())
def write_gz(path,obj):
    data=(json.dumps(obj,ensure_ascii=True,separators=(',',':'))+'\n').encode()
    Path(path).write_bytes(gzip.compress(data,mtime=0))
    return {**pin(path),'raw_bytes':len(data),'raw_sha256':sha(data)}
def read_gz(path):
    return json.loads(gzip.decompress(Path(path).read_bytes()))
def contexts(root):
    return {rel:pin(root/rel) for rel in CONTEXT}
def alphabets(root):
    rows=[]
    for rel,size,digest in REGISTRIES:
        rows.extend(json.loads(read_pinned(root/rel,size,digest))['alphabets'])
    assert [a['id'] for a in rows]==[f'P83-{i:03}' for i in range(1,31)]
    for a in rows:
        p=a['characters']
        assert len(p)==len(set(p))==83 and set(WORD)<=set(p)
        assert sha(p.encode())==a['UTF8_sha256']
        assert [f'U+{ord(c):04X}' for c in p]==a['codepoints']
    return rows

def book(p,word=WORD):
    b=list(dict.fromkeys([p.index(c) for c in word]+list(range(N))))
    q=[b.index(i) for i in range(N)]
    return b,q

def encode(p,text,theta):
    if type(theta) is not int or not 0<=theta<N:
        raise ValueError('theta outside0..82')
    b,_=book(p)
    state=theta
    out=[]
    for ch in text:
        state=(state+p.index(ch)+1)%N
        out.append(b[state])
    return out

def decode(p,labels,theta):
    if type(theta) is not int or not 0<=theta<N or any(type(c) is not int or not 0<=c<N for c in labels):
        raise ValueError('label/primer outside0..82')
    _,q=book(p)
    previous=theta
    out=[]
    for label in labels:
        current=q[label]
        out.append(p[(current-previous-1)%N])
        previous=current
    return ''.join(out)

def identify(p,char,label):
    if type(label) is not int or not 0<=label<N:
        raise ValueError('firstlabel outside0..82')
    _,q=book(p)
    return (q[label]-p.index(char)-1)%N

def suffix(p,labels):
    if not labels:
        return ''
    _,q=book(p)
    return decode(p,labels[1:],q[labels[0]])

def oracle(p,text,theta):
    chars=[]
    for ch in WORD+p:
        if ch not in chars:
            chars.append(ch)
    cursor=theta
    out=[]
    for ch in text:
        for _ in range(p.find(ch)+1):
            cursor+=1
            if cursor==len(chars):
                cursor=0
        out.append(p.find(chars[cursor]))
    return out

def crib_check(p,text,labels):
    missing=sorted(set(text)-set(p))
    if missing:
        return {'status':'INELIGIBLE','unsupported':missing,'theta':None}
    repeats=[i for i,ch in enumerate(text) if i>0 and ch==p[82]]
    if repeats:
        return {'status':'SOURCE_REPEAT_PRECLUDED','positions':repeats,'theta':None,'new_Eye_credit':0}
    if not text:
        return {'status':'UNIDENTIFIED','theta':None,'free_primers':83}
    if len(text)>len(labels):
        return {'status':'INELIGIBLE','reason':'overlength','theta':None}
    theta=identify(p,text[0],labels[0])
    predicted=encode(p,text,theta)
    bad=next((i for i,(x,y) in enumerate(zip(predicted,labels)) if x!=y),None)
    return {'status':'CRIB_HIT' if bad is None else 'CONTRADICTION','theta':theta,
        'known_constraints':len(text),'after_identification':len(text)-1,
        'witness':None if bad is None else {'body_event':bad,'canonical_index':16+bad,
            'predicted':predicted[bad],'observed':labels[bad]}}

def character_map(p,q,a=1,b=82):
    return ''.join(p[(a*(q[v]-q[u])+b)%N] for u in range(N) for v in range(N))

def alias_audit(root,alphs,out):
    old=read_json(root/OLD_FILES[0])
    assert list(old['execution']['by_word'])==OLD_WORDS
    assert old['actual_read_scope']['body_messages']==0
    configs=[]
    for a in alphs:
        p=a['characters']
        configs.append({'P':a['id'],'p':p,'word':'IDENTITY','q':list(range(N)),
            'completed_readout':True,'coefficient_fixed':(1,0)})
        if a['id']=='P83-030':
            continue
        for word in OLD_WORDS:
            if set(word)<=set(p):
                b,q=book(p,word)
                configs.append({'P':a['id'],'p':p,'word':word,'q':q,'B':b,
                    'completed_readout':False,'coefficient_fixed':None})
    trials=[]
    books=[]
    counts=Counter()
    for a in alphs:
        p=a['characters']
        b,q=book(p)
        target=character_map(p,q)
        books.append({'P':a['id'],'P_characters':p,'B':b,'Q':q,
            'full_character_map':target,'map_UTF8_sha256':sha(target.encode())})
        for oldbook in configs:
            row={'newP':a['id'],'oldP':oldbook['P'],'old_word':oldbook['word'],
                 'completed_readout':oldbook['completed_readout']}
            op,oq=oldbook['p'],oldbook['q']
            if set(op)!=set(p):
                row['status']='DIFFERENT_INVENTORY'
            else:
                if oldbook['coefficient_fixed'] is None:
                    vb=op.index(p[82])
                    one=oq.index((oq[0]+1)%N)
                    va=(op.index(p[(q[one]-q[0]-1)%N])-vb)%N
                else:
                    va,vb=oldbook['coefficient_fixed']
                row['a'],row['b']=va,vb
                witness=None
                for u in range(N):
                    for v in range(N):
                        newchar=p[(q[v]-q[u]-1)%N]
                        oldchar=op[(va*(oq[v]-oq[u])+vb)%N]
                        if newchar!=oldchar:
                            witness={'previous_label':u,'next_label':v,
                                     'new_character':newchar,'old_character':oldchar}
                            break
                    if witness is not None:
                        break
                row['status']='FULL_MAP_ALIAS' if witness is None and va!=0 else 'DISTINCT_FULL_MAP'
                row['witness']=witness
            counts[row['status']]+=1
            trials.append(row)
    completed=[r for r in trials if r['status']=='FULL_MAP_ALIAS' and r['completed_readout']]
    structural=[r for r in trials if r['status']=='FULL_MAP_ALIAS' and not r['completed_readout']]
    bp=write_gz(out/'generated/BOOKS_AND_MAPS.json.gz',{'targets':books,'old_recipes':configs})
    ap=write_gz(out/'generated/SOURCE_ALIAS_ROWS.json.gz',trials)
    receipt={'status':'SOURCE_ONLY_FULL_CHARACTER_MAP_AUDIT','old_input_refs':{r:pin(root/r) for r in OLD_FILES},
        'target_books':len(books),'old_supported_books_and_identity':len(configs),
        'comparisons':len(trials),'dispositions':dict(counts),'completed_readout_aliases':completed,
        'structural_affine_aliases_no_readout':structural,'Eye_reads':0,'new_hypothesis_credit':0,
        'books':bp,'audit_rows':ap,'identity_scope':'completed lag1 identity full83 maps a1/b0; higher lags use other historical state and are not this adjacent-pair rule',
        'old_affine_scope':'any exact source-map equivalence recorded; old0 reads and different crib/frame transfer0 negative credit',
        'old82_scope':'different inventory/rankcarrier/reserved zero; word presence alone is not an alias'}
    write_json(out/'SOURCE_ALIASES.json',receipt)
    return receipt


def controls(root,out):
    aa=alphabets(root)
    checks=[]
    def ok(name,condition,cases=1,detail=None):
        if not condition:
            raise AssertionError(name)
        checks.append({'name':name,'status':'PASS','cases':cases,'detail':detail})
    fresh=[]
    for ident,theta,first in [('P83-006',11,82),('P83-019',82,0),('P83-028',0,29),('P83-030',55,82)]:
        p=next(a['characters'] for a in aa if a['id']==ident)
        ranks=[first]+[(31*t*t+23*t+4)%N for t in range(1,131)]+[82,82,0,82,0]
        text=''.join(p[r] for r in ranks)
        labels=oracle(p,text,theta)
        found=identify(p,text[0],labels[0])
        ok('fresh_exact_theta_and_fulltext_'+ident,found==theta and
           encode(p,text,found)==labels and decode(p,labels,found)==text)
        fresh.append({'P':ident,'theta':theta,'text':text,'labels':labels,'recovered_theta':found,
                      'exact_key':True,'exact_fulltext':True})
    first_cases=0
    for a in aa:
        p=a['characters']
        for rank in range(N):
            outputs=[]
            chars=list(dict.fromkeys(WORD+p))
            for theta in range(N):
                cursor=theta
                for _ in range(rank+1):
                    cursor=(cursor+1)%len(chars)
                label=p.find(chars[cursor])
                assert identify(p,p[rank],label)==theta
                assert encode(p,p[rank],theta)==[label]
                assert decode(p,[label],theta)==p[rank]
                outputs.append(label)
                first_cases+=1
            assert len(set(outputs))==N
    ok('all30_all83_rank_primer_independent_firstsymbol_bijections',first_cases==206670,first_cases)
    seqs=0
    for a in aa:
        p=a['characters']
        for theta in range(N):
            text=''.join(p[r] for r in [82,0,82,82,1,81,0,82,7,17,34,68])
            labels=oracle(p,text,theta)
            assert labels==encode(p,text,theta) and decode(p,labels,theta)==text
            assert labels[2]==labels[1] and labels[3]==labels[2]
            assert suffix(p,labels)==text[1:]
            seqs+=1
    ok('independent_character_book_inverse_endpoints_zero_steps_suffix',True,seqs)
    length_cases=0
    for a in aa:
        p=a['characters']
        for length in [0,1,2,3,4,5,9,82,83,84,121]:
            text=''.join(p[(i*43+17)%N] for i in range(length))
            for theta in [0,82]:
                labels=oracle(p,text,theta)
                assert encode(p,text,theta)==labels and decode(p,labels,theta)==text
                assert suffix(p,labels)==text[1:]
                length_cases+=1
    ok('empty_singleton_lengths_wrap_rank_bounds',True,length_cases)
    for a in aa:
        p=a['characters']
        for theta in range(N):
            label=encode(p,p[82],theta)[0]
            assert label==book(p)[0][theta]
            assert crib_check(p,p[82],[label])['status']=='CRIB_HIT'
            assert crib_check(p,p[0]+p[82],[0,1])['status']=='SOURCE_REPEAT_PRECLUDED'
            assert crib_check(p,p[0]+p[81],[0,1])['status']!='SOURCE_REPEAT_PRECLUDED'
    ok('repeat_preclusion_only_later_rank82_first_event_remains_ordinary',True,2490)
    p=aa[5]['characters']
    text=''.join(p[(i*13+7)%82] for i in range(121))
    labels=encode(p,text,47)
    _,q=book(p)
    firsts={decode(p,labels,t)[0] for t in range(N)}
    ok('theta_washout_after_first_event',len(firsts)==N and all(decode(p,labels,t)[1:]==text[1:] for t in range(N)),83)
    carry=decode(p,labels,q[0])
    ok('reset_vs_observed_c15_carry_only_event0_changes',carry[0]!=text[0] and carry[1:]==text[1:],detail={
        'P':aa[5]['id'],'theta':47,'labels':labels,'reset':text,'observed_c15_label':0,'carry':carry})
    wire1=list(range(16))+labels
    wire2=[82]*16+labels
    ok('opaque_metadata_invariance',decode(p,wire1[16:],47)==decode(p,wire2[16:],47)==text)
    for a in aa:
        ap=a['characters']
        labs=encode(ap,''.join(ap[(t*11+5)%N] for t in range(31)),12)
        tail=suffix(ap,labs)
        assert encode(ap,tail,book(ap)[1][labs[0]])==labs[1:]
    ok('ordinary_conditional_suffix_reencryption_all30',True,30)
    honest=crib_check(p,text[:9],labels)
    broken=labels[:]
    broken[8]=(broken[8]+1)%N
    corrupted=crib_check(p,text[:9],broken)
    ok('post_identification_corruption',honest['status']=='CRIB_HIT' and corrupted['status']=='CONTRADICTION'
       and honest['theta']==corrupted['theta'] and corrupted['witness']['body_event']==8)
    ok('empty_unidentified',crib_check(p,'',[])=={'status':'UNIDENTIFIED','theta':None,'free_primers':83})
    ok('unsupported_kept',crib_check(p,'\u2603',labels)['unsupported']==['\u2603'])
    for value in [-1,83,True,1.0]:
        try:
            decode(p,[0],value)
        except ValueError:
            continue
        raise AssertionError('invalid primer accepted')
    for value in [-1,83,True,1.0]:
        try:
            decode(p,[value],0)
        except ValueError:
            continue
        raise AssertionError('invalid label accepted')
    ok('noninteger_out_of_range_label_primer',True,8)
    val={'text':' A\n$literal\u00e4','codepoints':12,'UTF8_sha256':''}
    val['codepoints']=len(val['text']);val['UTF8_sha256']=sha(val['text'].encode())
    rec={'id':'CTRL','key':'itemdesc_mcguffin_0','record_zero_based':3,'matching_declaration_number':1,
         'case_variants':{'NFC_ORIGINAL':val,'NFC_UPPERCASE_NFC':val}}
    cr,sm=prefix_rows([rec,rec])
    ok('count_schema_literal_prefixes_all_origins_missing',len(cr)==2 and sm['missing_keys']==sorted('itemdesc_mcguffin_'+str(i) for i in range(1,14))
        and all(len(row['origins'])==4 for row in cr) and all(row['text']==val['text'][:row['cap']] for row in cr))
    for count in [True,len(val['text'])-1,len(val['text'])+1,str(len(val['text']))]:
        wrong={**val,'codepoints':count}
        try:
            prefix_rows([{**rec,'case_variants':{'NFC_ORIGINAL':wrong,'NFC_UPPERCASE_NFC':wrong}}])
        except ValueError:
            continue
        raise AssertionError('invalid count accepted')
    ok('count_mismatch_nonboolean_integer_guard',True,4)
    data={'source':pin(Path(__file__)),'context':contexts(root),'runtime':platform.python_version(),
          'registries':{r:{'bytes':s,'sha256':h} for r,s,h in REGISTRIES},
          'source_packet_pins':{r:{'bytes':s,'sha256':h} for r,(s,h) in SOURCE_PINS.items()},
          'old_scope_refs':{r:pin(root/r) for r in OLD_FILES},'canonical_pin':{'bytes':CANON_PIN[0],'sha256':CANON_PIN[1]},
          'assumptions':ASSUMPTIONS}
    (out/'generated/SOURCE_SNAPSHOT.py').write_bytes(Path(__file__).read_bytes())
    fp=write_gz(out/'generated/FRESH_CONTROLS.json.gz',fresh)
    write_json(out/'INPUTS.json',data)
    audit=alias_audit(root,aa,out)
    receipt={'status':'PASS','check_rows':len(checks),'checks':checks,'fresh_exact_keys':4,
        'fresh_exact_fulltexts':4,'fresh_vectors':fp,'source':data['source'],
        'canonical_reads':0,'selected_fields_reads':0,'source_alias_comparisons':audit['comparisons'],
        'completed_readout_aliases':len(audit['completed_readout_aliases'])}
    write_json(out/'CONTROLS.json',receipt)
    print(json.dumps({k:v for k,v in receipt.items() if k!='checks'}))

def prefix_rows(records):
    if not isinstance(records,list):
        raise ValueError('source records must be array')
    expected={'itemdesc_mcguffin_'+str(i) for i in range(14)}
    found=set();rows={};empty=[];origins=[]
    for record in records:
        if record['key'] not in expected:
            raise ValueError('source key outside declared14')
        found.add(record['key'])
        origin={k:record[k] for k in ['id','key','record_zero_based','matching_declaration_number']}
        origins.append(origin)
        for variant in ['NFC_ORIGINAL','NFC_UPPERCASE_NFC']:
            val=record['case_variants'][variant]
            text=val['text']
            if not isinstance(text,str) or type(val['codepoints']) is not int or val['codepoints']!=len(text) or sha(text.encode())!=val['UTF8_sha256']:
                raise ValueError('source count/text hash mismatch')
            full={**origin,'variant':variant,'whole_field_length':len(text),'whole_field_UTF8_sha256':val['UTF8_sha256']}
            if not text:
                empty.append(full)
            for group,spec in GROUPS.items():
                word=text[:spec['cap']]
                rows.setdefault((group,word),{'group':group,'text':word,'cap':spec['cap'],'length':len(word),
                    'source_start':0,'canonical_start':16,'origins':[]})['origins'].append(full)
    unique=sorted(rows.values(),key=lambda r:(r['group'],r['text']))
    for i,row in enumerate(unique):
        row['id']=f'SAMPO-WORK-{i+1:03}'
    summary={'matched_declarations':len(records),'declarations':origins,'missing_keys':sorted(expected-found),
             'empty_variants':empty,'whole_variant_origins':len(records)*2,'prefix_origins':len(records)*4,
             'deduplicated_group_texts':len(unique),'old_G24_G20_independent_source_credit':0}
    return unique,summary

def gate(root,out):
    co=read_json(out/'CONTROLS.json');inp=read_json(out/'INPUTS.json')
    assert co['status']=='PASS' and co['fresh_exact_keys']==co['fresh_exact_fulltexts']==4
    assert pin(Path(__file__))==co['source']
    assert Path(__file__).read_bytes()==(out/'generated/SOURCE_SNAPSHOT.py').read_bytes()
    assert contexts(root)==inp['context']
    return inp

def prepare(root,out):
    inp=gate(root,out)
    if (out/'PREPARED.json').exists():
        raise ValueError('prepared already; use fresh --out')
    sourcepins={};records=None
    for rel,(size,digest) in SOURCE_PINS.items():
        data=read_pinned(root/rel,size,digest)
        sourcepins[rel]={'bytes':len(data),'sha256':sha(data)}
        obj=json.loads(gzip.decompress(data) if rel==SELECTED else data)
        if rel==SELECTED:
            records=obj
    cribs,summary=prefix_rows(records)
    counts=Counter()
    for a in alphabets(root):
        for row in cribs:
            p=a['characters'];text=row['text']
            state='INELIGIBLE' if set(text)-set(p) else 'SOURCE_REPEAT_PRECLUDED' if any(c==p[82] for c in text[1:]) else 'UNIDENTIFIED' if not text else 'ELIGIBLE'
            counts[state]+=1
    cp=write_gz(out/'generated/CRIB_ROWS.json.gz',cribs)
    prepared={'status':'PREPARED_BEFORE_CANONICAL','source':inp['source'],'source_inputs':sourcepins,
        'summary':summary,'nominal':30*len(cribs),'eligibility':dict(counts),'crib_rows':cp,
        'selected_fields_reads':1,'canonical_reads':0,'assumptions':ASSUMPTIONS}
    write_json(out/'PREPARED.json',prepared)
    print(json.dumps({'stage':'prepare','nominal':prepared['nominal'],'eligibility':dict(counts),
        'prefix_rows':len(cribs),'missing':summary['missing_keys'],'empty':len(summary['empty_variants']),'canonical_reads':0}))

def actual(root,out):
    begin=time.monotonic();inp=gate(root,out)
    prepared=read_json(out/'PREPARED.json');audit=read_json(out/'SOURCE_ALIASES.json')
    if (out/'ACTUAL_STARTED.json').exists():
        raise ValueError('ONE actual process already started; never rerun')
    assert pin(out/'generated/CRIB_ROWS.json.gz')=={k:prepared['crib_rows'][k] for k in ['bytes','sha256']}
    write_json(out/'ACTUAL_STARTED.json',{'status':'ACTUAL_STARTED_ONCE','source':inp['source']})
    data=read_pinned(root/CANONICAL,*CANON_PIN)
    records=json.loads(data)['messages']
    assert set(records)==set(IDS)
    wires={i:records[i]['values'] for i in IDS}
    assert [len(wires[i]) for i in IDS]==LENGTHS
    assert all(type(c) is int and 0<=c<N for w in wires.values() for c in w)
    for spec in GROUPS.values():
        v=[wires[i][16:16+spec['cap']] for i in spec['ids']]
        assert all(x==v[0] for x in v)
    aa=alphabets(root);cribs=read_gz(out/'generated/CRIB_ROWS.json.gz')
    trials=[];counts=Counter();keys={};known=post=0
    for a in aa:
        p=a['characters']
        for row in cribs:
            labels=wires[GROUPS[row['group']]['ids'][0]][16:16+row['length']]
            result={'status':'UNKNOWN_CAP','theta':None} if time.monotonic()-begin>3600 else crib_check(p,row['text'],labels)
            counts[result['status']]+=1;known+=result.get('known_constraints',0);post+=result.get('after_identification',0)
            trial={'id':a['id']+':'+row['id'],'P':a['id'],'P_characters':p,'P_UTF8_sha256':a['UTF8_sha256'],
                   'crib':row,'frame':ASSUMPTIONS['frame'],**result}
            if result['status']=='CRIB_HIT':
                enc=encode(p,row['text'],result['theta'])
                assert all(enc==wires[i][16:16+row['length']] for i in GROUPS[row['group']]['ids'])
                keys.setdefault((a['id'],result['theta']),[]).append(trial['id'])
            trials.append(trial)
    conditional=[];skipped=[]
    aliasP={r['newP'] for r in audit['completed_readout_aliases']}
    for a in aa:
        p=a['characters'];b,q=book(p)
        for ident in IDS:
            if a['id'] in aliasP:
                skipped.append({'P':a['id'],'message':ident,'exact_completed_alias':True})
                continue
            labels=wires[ident][16:]
            text=suffix(p,labels)
            assert encode(p,text,q[labels[0]])==labels[1:]
            conditional.append({'id':a['id']+':'+ident,'P':a['id'],'message':ident,
                'body_event0':None,'event0_status':'UNKNOWN_PRIMER','suffix':text,'suffix_length':len(text),
                'suffix_UTF8_sha256':sha(text.encode()),'canonical_start':17,
                'ordinary_suffix_reencryption':True,'initial_observed_label':labels[0],
                'metadata_opaque':wires[ident][:16],'header_plaintext_credit':0})
    complete=[]
    for (ident,theta),hits in sorted(keys.items()):
        p=next(a['characters'] for a in aa if a['id']==ident)
        for mid in IDS:
            text=decode(p,wires[mid][16:],theta)
            assert encode(p,text,theta)==wires[mid][16:]
            complete.append({'id':ident+':theta'+str(theta)+':'+mid,'P':ident,'theta':theta,'message':mid,
                'text':text,'UTF8_sha256':sha(text.encode()),'length':len(text),'crib_trials':hits,
                'ordinary_full_BODY_reencryption':True,'metadata_opaque':wires[mid][:16],
                'header_plaintext_credit':0,'full_message_plaintext_credit':0})
    assert len(trials)==prepared['nominal']==sum(counts.values())
    accounting={'nominal':len(trials),'disjoint':dict(counts),'new_checked_tuples':counts['CONTRADICTION']+counts['CRIB_HIT'],
        'new_known_constraints':known,'new_after_identification_constraints':post,
        'source_repeat_preclusions_zero_Eye_credit':counts['SOURCE_REPEAT_PRECLUDED'],
        'historical_negative_reuses':0,'whole_trial_aliases':0,'complete_crib_hits':counts['CRIB_HIT'],
        'complete_keys':len(keys),'key_origin_aliases':sum(max(0,len(v)-1) for v in keys.values()),
        'unknown':counts['UNKNOWN_CAP']+counts['UNIDENTIFIED'],'conditional_alias_skips':len(skipped)}
    tp=write_gz(out/'generated/TRIAL_ROWS.json.gz',trials)
    bp=write_gz(out/'generated/CONDITIONAL_BODIES.json.gz',conditional)
    hp=write_gz(out/'generated/COMPLETE_BODY_HITS.json.gz',complete)
    write_json(out/'ACCOUNTING.json',accounting)
    result={'status':'READING_PENDING','accounting':accounting,'source':inp['source'],'source_unchanged':True,
        'canonical_reads':1,'canonical_pin':{'bytes':len(data),'sha256':sha(data)},'seconds':time.monotonic()-begin,
        'generated_conditional_bodies':len(conditional),'ordinary_suffix_reencrypted':len(conditional),
        'suffix_characters':sum(b['suffix_length'] for b in conditional),'unknown_event0_slots':len(conditional),
        'displayed_conditional_bodies':0,'actually_read_conditional_bodies':0,'unread_conditional_bodies':len(conditional),
        'complete_body_outputs':len(complete),'ordinary_full_BODY_checks':len(complete),'actually_read_complete_bodies':0,
        'coherent_uncribbed':None,'header_plaintext_credit':0,'full_message_plaintext_credit':0,
        'conditional_alias_skips':skipped,'trials':tp,'conditional_bodies':bp,'complete_hits':hp,'assumptions':ASSUMPTIONS}
    write_json(out/'RESULT.json',result)
    reading={'status':'READING_PENDING','conditional':[],'complete':[],'isolated_word_credit':0,
        'generated_conditional':len(conditional),'ordinary_suffix_reencrypted':len(conditional),'actually_read':0,'coherent_ids':[]}
    write_json(out/'READING.json',reading)
    write_json(out/'generated/DISPLAY_LOG.json',{'batches':[]})
    lines=['# Exact Work cyclic83 tuples','','No affine-family novelty or old-negative reuse credit. Generated TRIAL_ROWS retain full alphabets/keys/crib origins/witnesses.','',
       '| P | New checked | Contradictions | Hits | Unsupported | Source repeat | Unknown |','| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for a in aa:
        c=Counter(t['status'] for t in trials if t['P']==a['id'])
        lines.append(f"| {a['id']} | {c['CONTRADICTION']+c['CRIB_HIT']} | {c['CONTRADICTION']} | {c['CRIB_HIT']} | {c['INELIGIBLE']} | {c['SOURCE_REPEAT_PRECLUDED']} | {c['UNIDENTIFIED']+c['UNKNOWN_CAP']} |")
    (out/'KEY_TRIAL_ROWS.md').write_bytes(('\n'.join(lines)+'\n').encode())
    fresh_commands(root,out)
    print(json.dumps({'stage':'actual','accounting':accounting,'conditional_bodies':len(conditional),
        'suffix_characters':result['suffix_characters'],'complete_body_outputs':len(complete),'source':inp['source']}))

def selected_output(out,kind,start,stop):
    if not 1<=start<=stop<=30:
        raise ValueError('display P range outside catalog')
    name='CONDITIONAL_BODIES.json.gz' if kind=='conditional' else 'COMPLETE_BODY_HITS.json.gz'
    return [r for r in read_gz(out/'generated'/name) if start<=int(r['P'][-3:])<=stop]

def show(root,out,kind,start,stop):
    gate(root,out)
    rows=selected_output(out,kind,start,stop)
    bindings=[]
    for row in rows:
        text=row['suffix'] if kind=='conditional' else row['text']
        digest=row['suffix_UTF8_sha256'] if kind=='conditional' else row['UTF8_sha256']
        assert sha(text.encode())==digest
        bindings.append({'id':row['id'],'UTF8_sha256':digest,'characters':len(text)})
        print(row['id']+' | '+digest+' | '+('event0=UNKNOWN | ' if kind=='conditional' else 'FULL_BODY | ')+text)
    log=read_json(out/'generated/DISPLAY_LOG.json')
    log['batches'].append({'kind':kind,'P_start':start,'P_stop':stop,'ids':bindings,
        'encoding':'UTF-8','emitted_records':len(rows),'scientific_rerun':False})
    write_json(out/'generated/DISPLAY_LOG.json',log)
    print(json.dumps({'display_batch':kind,'P_start':start,'P_stop':stop,'records':len(rows),
        'suffix_or_body_characters':sum(r['characters'] for r in bindings)}))

def mark_read(root,out,kind,start,stop,judgment):
    gate(root,out)
    rows=selected_output(out,kind,start,stop)
    log=read_json(out/'generated/DISPLAY_LOG.json')
    displayed={b['id']:b for batch in log['batches'] if batch['kind']==kind for b in batch['ids']}
    reading=read_json(out/'READING.json')
    prior={r['id']:r for r in reading[kind]}
    for row in rows:
        digest=row['suffix_UTF8_sha256'] if kind=='conditional' else row['UTF8_sha256']
        assert row['id'] in displayed and displayed[row['id']]['UTF8_sha256']==digest
        prior[row['id']]={**displayed[row['id']],'generated':True,'ordinary_reencrypted':True,
            'displayed_UTF8':True,'actually_read':True,'judgment':judgment,
            'event0_status':'UNKNOWN_PRIMER' if kind=='conditional' else 'COMPLETE_BODY',
            'isolated_word_credit':0,'header_plaintext_credit':0}
    reading[kind]=list(prior.values())
    reading['actually_read']=len(reading['conditional'])
    reading['coherent_ids']=[r['id'] for k in ['conditional','complete'] for r in reading[k] if r['judgment']=='COHERENT_NEEDS_HANDOFF']
    write_json(out/'READING.json',reading)
    print(json.dumps({'marked_actual_read':len(rows),'kind':kind,'P_start':start,'P_stop':stop,
        'conditional_read_total':len(reading['conditional']),'complete_read_total':len(reading['complete']),
        'judgment':judgment,'scientific_rerun':False}))

COMPACT=['INPUTS.json','CONTROLS.json','SOURCE_ALIASES.json','PREPARED.json','ACTUAL_STARTED.json',
         'ACCOUNTING.json','RESULT.json','READING.json','KEY_TRIAL_ROWS.md','FRESH_REGEN.md']
BULK=['SOURCE_SNAPSHOT.py','FRESH_CONTROLS.json.gz','BOOKS_AND_MAPS.json.gz','SOURCE_ALIAS_ROWS.json.gz',
      'CRIB_ROWS.json.gz','TRIAL_ROWS.json.gz','CONDITIONAL_BODIES.json.gz','COMPLETE_BODY_HITS.json.gz','DISPLAY_LOG.json']

def fresh_commands(root,out):
    text='''# Fresh scientific reproduction

Use an absent fresh --out directory. Never rerun the pinned actual process.
Python3 standard library only; no random seed, old code execution or source fetch.
The one literal Work book/step and fixed source-prefix rules are held.

```powershell
python -X utf8 scripts/tier1_sampo_work_cyclic83.py --stage controls --root '{root}' --out '{fresh}'
python -X utf8 scripts/tier1_sampo_work_cyclic83.py --stage prepare --root '{root}' --out '{fresh}'
python -X utf8 scripts/tier1_sampo_work_cyclic83.py --stage actual --root '{root}' --out '{fresh}'
```

Then display small untruncated UTF-8 ranges (P1..3,4..6,...28..30):

```powershell
python -X utf8 scripts/tier1_sampo_work_cyclic83.py --stage show --kind conditional --p-start 1 --p-stop 3 --root '{root}' --out '{fresh}'
```

Actually read every displayed ID and bind its hash in a read receipt. Only after
that human/agent reading, use --stage mark-read with the same range and
--judgment NO_COHERENT or COHERENT_NEEDS_HANDOFF. No score selects readouts.
Complete hits also require --kind complete display/read; ordinary fullBODY
reencryption precedes it. Never credit event0 UNKNOWN as plaintext. Metadata
passthrough gives no header or full-message plaintext recovery.

After complete reading, --stage finalize emits final counts and raw manifest.
--stage verify checks compact/raw hashes without rerunning the science.
All source/registry inputs are immutable references in INPUTS/PREPARED, not
duplicated source packets. Generated bulk remains ignored. Full-map overlap
computations carry0 Eye/hypothesis credit; no affine-family novelty claim.
'''.format(root=str(root).replace('\\','/'),fresh=str(out).replace('\\','/')+'_FRESH')
    (out/'FRESH_REGEN.md').write_bytes(text.encode())

def manifest(out):
    compact={name:pin(out/name) for name in COMPACT}
    generated={}
    for name in BULK:
        data=(out/'generated'/name).read_bytes()
        entry={'bytes':len(data),'sha256':sha(data)}
        if name.endswith('.gz'):
            raw=gzip.decompress(data)
            entry.update({'raw_bytes':len(raw),'raw_sha256':sha(raw)})
        generated['generated/'+name]=entry
    write_json(out/'MANIFEST.json',{'schema':'raw_manifest_v1','source':pin(Path(__file__)),
        'compact':compact,'generated':generated,'compact_count_including_manifest':len(COMPACT)+1,
        'manifest_self_pin':'excluded; counts include MANIFEST; root import receipt can pin it',
        'fresh_commands':'FRESH_REGEN.md','actual_processes':1,'scientific_reruns':0})

def finalize(root,out):
    gate(root,out)
    result=read_json(out/'RESULT.json');reading=read_json(out/'READING.json')
    log=read_json(out/'generated/DISPLAY_LOG.json')
    displayed={k:{b['id']:b for batch in log['batches'] if batch['kind']==k for b in batch['ids']} for k in ['conditional','complete']}
    bodies=read_gz(out/'generated/CONDITIONAL_BODIES.json.gz');hits=read_gz(out/'generated/COMPLETE_BODY_HITS.json.gz')
    for kind,rows in [('conditional',bodies),('complete',hits)]:
        read={r['id']:r for r in reading[kind]}
        assert set(read)=={r['id'] for r in rows}
        for row in rows:
            digest=row['suffix_UTF8_sha256'] if kind=='conditional' else row['UTF8_sha256']
            assert read[row['id']]['UTF8_sha256']==digest==displayed[kind][row['id']]['UTF8_sha256']
    result.update({'status':'SIGNAL_NEEDS_HANDOFF' if reading['coherent_ids'] else 'UNCLEAR' if result['accounting']['unknown'] else 'NOTHING',
        'displayed_conditional_bodies':len(displayed['conditional']),'actually_read_conditional_bodies':len(reading['conditional']),
        'unread_conditional_bodies':0,'actually_read_complete_bodies':len(reading['complete']),
        'coherent_uncribbed':len(reading['coherent_ids']),'reading_credit_characters':sum(r['characters'] for r in reading['conditional']),
        'reading_policy':'IDs actually read after untruncated UTF8 display; first body event remains UNKNOWN in conditional outputs'})
    reading['status']='ALL_ACTUALLY_READ';reading['unread_ids']=[]
    write_json(out/'READING.json',reading);write_json(out/'RESULT.json',result)
    manifest(out)
    print(json.dumps({'stage':'finalize','status':result['status'],'accounting':result['accounting'],
        'generated':result['generated_conditional_bodies'],'reencrypted':result['ordinary_suffix_reencrypted'],
        'displayed':result['displayed_conditional_bodies'],'actually_read':result['actually_read_conditional_bodies'],
        'coherent':result['coherent_uncribbed'],'source_unchanged':True}))

def verify(out):
    m=read_json(out/'MANIFEST.json')
    assert m['source']==pin(Path(__file__))
    assert Path(__file__).read_bytes()==(out/'generated/SOURCE_SNAPSHOT.py').read_bytes()
    for name,entry in {**m['compact'],**m['generated']}.items():
        data=(out/name).read_bytes()
        assert len(data)==entry['bytes'] and sha(data)==entry['sha256']
        if 'raw_sha256' in entry:
            raw=gzip.decompress(data)
            assert len(raw)==entry['raw_bytes'] and sha(raw)==entry['raw_sha256']
    compact=sum(e['bytes'] for e in m['compact'].values())+(out/'MANIFEST.json').stat().st_size
    print(json.dumps({'status':'MANIFEST_VERIFIED_WITHOUT_RERUN','source':m['source'],
        'source_LF':b'\r' not in Path(__file__).read_bytes(),'source_ASCII':Path(__file__).read_bytes().isascii(),
        'compact_count_including_manifest':len(m['compact'])+1,'compact_bytes_including_manifest':compact,
        'source_plus_compact_bytes':compact+m['source']['bytes'],'generated_count':len(m['generated']),
        'generated_stored_bytes':sum(e['bytes'] for e in m['generated'].values()),
        'manifest':pin(out/'MANIFEST.json'),'result':pin(out/'RESULT.json'),'scientific_reruns':0}))

def main():
    par=argparse.ArgumentParser()
    par.add_argument('--stage',required=True,choices=['controls','prepare','actual','show','mark-read','finalize','verify'])
    par.add_argument('--root',required=True,type=Path);par.add_argument('--out',required=True,type=Path)
    par.add_argument('--kind',choices=['conditional','complete'],default='conditional')
    par.add_argument('--p-start',type=int,default=1);par.add_argument('--p-stop',type=int,default=3)
    par.add_argument('--judgment',choices=['NO_COHERENT','COHERENT_NEEDS_HANDOFF'])
    args=par.parse_args()
    if args.stage=='controls':
        if args.out.exists():
            raise ValueError('controls requires absent fresh --out')
        args.out.mkdir(parents=True);(args.out/'generated').mkdir()
        controls(args.root,args.out)
    elif args.stage=='prepare':prepare(args.root,args.out)
    elif args.stage=='actual':actual(args.root,args.out)
    elif args.stage=='show':show(args.root,args.out,args.kind,args.p_start,args.p_stop)
    elif args.stage=='mark-read':
        if args.judgment is None:raise ValueError('actual manual reading judgment required')
        mark_read(args.root,args.out,args.kind,args.p_start,args.p_stop,args.judgment)
    elif args.stage=='finalize':finalize(args.root,args.out)
    else:verify(args.out)
if __name__=='__main__':main()
