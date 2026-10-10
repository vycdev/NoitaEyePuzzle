"""Experimental keyword rectangular mixed-radix fractionation/nonzero83 channel.

This is not the historical Bifid rule. Eight original starter words only, one
construction per word, full phase from c1. A short final block keeps its actual
width. Body verification retains the WHOLE crossing block; it is not an
independent streaming body decoder. No sources, scores, nulls or key fitting.
"""
from __future__ import annotations
import argparse
import ast
import hashlib
import itertools
import json
import re
from pathlib import Path
import unicodedata

FAMILY='keyword-2x41-mixed-radix/nonzero83-channel'
CANONICAL=''.join(sorted(set(' ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789ÅÄÖåäö.,:;!?\'-"()/=')))
assert len(CANONICAL)==82 and len(set(CANONICAL))==82
EXPECTED=['LUMIKKI','KOLMISILMÄ','NOITA','SAMPO','KALEVALA','VÄINÄMÖINEN','ILMARINEN','LOUHI']
DOCS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json']
HELPER_PIN='67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
PACKET_KNOWN_PIN='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'


def sha(data):return hashlib.sha256(data).hexdigest()

def rec(path,rel=None):
    data=path.read_bytes()
    return dict(path=rel or str(path),bytes=len(data),sha256=sha(data))

def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def helpers(root):
    path=root/'scripts/tier1_keyword_autokey.py'
    assert sha(path.read_bytes())==HELPER_PIN
    tree=ast.parse(path.read_text(encoding='utf-8-sig'))
    funcs=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ('alphabet','invert','normalize')]
    assert {x.name for x in funcs}=={'alphabet','invert','normalize'} and all(not x.decorator_list for x in funcs)
    ns={'unicodedata':unicodedata}
    exec(compile(ast.Module(body=funcs,type_ignores=[]),str(path)+':guarded-three-functions','exec'),ns)
    return ns['alphabet'],ns['invert'],ns['normalize']


def starter_rows(path,normalize):
    # Read only through the first eight named objects; no later keys parsed.
    prefix=''
    with path.open(encoding='utf-8-sig') as f:
        while True:
            ch=f.read(1)
            if not ch:raise ValueError('Original root keys array absent')
            prefix+=ch
            if re.search(r'"keys"\s*:\s*\[\s*$',prefix[-30:]):break
        rows=[]
        decoder=json.JSONDecoder()
        for ordinal in range(8):
            buf=''
            while True:
                ch=f.read(1)
                if not ch:raise ValueError('Missing one of first8 starter rows')
                prefix+=ch
                if not buf and (ch.isspace() or ch==','):continue
                buf+=ch
                if ch!='}':continue
                try:row,end=decoder.raw_decode(buf)
                except json.JSONDecodeError:continue
                assert not buf[end:].strip()
                break
            assert row['normalized']==EXPECTED[ordinal]
            assert normalize(row['literal'])==row['normalized']
            assert any(x.get('kind')=='explicit_user_starter' and x.get('ordinal')==ordinal for x in row['origins'])
            rows.append({k:row[k] for k in ('id','literal','normalized','normalization_sha256')})
    return rows,dict(path='results/tier1_keyword_autokey_20261010/generated/KEYS.json',
                     known_whole_packet_sha256=PACKET_KNOWN_PIN,whole_packet_rehashed=False,
                     access='bounded original prefix through eighth object; no later keys parsed/used',
                     consumed_prefix_utf8_bytes=len(prefix.encode('utf-8')),consumed_prefix_sha256=sha(prefix.encode('utf-8')),
                     selected_rows_sha256=sha(json.dumps(rows,ensure_ascii=False,sort_keys=True).encode('utf-8')))


def mixed_plain_order(word):
    initial=list(dict.fromkeys(ch for ch in word if ch in CANONICAL))
    return ''.join(initial)+''.join(ch for ch in CANONICAL if ch not in initial)


def pack(digits,base):
    acc=0
    for x in digits:
        assert 0<=x<base
        acc=acc*base+x
    return acc


def unpack(value,base,n):
    assert 0<=value<base**n
    out=[0]*n
    for i in range(n-1,-1,-1):value,out[i]=divmod(value,base)
    assert value==0
    return out


def fractionate(block):
    n=len(block)
    A=pack([p//41 for p in block],2)
    B=pack([p%41 for p in block],41)
    return unpack(A*41**n+B,82,n)


def unfractionate(block):
    n=len(block)
    assert all(0<=q<82 for q in block)
    A,B=divmod(pack(block,82),41**n)
    rs,ss=unpack(A,2,n),unpack(B,41,n)
    return [41*r+s for r,s in zip(rs,ss,strict=True)]


def pack_blocks(plain,b):
    assert b>0
    q=[]
    for i in range(0,len(plain),b):q.extend(fractionate(plain[i:i+b]))
    return q


def inverse_blocks(q,b):
    plain=[]
    records=[]
    for i in range(0,len(q),b):
        chunk=q[i:i+b]
        invalid=any(x is None for x in chunk)
        plain.extend([None]*len(chunk) if invalid else unfractionate(chunk))
        records.append(dict(start=i,width=len(chunk),unknown=invalid,wire_digits=chunk))
    return plain,records


def channel(q,sigma,rank,seed):
    prev=seed
    wire=[]
    for x in q:
        step=0 if x is None else x+1
        prev=sigma[(rank[prev]+step)%83]
        wire.append(prev)
    return wire


def unchannel(wire,rank):
    q=[]
    for a,c in zip(wire,wire[1:]):
        step=(rank[c]-rank[a])%83
        q.append(None if step==0 else step-1)
    return q


def reconstruct(plain,records):
    # Invalid blocks retain original wire digits; this is numeric wire replay,
    # not a claimed UNKNOWN-to-plaintext encoding.
    q=[]
    for block in records:
        a,n=block['start'],block['width']
        q.extend(block['wire_digits'] if block['unknown'] else fractionate(plain[a:a+n]))
    return q


def render(indices,P):
    return ''.join('[UNKNOWN:block]' if x is None else P[x] for x in indices)


def oracle(block):
    # Independent string binary number and explicit positional41 arithmetic.
    n=len(block)
    if not n:return []
    bits=''.join('1' if p>=41 else '0' for p in block)
    A=int(bits,2)
    B=sum((p%41)*pow(41,n-1-i) for i,p in enumerate(block))
    T=A*pow(41,n)+B
    return [(T//pow(82,n-1-i))%82 for i in range(n)]


def fixtures(alphabet,invert):
    count=0
    for n in (1,2):
        for block in itertools.product(range(82),repeat=n):
            q=fractionate(list(block))
            assert q==oracle(block) and unfractionate(q)==list(block)
            count+=1
    assert fractionate([1,41])==[21,0]
    assert fractionate([])==[] and unfractionate([])==[]
    assert channel([0,81,None,0],list(range(83)),list(range(83)),0)==[1,0,0,1]
    assert unchannel([0,1,0,0,1],list(range(83)))==[0,81,None,0]
    synthetic=[]
    for word in EXPECTED:
        P=mixed_plain_order(word)
        sigma=alphabet(word,'numeric_mixed')
        rank=invert(sigma)
        b=len(word)
        for length in (0,1,b-1,b,b+1,2*b+3,39):
            plain=[(i*29+i*i+7)%82 for i in range(length)]
            q=pack_blocks(plain,b)
            for a in range(0,length,b):assert q[a:a+b]==oracle(plain[a:a+b])
            for seed in (sigma[0],sigma[17]):
                wire=[seed]+channel(q,sigma,rank,seed)
                decoded,records=inverse_blocks(unchannel(wire,rank),b)
                assert decoded==plain
                assert all(x!=y for x,y in zip(wire,wire[1:]))
                assert [seed]+channel(reconstruct(decoded,records),sigma,rank,seed)==wire
                synthetic.append((word,length,seed))
            if length>=16:
                a=(15//b)*b
                # Retain entire crossing block and its preceding ciphertext.
                body_q=pack_blocks(decoded[a:],b)
                extended=channel(body_q,sigma,rank,wire[a])
                assert extended[15-a:]==wire[16:]
        known='HEADER STATE123NOITA! KALEVALA ??? 123'
        plaintext=[P.index(ch) for ch in known]
        digit=pack_blocks(plaintext,b)
        known_wire=[sigma[9]]+channel(digit,sigma,rank,sigma[9])
        recovered,record=inverse_blocks(unchannel(known_wire,rank),b)
        assert recovered==plaintext and render(recovered,P)==known
        a=(15//b)*b
        assert channel(pack_blocks(recovered[a:],b),sigma,rank,known_wire[a])[15-a:]==known_wire[16:]
        # Independent rank oracle directly searches sigma and sums literal increments.
        for i,label in enumerate(known_wire[1:]):
            assert sigma.index(label)==(sigma.index(known_wire[0])+sum(x+1 for x in digit[:i+1]))%83
        # A fixed repeated q produces steps2, visiting every label in83 draws.
        qq=[1]*83
        wire=[sigma[0]]+channel(qq,sigma,rank,sigma[0])
        assert set(wire[1:])==set(range(83))
        pp,rr=inverse_blocks(qq,b)
        assert reconstruct(pp,rr)==qq
        other=[sigma[17]]+channel(qq,sigma,rank,sigma[17])
        assert all(y==sigma[(rank[x]+17)%83] for x,y in zip(wire,other))
    # Whole-block UNKNOWN accounting, including a crossing/header-side event.
    sigma=alphabet('LUMIKKI','numeric_mixed');rank=invert(sigma);b=7
    q=[(i*3)%82 for i in range(24)];q[14]=None
    wire=[sigma[2]]+channel(q,sigma,rank,sigma[2])
    pp,rr=inverse_blocks(unchannel(wire,rank),b)
    assert all(x is None for x in pp[14:21]) and sum(x is None for x in pp)==7
    assert len(pp)==24 and rr[-1]['width']==3
    assert [wire[0]]+channel(reconstruct(pp,rr),sigma,rank,wire[0])==wire
    a=(15//b)*b
    subrecords=[dict(x,start=x['start']-a) for x in rr if x['start']>=a]
    assert channel(reconstruct(pp[a:],subrecords),sigma,rank,wire[a])[15-a:]==wire[16:]
    return dict(status='PASS',before_eye_access=True,exhaustive_rectangular_blocks=count,
                independent_oracle='Binary string int and explicit positional41 arithmetic; compare every82^1+82^2 block.',
                supplied_key_roundtrip_cases=len(synthetic),fixed_vector=dict(plain=[1,41],q=[21,0]),
                checks=['total82^n rectangular bijection','empty/one/partial/multiple blocks','all8 supplied-word orders',
                        'both fixed synthetic seeds','literal supplied-key known plaintext','independent rank/identity channel vectors','no adjacent ordinary repeats','all83 labels reachable',
                        'fixed phase/P common-action conjugacy','cross-boundary whole-block-context body replay',
                        'non-divisor word lengths and short final block','whole invalid block retained UNKNOWN',
                        'q0 original numeric wire replay, not plaintext recovery'])


def manifest(out):
    names=['FIXTURES.json','STARTER_KEYS.json','CASE_COUNTS.json','TRANSCRIPTS.json','TRANSCRIPTS.txt']
    if (out/'generated/INSPECTION.json').exists():names.append('INSPECTION.json')
    return [rec(out/'generated'/n,'generated/'+n) for n in names if (out/'generated'/n).exists()]


def rows_md(out,result):
    lines=['# Keyword mixed-radix literal rows','',
           'One supplied word; one experimental rectangular rule. Readable text is required; complete82 validity is automatic.','',
           '| Family / literal keyword | Normalized | b | Distinct construction | Frames / valid | UNKNOWN slots | Full / body inspected | Status |',
           '| --- | --- | ---: | --- | --- | ---: | ---: | --- |']
    for r in result['rows']:
        lines.append('| mixed-radix / '+r['literal']+' | '+r['normalized']+' | '+str(r['block_length'])+' | '+
                     ('new' if r['reuses'] is None else 'reused '+r['reuses'])+' | '+str(r['message_frames'])+' / '+str(r['all_valid_frames'])+
                     ' | '+str(r['unknown_slots'])+' | '+str(r['inspected_full_outputs'])+' / '+str(r['inspected_bodies'])+' | '+r['status']+' |')
    lines+=['','c0 is observed seed metadata. Full phase starts with c1; plaintext body starts recovered slot15.',
            'Body replay retains crossing-block plaintext header context and the block-start ciphertext; it is not independent streaming.',
            'No block-size/phase/order menu or key fitting. Any q0 disqualifies its whole plaintext block and remains explicit.']
    (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


def finalize(out,expected):
    assert expected and sha((out/'generated/TRANSCRIPTS.txt').read_bytes())==expected
    result=json.loads((out/'RESULT.json').read_text(encoding='utf-8'))
    result.update(status='NOTHING',reason='All72 full outputs and their72 body suffixes read literally; no coherent substantial Finnish/English.',
                  inspected_bodies=72,inspected_full_outputs=72,coherent_passages=0)
    for row in result['rows']:row.update(status='NOTHING',inspected_bodies=9,inspected_full_outputs=9)
    write(out/'generated/CASE_COUNTS.json',result['rows'])
    inspection=dict(status='NOTHING',method='ALL8 literal key sets / ALL72 full outputs plus72 body suffixes read without scoring or selection; c0 seed metadata excluded.',
                    transcript=rec(out/'generated/TRANSCRIPTS.txt','generated/TRANSCRIPTS.txt'),
                    coherent_passages=0,unknown_case_punctuation='All slots retained; no word-boundary fitting.',
                    regeneration='Historical manual verdict restored only for exact inspected transcript SHA; not an automated classifier.')
    write(out/'generated/INSPECTION.json',inspection)
    inputs=json.loads((out/'INPUTS.json').read_text(encoding='utf-8'))
    inputs['generated_manifest']=manifest(out)
    inputs['regenerate']='python scripts/tier1_keyword_mixed_radix.py --root . --out results/tier1_keyword_mixed_radix_20261010 --readability-result NOTHING --expected-transcript-sha '+expected
    result.update(generated_manifest=inputs['generated_manifest'],inspection=inspection,regenerate=inputs['regenerate'])
    write(out/'INPUTS.json',inputs);write(out/'RESULT.json',result);rows_md(out,result)
    print(json.dumps(dict(status='NOTHING',bodies_read=72,coherent_passages=0)))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    ap.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1]/'results/tier1_keyword_mixed_radix_20261010')
    ap.add_argument('--prepare-only',action='store_true')
    ap.add_argument('--readability-result',choices=['NOTHING'])
    ap.add_argument('--expected-transcript-sha')
    ap.add_argument('--finalize-inspection',action='store_true')
    args=ap.parse_args();root=args.root.resolve();out=args.out.resolve()
    if args.finalize_inspection:
        finalize(out,args.expected_transcript_sha);return
    alphabet,invert,normalize=helpers(root)
    # These controls and exact declared starter preparation precede Eye access.
    proof=fixtures(alphabet,invert)
    write(out/'generated/FIXTURES.json',proof)
    keys,packet=starter_rows(root/'results/tier1_keyword_autokey_20261010/generated/KEYS.json',normalize)
    derived=[];known={}
    for key in keys:
        word=key['normalized'];P=mixed_plain_order(word);sigma=alphabet(word,'numeric_mixed');b=len(word)
        signature=(P,tuple(sigma),b)
        reuse=known.get(signature);known.setdefault(signature,key['id'])
        derived.append(dict(**key,plain_order=P,label_order=sigma,block_length=b,reuses=reuse,
                            construction_sha256=sha(json.dumps([P,sigma,b],ensure_ascii=False).encode('utf-8'))))
    write(out/'generated/STARTER_KEYS.json',derived)
    ledger=(root/'notes/IDEAS.md').read_text(encoding='utf-8-sig')
    dup=[dict(line=i,text=line) for i,line in enumerate(ledger.splitlines(),1)
         if any(s in line.lower() for s in ['mixed-radix','mixed radix','bifid','fractionation'])]
    inputs=dict(family=FAMILY,tier=1,date='2026-10-10',independent_keys=1,
                script=rec(Path(__file__).resolve(),'scripts/tier1_keyword_mixed_radix.py'),docs=[rec(root/x,x) for x in DOCS],
                input_allowlist=DOCS+['scripts/tier1_keyword_autokey.py','data/derived/messages.json','results/tier1_keyword_autokey_20261010/generated/KEYS.json'],
                guarded_helper=rec(root/'scripts/tier1_keyword_autokey.py','scripts/tier1_keyword_autokey.py'),
                guarded_functions=['alphabet','invert','normalize'],starter_packet=packet,
                canonical_inventory=CANONICAL,plain_order='deduplicate normalized keyword characters in inventory; append remaining Unicode-sorted complete82',
                label_order="alphabet(word,'numeric_mixed') only",block_length='len(normalized keyword)',
                exact_rule=dict(phase='t0=c1; first observed c0 seed metadata',
                                channel_inverse='d_t=(R(c[t+1])-R(c[t]))%83; q=d-1; d0 UNKNOWN',
                                fractionation='r=p//41, s=p%41; A=base2(r), B=base41(s); T=A*41**n+B; n big-endian base82 q digits',
                                inverse='T=base82(q); A,B=divmod(T,41**n); recover n binary and41-ary digits; p=41*r+s',
                                final_block='actual n; no padding/drop/extra offset',
                                body='decode FULL blocks then render p[15:]; crossing header/body block may depend on later body q',
                                body_replay='a=floor(15/b)*b; retain entire decoded p[a:] and preceding c[a], repack aligned blocks, replay then trim15-a outputs',
                                unknown='any d0 => entire n-position block UNKNOWN; raw wire digits retained for numerical replay only'),
                preparation_correction=dict(failed_initial_attempt='ValueError: Original pretty-printed root keys array absent',
                                            point='source preparation after synthetic fixtures, before Eye decoding',
                                            reason='existing public packet is compact, not pretty-printed',
                                            repair='character-stream root keys parser stops after eighth object',
                                            input_scope='no later keys parsed or used; no protected answer access; no scientific result'),
                finite_menu=dict(literal_keys=8,distinct_constructions=len(known),settings_per_key=1,direction='canonical forward',framing='full phase; render suffix16 only'),
                duplicate_evidence=dup,historical_distinction='Map joint-fractionation/body-local fractionation permute three base5 orientation digits and <=30 codewords; strict paired-coordinate length test also differs. This is keyed2x41 bijection after a nonzero83 channel.',
                mathematical_compatibility=dict(total='2**n*41**n=82**n; all digit blocks bijective',no_adjacent='q+1 in1..82',
                                                isomorphism='Same aligned plaintext block indices/P and phase imply same increments; common seed-rank shift gives fixed R-conjugate translation. Different keyword P/phase is not automatically isomorphic.',
                                                caveats='Not historical Bifid, verified Noita source, universal Eye-isomorph explanation, empirical flatness proof or mod101 explanation.'),
                fixtures=proof,dependencies='Python3 standard library only; no random seeds/scorers',
                safeguards='No private/raw/scratch/truth/other results, source/game execution, downloads or run_all.py; all-nine public facts known, not blind.')
    write(out/'INPUTS.json',inputs)
    if args.prepare_only:
        print(json.dumps(dict(fixtures='PASS',literal_keys=8,distinct_constructions=len(known),eye_access=False)));return
    path=root/'data/derived/messages.json'
    payload=json.loads(path.read_text(encoding='utf-8-sig'));messages={name:x['values'] for name,x in payload['messages'].items()}
    assert len(messages)==9 and sorted({c for x in messages.values() for c in x})==list(range(83))
    assert all(len(x)>=16 and all(type(c)is int for c in x) for x in messages.values())
    assert all(all(a!=b for a,b in zip(x,x[1:])) for x in messages.values())
    rows=[];transcripts=[];text=['ALL8 KEYS / ALL9 BODY OUTPUTS - no selection or scoring','c0 seed metadata excluded; full plaintext begins c1; body is recovered plaintext slot15 onward.']
    for key in derived:
        P,sigma,b=key['plain_order'],key['label_order'],key['block_length'];rank=invert(sigma)
        row=dict(old_key_id=key['id'],literal=key['literal'],normalized=key['normalized'],block_length=b,reuses=key['reuses'],
                 construction_sha256=key['construction_sha256'],message_frames=0,all_valid_frames=0,
                 full_transition_slots=0,body_slots=0,unknown_wire_events=0,unknown_blocks=0,unknown_slots=0,
                 full_numeric_reencryptions=0,body_context_numeric_reencryptions=0,body_independent_streaming=False,
                 inspected_bodies=0,inspected_full_outputs=0,status='UNCLEAR: pending complete literal inspection')
        case=dict(key=key['id'],normalized_keyword=key['normalized'],messages=[])
        text+=['','KEY '+key['normalized']+' | b='+str(b)+' | '+key['id']]
        for name,wire in messages.items():
            q=unchannel(wire,rank);plain,blocks=inverse_blocks(q,b)
            full_q=reconstruct(plain,blocks)
            assert [wire[0]]+channel(full_q,sigma,rank,wire[0])==wire
            a=(15//b)*b
            sub=[dict(x,start=x['start']-a) for x in blocks if x['start']>=a]
            body_q=reconstruct(plain[a:],sub)
            extended=channel(body_q,sigma,rank,wire[a])
            assert extended[15-a:]==wire[16:]
            assert len(plain)==len(wire)-1 and len(plain[15:])==len(wire)-16
            missing=sum(x is None for x in plain)
            row['message_frames']+=1;row['all_valid_frames']+=missing==0
            row['full_transition_slots']+=len(plain);row['body_slots']+=len(plain)-15
            row['unknown_wire_events']+=sum(x is None for x in q);row['unknown_blocks']+=sum(x['unknown'] for x in blocks)
            row['unknown_slots']+=missing;row['full_numeric_reencryptions']+=1;row['body_context_numeric_reencryptions']+=1
            body=render(plain[15:],P)
            text.append(name+' FULL ['+str(len(plain))+' slots]: '+render(plain,P))
            text.append(name+' BODY ['+str(len(plain)-15)+' slots]: '+body)
            case['messages'].append(dict(name=name,seed_metadata=wire[0],full_cipher_length=len(wire),block_count=len(blocks),
                                         final_block_width=blocks[-1]['width'],body_crossing_block_start=a,
                                         retained_header_plain_slots=plain[a:15],body_block_cipher_seed=wire[a],
                                         full_plaintext=render(plain,P),decoded_header=render(plain[:15],P),body=body,full_plain_indices=plain,wire_q=q,unknown_slots=missing,
                                         full_numeric_reencryption=True,body_whole_block_context_reencryption=True))
        rows.append(row);transcripts.append(case)
    write(out/'generated/CASE_COUNTS.json',rows);write(out/'generated/TRANSCRIPTS.json',transcripts)
    (out/'generated/TRANSCRIPTS.txt').write_text('\n'.join(text)+'\n',encoding='utf-8')
    inputs.update(actual_input=rec(path,'data/derived/messages.json'),actual_label_convention='values directly; identity0..82 support asserted',
                  message_lengths={k:len(v) for k,v in messages.items()},generated_manifest=manifest(out),
                  regenerate='python scripts/tier1_keyword_mixed_radix.py --root . --out results/tier1_keyword_mixed_radix_20261010')
    assert inputs['actual_input']['sha256'].startswith('b91075cf')
    write(out/'INPUTS.json',inputs)
    result=dict(family=FAMILY,tier=1,date='2026-10-10',status='UNCLEAR',reason='literal inspection pending',literal_rows=8,
                distinct_constructions=len(known),reused_constructions=8-len(known),executed_literal_settings=8,
                executed_message_frames=sum(x['message_frames'] for x in rows),unique_construction_message_frames=9*len(known),
                all_valid_frames=sum(x['all_valid_frames'] for x in rows),unknown_slots=sum(x['unknown_slots'] for x in rows),
                body_slots=sum(x['body_slots'] for x in rows),full_transition_slots=sum(x['full_transition_slots'] for x in rows),
                full_numeric_reencryptions=sum(x['full_numeric_reencryptions'] for x in rows),
                body_whole_block_context_reencryptions=sum(x['body_context_numeric_reencryptions'] for x in rows),
                inspected_bodies=0,inspected_full_outputs=0,coherent_passages=None,rows=rows,
                limitations=['Exact8-key finite construction only; no general fractionation exclusion.',
                             'Complete82 validity and numerical roundtrips alone are expected, not evidence.',
                             'Body decoding/replay requires complete crossing block, not independent header-state streaming.',
                             'No universal actual-isomorphism/flatness/mod101 or Noita-authored rule claim.',
                             'Literal row count is not independent evidence; distinct(P,R,b) count reported.'])
    write(out/'RESULT.json',result);rows_md(out,result)
    if args.readability_result:finalize(out,args.expected_transcript_sha)
    print(json.dumps({k:result[k] for k in ['literal_rows','distinct_constructions','executed_message_frames','body_slots','unknown_slots','full_numeric_reencryptions','body_whole_block_context_reencryptions']}))

if __name__=='__main__':main()