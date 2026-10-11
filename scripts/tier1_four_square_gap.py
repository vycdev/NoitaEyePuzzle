"""One supplied LUMIKKI four-square-style2x41/nonzero83 gap trial.
Experimental adaptation, no historical/Noita attribution, scorer, null or fitting.
"""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
from string import ascii_letters, digits
import unicodedata

DATE='2026-10-11'
P_SOURCE='scripts/tier1_hutton_gap.py'
P_SOURCE_SHA='e25a8f4120c8ef7ba3f6c9a260dd4f7e7b63fcb36e8bb5d8a1ff14d35fb7e63e'
EYE='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
OLD_DIR='results/tier1_keyword_rectangle_pairs_20261010/'
OLD_SOURCE='scripts/tier1_keyword_rectangle_pairs.py'
KEY='LUMIKKI'
UNKNOWN='[UNKNOWN]'
READS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',P_SOURCE,
       OLD_DIR+'INPUTS.json',OLD_DIR+'RESULT.json',OLD_DIR+'KEY_TRIAL_ROWS.md']
METHOD={'literal_key':KEY,'independent_supplied_keywords':1,'rules':1,'dimensions':[2,41],
        'P':'Fixed Unicode-sorted complete82, from selected pinned Hutton P assignment only.',
        'A':'Unique NFC-uppercase LUMIKKI characters then unused P characters; same A for both output rectangles.',
        'pair':'P coordinates(r1,s1),(r2,s2) emit A[41*r1+s2],A[41*r2+s1] unconditionally; q=P.index(emitted).',
        'inverse':'P[q] located in A supplies(r1,s2),(r2,s1); uncross to original P indices.',
        'singleton':'Final odd p emits A[P.index(p)] and inverse uses A.index(emitted) into P; no filler/deletion.',
        'carrier':'Canonical identity labels0..82; successor=(previous+1+q)%83. No keyword83 coordinate permutation.',
        'framing':'c0 metadata; pair phase starts c1/event0.15 decoded header slots. Body starts plaintextslot15/c16, carries crossing pair.',
        'unknown':'Zero gap invalidates its entire fixed pair. Final singleton invalid if gap0. Later pairs independently resume using observed previous cipher; retain every slot.',
        'ordinary_body':'Reparse BODY and crossing last header character at plaintextslot14; transform that partial pair plus body, drop first already emitted q, carry observed c15.',
        'wire_validation':'Explicit numeric gap replay distinct from ordinary rendered-character re-encryption.',
        'success':'Sustained coherent FI/EN plus ordinary full/context-body re-encryption; printability/roundtrip alone insufficient.',
        'limits':'One experimental rule/word; no Noita/historical attribution, empirical flatness/mod101 or universal actual-isomorph claim. Aligned plainblocks admit IV translations.',
        'nulls':0,'p_value':None,'all_nine_already_exposed':True}


def load(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def save(p,x):
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


def pin(p,rel=None):
    b=p.read_bytes(); return {'path':rel or str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),
                             'canonical_LF_sha256':hashlib.sha256(b.replace(b'\r\n',b'\n')).hexdigest()}


def get_inventory(root):
    b=(root/P_SOURCE).read_bytes(); assert hashlib.sha256(b).hexdigest()==P_SOURCE_SHA
    tree=ast.parse(b.decode('utf-8-sig'))
    node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='P' for t in n.targets))
    ns={'ascii_letters':ascii_letters,'digits':digits}
    exec(compile(ast.Module(body=[node],type_ignores=[]),P_SOURCE+':P-only','exec'),ns)
    P=ns['P']; assert len(P)==len(set(P))==82 and P==''.join(sorted(P))
    expected=''.join(sorted(' '+ascii_letters+digits+'\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6'+ '.,:;!?\'-"()/='))
    assert P==expected
    return P,hashlib.sha256(ast.dump(node,include_attributes=False).encode()).hexdigest()


def book(P):
    K=unicodedata.normalize('NFC',KEY.upper())
    A=''.join(dict.fromkeys(K+P)); assert len(A)==82 and set(A)==set(P)
    return A


def pair_forward(x,y,P,A):
    r1,s1=divmod(x,41); r2,s2=divmod(y,41)
    return P.index(A[41*r1+s2]),P.index(A[41*r2+s1])


def pair_inverse(x,y,P,A):
    r1,s2=divmod(A.index(P[x]),41); r2,s1=divmod(A.index(P[y]),41)
    return 41*r1+s1,41*r2+s2


def pair_oracle(x,y,P,A,inverse=False):
    src=A if inverse else P; dst=P if inverse else A
    g=[list(src[:41]),list(src[41:])]; h=[list(dst[:41]),list(dst[41:])]
    e1=P[x]; e2=P[y]
    r1,s1=next((r,row.index(e1)) for r,row in enumerate(g) if e1 in row)
    r2,s2=next((r,row.index(e2)) for r,row in enumerate(g) if e2 in row)
    return P.index(h[r1][s2]),P.index(h[r2][s1])


def inner(values,P,A,inverse=False):
    out=[]; n=len(values)
    for j in range(0,n-1,2):
        x,y=values[j:j+2]
        if x is None or y is None:out.extend([None,None])
        else:out.extend(pair_inverse(x,y,P,A) if inverse else pair_forward(x,y,P,A))
    if n%2:
        x=values[-1]
        out.append(None if x is None else A.index(P[x]) if inverse else P.index(A[x]))
    return out


def gaps(cipher):
    return [None if (b-a)%83==0 else (b-a)%83-1 for a,b in zip(cipher,cipher[1:])]


def wire(q,seed):
    assert all(v is not None and 0<=v<82 for v in q)
    out=[seed]
    for v in q:out.append((out[-1]+1+v)%83)
    return out


def encode(values,P,A,seed):
    return wire(inner(values,P,A),seed)


def decode(cipher,P,A):
    return inner(gaps(cipher),P,A,True)


def body_encode(body,last_header_plain,P,A,previous_c15):
    if not body:return []
    assert last_header_plain is not None and all(x is not None for x in body)
    q=inner([last_header_plain]+body,P,A)
    return wire(q[1:],previous_c15)[1:]


def body_inverse(body_cipher,previous_c15,incoming_header_q,P,A):
    if not body_cipher:return []
    return inner([incoming_header_q]+gaps([previous_c15]+body_cipher),P,A,True)[1:]


def render(values,P):
    return ''.join(UNKNOWN if x is None else P[x] for x in values)


def parse(text,P):
    assert UNKNOWN not in text
    return [P.index(ch) for ch in text]


def fixtures(P,A):
    seen=set(); pairs=0
    for x in range(82):
        for y in range(82):
            z=pair_forward(x,y,P,A); seen.add(z)
            assert z==pair_oracle(x,y,P,A)
            assert pair_inverse(*z,P,A)==(x,y)==pair_oracle(*z,P,A,True)
            pairs+=1
    assert len(seen)==82**2
    for x in range(82):
        q=inner([x],P,A); assert inner(q,P,A,True)==[x]
    manual=encode(parse('QW',P),P,A,0); assert manual==[0,1,0] and decode(manual,P,A)==parse('QW',P)
    texts=['THIS IS A KNOWN KEY. Keep CASE, marks and spaces!',
           'Vaka vanha V\u00e4in\u00e4m\u00f6inen: Sampo, Noita.',
           'ODD','EVEN',' ',P,P[:-1],'']
    full=carry=translations=0
    for text in texts:
        values=parse(text,P)
        q=inner(values,P,A); base=wire(q,0)
        for iv in range(83):
            c=encode(values,P,A,iv)
            assert c==[(v+iv)%83 for v in base]
            assert decode(c,P,A)==values
            assert encode(parse(render(decode(c,P,A),P),P),P,A,iv)==c
            assert all(a!=b for a,b in zip(c,c[1:])); translations+=1; full+=1
        header=[(7*j+3)%82 for j in range(15)]; allp=header+values
        c=encode(allp,P,A,9); found=decode(c,P,A)
        assert found==allp
        assert body_encode(parse(render(found[15:],P),P),found[14],P,A,c[15])==c[16:]
        hq=gaps(c)[14]
        assert body_inverse(c[16:],c[15],hq,P,A)==values
        carry+=1
    # Each supported distance is nonzero for all83 possible previous labels.
    nonrepeat=0
    for prev in range(83):
        for q in range(82):
            assert (prev+1+q)%83!=prev;nonrepeat+=1
    # Bijection permits all-zero q tape and its83-label circle; no fitted Eye path.
    values=inner([0]*83,P,A,True); c=encode(values,P,A,0)
    assert len(set(c))==83 and c==[i%83 for i in range(84)]
    # Zero q invalidates its whole pair, but later fixed pairs resynchronize.
    valid=encode([4,9,20,31,45],P,A,0)
    for j in [1,2,3,4,5]:
        damaged=valid[:];damaged[j]=damaged[j-1]
        qs=gaps(damaged); found=decode(damaged,P,A)
        first=(j-1)//2*2
        assert found[first] is None
        if first+1<len(found):assert found[first+1] is None
        # The edge after altered cipher is affected too; pair policy follows actual gap tape.
        for pair_start in range(0,len(found)-1,2):
            if any(q is None for q in qs[pair_start:pair_start+2]):assert found[pair_start:pair_start+2]==[None,None]
            else:assert found[pair_start:pair_start+2]==list(pair_inverse(*qs[pair_start:pair_start+2],P,A))
        if j<=2:assert found[4:]==[45]
    assert decode([0,0],P,A)==[None]
    assert encode([],P,A,0)==[0] and decode([0],P,A)==[]
    return {'status':'PASS','before_Eye':True,'exhaustive_pair_inverse_oracles':pairs,'distinct_pair_outputs':len(seen),
            'singleton_bijections':82,'manual_QW_IV0':manual,'known_FI_EN_odd_even_space_inventory_empty_full_checks':full,
            'all83_IV_translation_checks':translations,'crossing_header_ordinary_body_and_inverse_checks':carry,
            'nonrepeat_transition_checks':nonrepeat,'all83_reach':True,'invalid_wholepair_and_resynchronization':True,
            'known_key_controls_not_recovery':True}


def prepare(root,out):
    assert not (out/'INPUTS.json').exists(),'Use fresh output folder.'
    out.mkdir(parents=True,exist_ok=True);g=out/'generated';g.mkdir(exist_ok=True)
    P,guard=get_inventory(root); A=book(P)
    reads=READS[:]
    if (root/OLD_SOURCE).exists():reads.append(OLD_SOURCE)
    pins={rel:pin(root/rel,rel) for rel in reads}
    old=load(root/(OLD_DIR+'RESULT.json'))
    assert 'rectang' in old['hypothesis'].lower() and old['candidate_keys']==8
    checks=fixtures(P,A)
    config={'key':KEY,'normalized':KEY,'P':P,'A':A,'label_order':'identity0..82','pair_start_event':0,'body_event':15}
    config['tuple_sha256']=hashlib.sha256(json.dumps(config,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
    save(g/'CONFIG.json',config);save(g/'FIXTURES.json',checks)
    (g/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    (g/'PINNED_P_SOURCE.py').write_bytes((root/P_SOURCE).read_bytes())
    source=pin(Path(__file__),'scripts/tier1_four_square_gap.py')
    inp={'date':DATE,'tier':1,'owned_paths':['scripts/tier1_four_square_gap.py','results/tier1_four_square_gap_20261011/**'],
         'exact_read_allowlist':reads+[EYE+' only after fixtures'],'input_manifest':pins,
         'inventory_guarded_execution':'Only P AST assignment compiled with standard ascii_letters/digits; no source imports/mains.',
         'P_assignment_AST_sha256':guard,'method':METHOD,'fixtures':checks,'config':config,
         'duplicate_preflight':{'exact_prior_execution':False,'ledger':'Current exact row queued0 executions before preparation.',
            'prior_scope':'Old conditional Playfair-style pair shifts same row/column, crossed other pairs; keyword83 outer labels; odd singleton identity.',
            'difference':'Unconditional separate P/A rectangles, canonicalidentity83 gaps, keyed unary singleton. No historical novelty claim.'},
         'execution_source':source,'source_pinned_before_Eye':True,'dependencies':'Python3 standard library only','seeds':[],
         'not_blinded':True,'regeneration':'See SCOPE_REGEN.md; prepare/run/read/mark/finalize.'}
    save(out/'INPUTS.json',inp)
    print(json.dumps({'prepared_models':1,'fixtures':checks,'source':source}))


def run(root,out):
    inp=load(out/'INPUTS.json'); g=out/'generated'
    assert not (g/'TRANSCRIPTS.json').exists(),'One actual run.'
    assert pin(Path(__file__))['sha256']==inp['execution_source']['sha256']
    assert Path(__file__).read_bytes()==(g/'EXECUTED_SOURCE.py').read_bytes()
    assert load(g/'FIXTURES.json')['status']=='PASS'
    assert pin(root/P_SOURCE)['sha256']==P_SOURCE_SHA
    cfg=load(g/'CONFIG.json'); P=cfg['P']; A=cfg['A']
    # First actual Eye input access, after supplied-key controls.
    ep=root/EYE; receipt=pin(ep,EYE);assert receipt['sha256']==EYE_SHA and receipt['bytes']==834847
    messages=load(ep)['messages'];assert len(messages)==9
    inp['Eye_input']=receipt;save(out/'INPUTS.json',inp)
    records=[];totals=Counter()
    for name,m in messages.items():
        cipher=m['values'];assert len(cipher)>=16 and all(0<=c<83 for c in cipher)
        q=gaps(cipher); values=decode(cipher,P,A);header=values[:15];body=values[15:]
        fulltext=render(values,P); bt=render(body,P)
        full=None if any(x is None for x in values) else encode(parse(fulltext,P),P,A,cipher[0])==cipher
        context=None if not body or values[14] is None else values[14]
        bodycheck=None if any(x is None for x in body) or (body and context is None) else body_encode(parse(bt,P),context,P,A,cipher[15])==cipher[16:]
        assert full is not False and bodycheck is not False
        assert body_inverse(cipher[16:],cipher[15],q[14],P,A)==body
        d=[(b-a)%83 for a,b in zip(cipher,cipher[1:])]
        tape=[cipher[0]]
        for z in d:tape.append((tape[-1]+z)%83)
        assert tape==cipher
        rec={'message':name,'metadata_c0':cipher[0],'FULL':fulltext,'HEADER15':render(header,P),'BODY':bt,
             'full_slots':len(values),'header_slots':15,'body_slots':len(body),'odd_final_singleton':len(values)%2==1,
             'invalid_gap_cipher_positions':[j+1 for j,v in enumerate(q) if v is None],
             'UNKNOWN_plaintext_slots':[j for j,v in enumerate(values) if v is None],
             'crossing_header_plaintext14':None if values[14] is None else P[values[14]],
             'ordinary_full_reencrypt':full,'ordinary_context_body_reencrypt':bodycheck,
             'context_body_inverse_matches':True,'numeric_gap_wire_replay':True}
        assert rec['HEADER15']+rec['BODY']==rec['FULL'];records.append(rec)
        totals.update({'outputs':1,'full_slots':len(values),'header_slots':15,'body_slots':len(body),
            'UNKNOWN_slots':sum(v is None for v in values),'UNKNOWN_body_slots':sum(v is None for v in body),
            'invalid_gaps':sum(v is None for v in q),'odd_singletons':len(values)%2,
            'ordinary_full_checks':full is True,'ordinary_context_body_checks':bodycheck is True,
            'context_body_inverse_checks':1,'numeric_wire_checks':1})
    save(g/'TRANSCRIPTS.json',records);save(g/'INSPECTION.json',{'read_messages':[],'coherent_passages':0})
    result={'date':DATE,'tier':1,'status':'UNCLEAR - inspection pending','family':'Four-square-style2x41/gap83','key':KEY,
            'candidate_keys':1,'distinct_models':1,'new_literal_pairs':1,'rules':1,'aliases':0,'capacity_skips':0,
            'counts':dict(totals),'method':METHOD,'fixtures':inp['fixtures'],'execution_source':inp['execution_source'],
            'source_edits_after_Eye':False,'Eye_input':receipt,'nulls':0,'p_value':None}
    save(out/'RESULT.json',result);print(json.dumps({'executed_pairs':1,'counts':dict(totals)}))


def read(out):
    records=load(out/'generated/TRANSCRIPTS.json');assert len(records)==9
    for rec in records:
        print('\n'+rec['message']+' HEADER15|BODY = exact FULL:')
        print(rec['HEADER15']+'|'+rec['BODY'])
        print('UNKNOWN plaintext slots',rec['UNKNOWN_plaintext_slots'],'invalid gaps',rec['invalid_gap_cipher_positions'],
              'ordinary full/context-body',rec['ordinary_full_reencrypt'],rec['ordinary_context_body_reencrypt'])
    print('END ALL9 FULL/HEADER15/BODY OUTPUTS')


def mark(out):
    ins=load(out/'generated/INSPECTION.json');assert not ins['read_messages']
    records=load(out/'generated/TRANSCRIPTS.json')
    ins['read_messages']=[r['message'] for r in records]
    ins['assessment']='All9 FULL/header15/carried-BODY strings actually read verbatim preserving case/punctuation/space/UNKNOWN;0 sustained coherent FI/EN.'
    save(out/'generated/INSPECTION.json',ins)


def finalize(out):
    r=load(out/'RESULT.json');ins=load(out/'generated/INSPECTION.json')
    r.update({'status':'NOTHING - all9 outputs read;0 coherent FI/EN' if len(ins['read_messages'])==9 else 'UNCLEAR - outputs unread',
              'read_full_outputs':len(ins['read_messages']),'read_header15_outputs':len(ins['read_messages']),
              'read_body_outputs':len(ins['read_messages']),'coherent_passages':0,'read_messages':ins['read_messages'],
              'limit':'Negative only LUMIKKI/one exact rule; printability/roundtrip expected; not a family exclusion.'})
    r['generated_manifest']={'generated/'+n:pin(out/'generated'/n,'generated/'+n) for n in ['EXECUTED_SOURCE.py','PINNED_P_SOURCE.py','CONFIG.json','FIXTURES.json','TRANSCRIPTS.json','INSPECTION.json']}
    save(out/'RESULT.json',r)
    txt='# Four-square-style gap83 literal row\n\n|Literal key|Independent keys|Hypothesis/expected|Exact test/numbers|Tier1 result|\n|---|---:|---|---|---|\n'
    c=r['counts'];status='NOTHING: all9 full/header/body strings read;0 coherent FI/EN' if len(ins['read_messages'])==9 else 'UNCLEAR: unread'
    txt+=f"|LUMIKKI|1|Separate P/A rectangles reveal sustained coherent FI/EN|1 rule/9 outputs; {c['full_slots']} full/{c['body_slots']} body slots;{c['UNKNOWN_slots']} UNKNOWN;ordinary full/context-body {c['ordinary_full_checks']}/{c['ordinary_context_body_checks']}|{status}|\n"
    (out/'KEY_TRIAL_ROWS.md').write_text(txt,encoding='utf-8',newline='\n')
    print(json.dumps({'status':r['status'],'counts':c}))


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle'))
    ap.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1]/'results/tier1_four_square_gap_20261011')
    ap.add_argument('--stage',choices=['prepare','run','read','mark','finalize'],required=True)
    a=ap.parse_args();root=a.root.resolve();out=a.out.resolve()
    if a.stage=='prepare':prepare(root,out)
    elif a.stage=='run':run(root,out)
    elif a.stage=='read':read(out)
    elif a.stage=='mark':mark(out)
    else:finalize(out)


if __name__=='__main__':
    main()
