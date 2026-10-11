"""One fixed invented prefix-coded affine wheel, exact known-plaintext screen.

No old module, scorer, corpus, null or solver is used. The fixed29 inventories
and eight GENERATED GUESS cribs are read from exact pinned public receipts.
Messages.json is opened only by run(), after saved synthetic controls pass.
"""
from __future__ import annotations
import argparse, collections, gzip, hashlib, json, pathlib, unicodedata

DATE='2026-10-11'
MOD=83
REGISTRY='results/plaintext_alphabets_20261011/ALPHABETS.json'
REGISTRY_SHA='1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'
PREFLIGHT='results/crib_preflight_20261011/RESULT.json'
MESSAGES='data/derived/messages.json'
MESSAGES_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
NAMES=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
GROUPS=(('A',('east1','west1','east2'),23),('B',('east4','west4','east5'),19))
DOCS=('AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
      'notes/DECRYPTION_ASSUMPTIONS.md','notes/CRIB_ATTACK_PLAN.md',
      'notes/PLAINTEXT_ALPHABETS.md','results/plaintext_alphabets_20261011/RESULT.json')
FRAME='c0_metadata_c1_initial_wheel_first_text_c2_header_completion_lt16_body_ge16_full_forward'


def sha(raw):return hashlib.sha256(raw).hexdigest()


def pin(path,relative=None):
    raw=pathlib.Path(path).read_bytes();lf=raw.replace(b'\r\n',b'\n').replace(b'\r',b'\n')
    return {'path':relative or str(path),'bytes':len(raw),'sha256':sha(raw),'canonical_LF_sha256':sha(lf)}


def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=True,indent=2)+'\n',encoding='utf-8',newline='\n')


def gzjson(path,obj):
    raw=(json.dumps(obj,ensure_ascii=True,separators=(',',':'))+'\n').encode('utf-8')
    with path.open('wb') as f:
        with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as g:g.write(raw)


def normalize(text):
    return ' '.join(unicodedata.normalize('NFC',unicodedata.normalize('NFC',text).upper()).split())


def inv(a):
    if a%83==0:raise ValueError('zero multiplier')
    return pow(a,-1,83)


def encode_indices(indices,b):
    steps=[]
    for p in indices:
        if type(p) is not int or not 0<=p<83:raise ValueError('unsupported plaintext index')
        q=(p+b)%83
        steps.extend([q+1] if q<=80 else ([82,1] if q==81 else [82,2]))
    return steps


def encode_text(text,P,b):
    book={c:i for i,c in enumerate(P)}
    return encode_indices([book[c] for c in text],b)


def wire(steps,a,c0,c1):
    if not 1<=a<83 or not 0<=c0<83 or not 0<=c1<83:raise ValueError('wire key/state')
    labels=[c0,c1];state=c1;ia=inv(a)
    for s in steps:
        if not 1<=s<=82:raise ValueError('abstract step')
        state=(state+ia*s)%83;labels.append(state)
    return labels


def wire_replay(labels,a):
    """Numerical replay alone is tautological and never plaintext evidence."""
    if len(labels)<2:return False
    steps=[a*((labels[i]-labels[i-1])%83)%83 for i in range(2,len(labels))]
    state=labels[1];replayed=[]
    for s in steps:
        state=(state+inv(a)*s)%83;replayed.append(state)
    return replayed==labels[2:]


def decode(labels,P,a,b):
    if len(labels)<2:raise ValueError('missing c0/c1 metadata')
    units=[];events=[];pending=False;escape_start=None;halt=None
    pending_after_header=False
    for raw_index in range(2,len(labels)):
        gap=(labels[raw_index]-labels[raw_index-1])%83
        step=a*gap%83
        event={'raw_index':raw_index,'gap':gap,'step':step,'pending_before':pending,'completes_character':False}
        invalid=None;q=None;start=raw_index
        if step==0:invalid='ZERO_GAP'
        elif pending:
            start=escape_start
            if step in (1,2):q=80+step;pending=False;escape_start=None
            else:invalid='INVALID_ESCAPE_TARGET'
        elif step==82:
            pending=True;escape_start=raw_index
        else:q=step-1
        if invalid:
            units.append({'p':None,'character':None,'start_raw_index':start,'complete_raw_index':raw_index,'UNKNOWN':invalid})
            event['invalid']=invalid;events.append(event);halt={'reason':invalid,'raw_index':raw_index,'unparsed_raw_indices':list(range(raw_index+1,len(labels)))}
            break
        if q is not None:
            p=(q-b)%83
            units.append({'p':p,'character':P[p],'start_raw_index':start,'complete_raw_index':raw_index})
            event['completes_character']=True;event['p']=p
        events.append(event)
        if raw_index==15:pending_after_header=pending
    if not halt and pending:
        units.append({'p':None,'character':None,'start_raw_index':escape_start,'complete_raw_index':len(labels)-1,'UNKNOWN':'TRAILING_ESCAPE'})
        halt={'reason':'TRAILING_ESCAPE','raw_index':len(labels)-1,'unparsed_raw_indices':[]}
    full_valid=halt is None
    completed=[u for u in units if u['p'] is not None]
    counts={'raw_encoding_events_total':len(labels)-2,'raw_events_processed':len(events),
            'raw_events_unparsed':len(halt['unparsed_raw_indices']) if halt else 0,
            'decoded_characters':len(completed),'UNKNOWN_units':sum(u['p'] is None for u in units),
            'header_raw_events':min(14,max(0,len(labels)-2)),
            'header_completed_characters':sum(u['complete_raw_index']<16 for u in completed),
            'body_completed_characters':sum(u['complete_raw_index']>=16 for u in completed)}
    def rendering(region):
        selected=units if region=='full' else [u for u in units if (u['complete_raw_index']<16)==(region=='header')]
        text=''.join(u['character'] if u['p'] is not None else '<UNKNOWN:%s@c%d>'%(u['UNKNOWN'],u['complete_raw_index']) for u in selected)
        if halt and halt['unparsed_raw_indices']:
            unread=halt['unparsed_raw_indices']
            if region=='full' or (region=='header' and any(i<16 for i in unread)) or (region=='body' and any(i>=16 for i in unread)):
                ids=[i for i in unread if region=='full' or (i<16)==(region=='header')]
                if ids:text+='<UNPARSED_RAW_EVENTS:%d;c%d..c%d>'%(len(ids),ids[0],ids[-1])
        return text
    full_text=rendering('full');body_text=rendering('body')
    full_reencrypt=None;body_reencrypt=None
    if full_valid:
        # Parse from the exact visible characters, never use stored numeric p.
        full_reencrypt=wire(encode_text(full_text,P,b),a,labels[0],labels[1])[2:]==labels[2:]
        if len(labels)<=16:body_reencrypt=True
        else:
            body_steps=encode_text(body_text,P,b)
            if pending_after_header:
                if len(body_steps)<2 or body_steps[0]!=82:raise AssertionError('missing retained escape context')
                body_steps=body_steps[1:]
            body_wire=wire(body_steps,a,labels[0],labels[15])
            body_reencrypt=body_wire[2:]==labels[16:]
    return {'full':full_text,'header':rendering('header'),'body':body_text,
            'units':units,'events':events,'halt':halt,'pending_after_c15':pending_after_header,
            'metadata':{'c0_ignored':labels[0],'c1_initial_wheel_label':labels[1]},
            'counts':counts,'checks':{'complete_valid':full_valid,'numerical_wire_replay':wire_replay(labels,a),
                       'ordinary_full_text_reencryption':full_reencrypt,'ordinary_context_body_text_reencryption':body_reencrypt}}


def oracle_code(indices,b):
    """Separate dictionary/table construction, independent of branch encoder."""
    table={p:([((p+b)%83)+1] if (p+b)%83<81 else [82,((p+b)%83)-80]) for p in range(83)}
    return [s for p in indices for s in table[p]]


def oracle_wire(steps,a,c0,c1):
    # Independent multiplier inverse by brute finite search, not pow().
    ia=next(i for i in range(1,83) if i*a%83==1)
    return [c0]+[(c1+ia*sum(steps[:i]))%83 for i in range(len(steps)+1)]


def derive_from_crib(P,text,labels,run_length,b):
    missing=sorted(set(text)-set(P))
    if missing:return {'disposition':'UNSUPPORTED','unsupported_characters':missing,'a':None,'encoded_steps':None}
    desired=encode_text(text,P,b)
    if len(desired)>run_length:return {'disposition':'ENCODED_TOO_LONG','a':None,'encoded_steps':desired,'encoded_length':len(desired)}
    if not desired:return {'disposition':'EMPTY_CRIB_UNIDENTIFIED','a':None,'encoded_steps':desired}
    firstgap=(labels[2]-labels[1])%83
    if firstgap==0:return {'disposition':'CONTRADICTION','a':None,'encoded_steps':desired,'contradiction':{'raw_index':2,'reason':'zero first gap'}}
    a=desired[0]*inv(firstgap)%83
    if not a:return {'disposition':'CONTRADICTION','a':a,'encoded_steps':desired,'contradiction':{'raw_index':2,'reason':'zero multiplier'}}
    for i,s in enumerate(desired,2):
        gap=(labels[i]-labels[i-1])%83;actual=a*gap%83
        if actual!=s:
            return {'disposition':'CONTRADICTION','a':a,'encoded_steps':desired,
                    'contradiction':{'raw_index':i,'encoded_crib_event':i-2,'desired_step':s,'observed_gap':gap,'a_times_gap':actual}}
    return {'disposition':'CRIB_HIT','a':a,'encoded_steps':desired,'encoded_length':len(desired)}


def controls(alphabets):
    P=next(a['characters'] for a in alphabets if a['id']=='P83-015')
    assert len(P)==len(set(P))==83
    exhaustive_code=0;one_step_inverse=0
    for b in range(83):
        for p in range(83):
            assert encode_indices([p],b)==oracle_code([p],b);exhaustive_code+=1
            labels=wire(encode_indices([p],b),7,31,17);d=decode(labels,P,7,b)
            assert d['full']==P[p] and d['checks']['ordinary_full_text_reencryption'];one_step_inverse+=1
    for a in range(1,83):
        steps=oracle_code(list(range(83)),82)
        assert wire(steps,a,31,17)==oracle_wire(steps,a,31,17)
        assert all(x!=y for x,y in zip(wire(steps,a,31,17)[1:],wire(steps,a,31,17)[2:]))
    # Four deliberately identifiable numerical keys: use ALL83 symbols, not
    # a short repeated plaintext that leaves offset/key ambiguities.
    plants=[]
    for k,(a,b) in enumerate(((7,0),(19,1),(42,81),(82,82)),1):
        text=P+P[::-1];labels=oracle_wire(oracle_code([P.index(c) for c in text],b),a,100%83,29+k)
        recovered=[]
        for bb in range(83):
            hit=derive_from_crib(P,text,labels,len(labels)-2,bb)
            if hit['disposition']=='CRIB_HIT':recovered.append((hit['a'],bb))
        assert recovered==[(a,b)],(a,b,recovered)
        d=decode(labels,P,a,b)
        assert d['full']==text and all(v for v in d['checks'].values())
        plants.append({'plant':k,'actual_key':{'a':a,'b':b},'recovered_keys':[{'a':aa,'b':bb} for aa,bb in recovered],
                       'exact_key_recovered':True,'exact_complete_text_recovered':True,'plaintext_characters':len(text),'encoded_events':len(labels)-2})
    # Cross-boundary escape starts at c15 and completes at c16. Character is
    # rendered in BODY, with pending parser and prior wheel state carried.
    plain=P[0]*13+P[81]+P[82]+P[5]
    labels=wire(encode_text(plain,P,0),19,47,66);d=decode(labels,P,19,0)
    assert d['pending_after_c15'] and d['header']==P[0]*13 and d['body']==P[81]+P[82]+P[5]
    assert d['units'][13]['start_raw_index']==15 and d['units'][13]['complete_raw_index']==16
    assert d['checks']['ordinary_context_body_text_reencryption']
    invalid=decode(wire([82,3,1,2],19,47,66),P,19,0)
    assert invalid['halt']['reason']=='INVALID_ESCAPE_TARGET' and invalid['counts']['raw_events_unparsed']==2
    trailing=decode(wire([1,82],19,47,66),P,19,0)
    assert trailing['halt']['reason']=='TRAILING_ESCAPE' and trailing['counts']['UNKNOWN_units']==1
    zero=decode([47,66,66,3],P,19,0)
    assert zero['halt']['reason']=='ZERO_GAP' and zero['counts']['raw_events_unparsed']==1
    empty=decode([9,17],P,19,0)
    assert empty['full']=='' and empty['checks']['ordinary_full_text_reencryption']
    fi_en=[]
    for text in ('HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4','WELCOME TO THE WORLD','A MESSAGE FOR YOU'):
        labels=oracle_wire(oracle_code([P.index(c) for c in text],82),42,13,21)
        d=decode(labels,P,42,82);assert d['full']==text and d['checks']['ordinary_context_body_text_reencryption']
        assert wire(encode_text(text,P,82),42,13,21)==labels
        assert decode(labels,P,42,82)==decode(labels,P,42,82)
        fi_en.append({'text':text,'full_and_carried_body_roundtrip':True})
    # All83 labels reachable after one nonzero step or two of them; output0
    # relative to initial state uses a two-step modular sum, never a zero step.
    reach={sum(seq)%83 for seq in ([i] for i in range(1,83))}
    reach|={((1+82)%83)};assert reach==set(range(83))
    # A-B-A is possible: step1 followed by step82 sums to0, both legal.
    assert wire([1,82],7,9,17)[1]==wire([1,82],7,9,17)[3]
    return {'status':'PASS','independent_code_oracle_checks':exhaustive_code,'single_character_inverse_checks':one_step_inverse,
            'affine_wire_oracle_multipliers_checked':82,'identifiable_exact_key_and_full_text_controls':plants,
            'cross_boundary_escape':{'start_c':15,'complete_c':16,'pending_carry':True,'ordinary_context_body_reencryption':True},
            'invalid_trailing_zero_escape_halts':True,'empty_reset_controls':True,'FI_EN_roundtrips':fi_en,
            'all83_reachability':True,'no_adjacent_repeat':True,'ABA_possible':True,'c0_c1_not_plaintext':True}


def grammar_parse(labels,a):
    """No alphabet, b, character lookup or plaintext rendering occurs here."""
    pending=None;events=0;pending_at_c15=False
    for i in range(2,len(labels)):
        gap=(labels[i]-labels[i-1])%83;s=a*gap%83;events+=1
        witness={'raw_index':i,'previous_label':labels[i-1],'label':labels[i],
                 'gap':gap,'a':a,'abstract_step':s,'pending_escape_start':pending}
        if s==0:
            return {'valid':False,'first_failure':{'reason':'ZERO_GAP',**witness},'events_checked':events,'pending_at_c15':pending_at_c15}
        if pending is not None:
            if s not in (1,2):
                return {'valid':False,'first_failure':{'reason':'INVALID_ESCAPE_TARGET',**witness},'events_checked':events,'pending_at_c15':pending_at_c15}
            pending=None
        elif s==82:pending=i
        if i==15:pending_at_c15=pending is not None
    if pending is not None:
        return {'valid':False,'first_failure':{'reason':'TRAILING_ESCAPE','raw_index':pending,'a':a,'abstract_step':82,'pending_escape_start':pending},'events_checked':events,'pending_at_c15':pending_at_c15}
    return {'valid':True,'first_failure':None,'events_checked':events,'pending_at_c15':pending_at_c15}


def source_inputs(root):
    pins=[pin(root/p,p) for p in DOCS]
    raw=(root/REGISTRY).read_bytes()
    if sha(raw)!=REGISTRY_SHA or len(raw)!=78202:raise ValueError('fixed83 registry pin')
    registry=json.loads(raw)
    if registry['schema']!='plaintext_alphabet_registry_v1':raise ValueError('registry schema')
    alphabets=registry['alphabets']
    if [a['id'] for a in alphabets]!=['P83-%03d'%i for i in range(1,30)]:raise ValueError('fixed29 IDs')
    if any(len(a['characters'])!=83 or len(set(a['characters']))!=83 for a in alphabets):raise ValueError('fixed83 sizes')
    pre_raw=(root/PREFLIGHT).read_bytes();pre=json.loads(pre_raw)
    cribs=pre['cribs']
    if [c['id'] for c in cribs]!=['G%02d'%i for i in range(1,9)]:raise ValueError('exact8 crib IDs')
    for c in cribs:
        if normalize(c['normalized'])!=c['normalized'] or len(c['normalized'])!=c['length']:raise ValueError('crib normalization changed')
        if 'GENERATED GUESS' not in c['provenance']:raise ValueError('crib provenance')
    pins+=[pin(root/REGISTRY,REGISTRY),pin(root/PREFLIGHT,PREFLIGHT)]
    return pins,registry,cribs,pre


def prepare(root,out):
    if (out/'INPUTS.json').exists() or (out/'RESULT.json').exists():raise RuntimeError('fresh output required')
    out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir(exist_ok=True)
    pins,registry,cribs,pre=source_inputs(root)
    ctl=controls(registry['alphabets'])
    # Grammar parser equivalence on all synthetic controls, including invalid
    # targets and cross-header pending state; no actual stream is involved.
    P=registry['alphabets'][14]['characters']
    for steps in ([],[1],[82,1],[82,2],[82],[82,3],[1]*13+[82,1],[1]*13+[82,7],[1,82]):
        labels=oracle_wire(steps,19,4,66)
        assert grammar_parse(labels,19)['valid']==decode(labels,P,19,0)['checks']['complete_valid']
    ctl['grammar_only_parser_equivalence_fixtures']=9
    source=pathlib.Path(__file__).resolve();sourcepin=pin(source,'scripts/tier1_crib_escape_wheel.py')
    (out/'generated'/'EXECUTED_SOURCE.py').write_bytes(source.read_bytes())
    dump(out/'generated'/'CONTROL_RECEIPT.json',ctl)
    dump(out/'generated'/'FIXED_ALPHABETS.json',registry)
    dump(out/'generated'/'FIXED_CRIBS.json',cribs)
    assumptions={'cipher':'Invented prefix-coded affine wheel; not a published or Noita encoder',
      'modulus':83,'coordinates':'identity canonical labels0..82; no permutation',
      'plaintext':'Exact fixed registry index p0..82; unsupported crib characters never replaced',
      'code':'q=(p+b)%83; q0..80 -> [q+1], q81 -> [82,1], q82 -> [82,2]',
      'wire':'c_next=(c_prev+inv(a)*abstract_step)%83; nonzero a1..82',
      'derived_key':'For each b0..82, a=first_encoded_crib_step*inv(first_observed_gap)%83; verify every encoded step in all3 group messages',
      'independent_unknown_key_entries':0,'unidentified_permutations':0,
      'frame':FRAME,'metadata':['c0 ignored; no plaintext','c1 observed initial wheel state; no plaintext'],
      'plaintext_start':'First code event is raw c2; no virtual prior plaintext/state',
      'header':'Raw events c2..c15:14; character belongs to raw index where its code completes',
      'body':'Raw c16 onwards; carries previous label and pending escape from c15; variable character count',
      'reset':'Same(a,b,alphabet) but each original message starts at its own observed c1; parser starts not pending',
      'invalid':'After82 only1/2 legal; invalid0/escape target or trailing82 is explicit UNKNOWN/HALT; later raw events remain counted/unparsed, never repaired/restarted',
      'crib_normalization':pre['normalization'],'crib_source':'8 exact GENERATED GUESS entries;0 historical supplied-word credit',
      'groups':[{'id':g,'messages':list(ms),'shared_encoded_event_capacity':n} for g,ms,n in GROUPS],
      'success':'Substantive coherent uncribbed FI/EN under one reproducible fully identified key, with ordinary valid-text reencryption; CRIB HIT alone is compatibility',
      'guarantees':['All83 plaintext values encodable','every emitted step nonzero so noadjacent label repeat'],
      'isomorph_limit':'Equal abstract steps under same a give translations conditional on starting state; no universal actual Eye isomorph/flatness/mod101 explanation',
      'grammar_necessary_check':'All82 nonzero a xall9 full c2-start streams; independent of b/P, pending state carried through raw c16; only raw grammar verdicts, not plaintext reads',
      'no_menu':['No reversed reading','No offsets/body resets','No altered code','No fitted labels/scorer/null/pvalue/solver']}
    dump(out/'generated'/'ASSUMPTIONS.json',assumptions)
    inp={'date':DATE,'status':'PREPARED; controls pass before messages.json access',
         'owned_paths':['scripts/tier1_crib_escape_wheel.py','results/tier1_crib_escape_wheel_20261011/**'],
         'input_pins':pins,'source':sourcepin,'assumptions':assumptions,'controls':ctl,
         'message_input_after_controls':{'path':MESSAGES,'expected_sha256':MESSAGES_SHA},
         'previously_known':'All9 exposed; authorized crib-preflight receipt already contains shared-prefix labels and lengths. No blinding claim.',
         'duplicate_preflight':'No exact prefix83-to82 escape-code screen in named ledger/map; old arbitrary-coordinate/limited-step and period83 wheel scopes differ',
         'nominal_menu':{'alphabets':29,'generated_guess_cribs':8,'groups':2,'b_values':83,'nominal_b_rows':29*8*2*83,'scale_grammar_checks':82,'scale_message_grammar_parses':82*9},
         'access_before_run':{'messages_json':0,'ciphertext_candidate_decode':0,'private':0,'font_translation':0},
         'dependencies':'Python3.12 standard library only; no network/imported project modules',
         'regeneration':['python scripts/tier1_crib_escape_wheel.py --root . --out <FRESH_OUTPUT> --stage prepare',
                         'python scripts/tier1_crib_escape_wheel.py --root . --out <FRESH_OUTPUT> --stage run',
                         'If candidate keys exist: --stage read --candidate EKEYnnnn; after actual human reading --stage mark --candidate EKEYnnnn --verdict NOTHING or SIGNAL',
                         'python scripts/tier1_crib_escape_wheel.py --root . --out <FRESH_OUTPUT> --stage finalize']}
    dump(out/'INPUTS.json',inp)
    print(json.dumps({'status':'PREPARED_CONTROLS_PASS','source':sourcepin,'four_controls':ctl['identifiable_exact_key_and_full_text_controls'],'messages_json_accesses':0},indent=2))


def verified_preparation(out):
    inp=json.loads((out/'INPUTS.json').read_text('utf-8'))
    raw=pathlib.Path(__file__).read_bytes()
    if sha(raw)!=inp['source']['sha256']:raise RuntimeError('source changed after preparation; stop')
    if inp['controls']['status']!='PASS':raise RuntimeError('controls not passed')
    return inp


def load_messages(root,out):
    raw=(root/MESSAGES).read_bytes()
    if sha(raw)!=MESSAGES_SHA:raise ValueError('canonical message pin')
    packet=json.loads(raw)
    if not isinstance(packet.get('messages'),dict) or tuple(packet['messages'])!=NAMES:raise ValueError('ordered messages dict schema')
    vals={name:packet['messages'][name]['values'] for name in NAMES}
    if [len(vals[n]) for n in NAMES]!=[99,103,118,102,137,124,119,120,114]:raise ValueError('message lengths')
    if any(type(v) is not int or not 0<=v<83 for row in vals.values() for v in row):raise ValueError('canonical label domain')
    if set(v for row in vals.values() for v in row)!=set(range(83)):raise ValueError('identity label support')
    dump(out/'generated'/'MESSAGE_ACCESS_RECEIPT.json',{'date':DATE,'input':pin(root/MESSAGES,MESSAGES),'after_controls':True,'ordered_names':list(NAMES),'lengths':{n:len(v) for n,v in vals.items()},'all9_already_exposed':True})
    for group,names,capacity in GROUPS:
        first=vals[names[0]]
        if any(v[1:capacity+2]!=first[1:capacity+2] for v in (vals[n] for n in names)):raise ValueError('declared common prefix')
    return vals


def run(root,out):
    inp=verified_preparation(out)
    if (out/'RUN_COUNTS.json').exists():raise RuntimeError('already executed; do not rerun historical output')
    registry=json.loads((out/'generated/FIXED_ALPHABETS.json').read_text('utf-8'))
    cribs=json.loads((out/'generated/FIXED_CRIBS.json').read_text('utf-8'))
    vals=load_messages(root,out)
    grammar=[]
    for a in range(1,83):
        records={n:grammar_parse(vals[n],a) for n in NAMES}
        first=next(({'message':n,**records[n]['first_failure']} for n in NAMES if not records[n]['valid']),None)
        grammar.append({'a':a,'all9_valid':first is None,'valid_message_frames':sum(r['valid'] for r in records.values()),'first_failure':first,'messages':records})
    dump(out/'generated/PARSER_VALIDITY.json',grammar)
    attempts=[];summary=[];candidates={};global_counts=collections.Counter()
    for alphabet in registry['alphabets']:
        P=alphabet['characters'];aid=alphabet['id']
        for crib in cribs:
            text=crib['normalized']
            for group,names,capacity in GROUPS:
                tally=collections.Counter();hit_refs=[]
                for b in range(83):
                    trial={'attempt_id':'ET%05d'%(len(attempts)+1),'cipher':'prefix-coded affine wheel','alphabet_id':aid,
                           'alphabet_UTF8_sha256':alphabet['UTF8_sha256'],'crib_id':crib['id'],'crib':text,'crib_provenance':crib['provenance'],
                           'group':group,'messages':list(names),'b':b,'key_derivation':'a=desired_first_step*inv(first_observed_gap)%83',
                           'frame':FRAME,'assumptions_ref':'generated/ASSUMPTIONS.json','alphabet_ref':'generated/FIXED_ALPHABETS.json',
                           'encoded_event_capacity':capacity}
                    result=derive_from_crib(P,text,vals[names[0]],capacity,b)
                    trial.update(result)
                    if result['disposition'] in ('CONTRADICTION','CRIB_HIT'):
                        checks=[derive_from_crib(P,text,vals[n],capacity,b) for n in names]
                        if any(c['a']!=result['a'] for c in checks):raise AssertionError('one shared key derived')
                        trial['all3_message_dispositions']=[{'message':n,'disposition':c['disposition'],'contradiction':c.get('contradiction')} for n,c in zip(names,checks)]
                        if result['disposition']=='CRIB_HIT' and any(c['disposition']!='CRIB_HIT' for c in checks):raise AssertionError('group hit not consistent')
                    if result['disposition']=='CRIB_HIT':
                        key=(aid,result['a'],b,FRAME)
                        if key not in candidates:
                            cid='EKEY%04d'%(len(candidates)+1)
                            candidates[key]={'candidate_id':cid,'alphabet_id':aid,'a':result['a'],'b':b,'frame':FRAME,'crib_origins':[]}
                        candidates[key]['crib_origins'].append({'attempt_id':trial['attempt_id'],'crib_id':crib['id'],'group':group,'encoded_events':len(result['encoded_steps'])})
                        trial['candidate_id']=candidates[key]['candidate_id'];hit_refs.append(trial['candidate_id'])
                    attempts.append(trial);tally[trial['disposition']]+=1;global_counts[trial['disposition']]+=1
                summary.append({'alphabet_id':aid,'crib_id':crib['id'],'group':group,'capacity':capacity,'b_rows':83,'counts':dict(tally),'candidate_refs':sorted(set(hit_refs))})
    gzjson(out/'generated/ATTEMPTS.json.gz',attempts)
    dump(out/'generated/ATTEMPT_SUMMARY.json',summary)
    transcript=[];byid={a['id']:a['characters'] for a in registry['alphabets']}
    for candidate in candidates.values():
        decoded={n:decode(vals[n],byid[candidate['alphabet_id']],candidate['a'],candidate['b']) for n in NAMES}
        if any(not d['checks']['numerical_wire_replay'] for d in decoded.values()):raise AssertionError('wire replay')
        if any(d['checks']['complete_valid'] and not (d['checks']['ordinary_full_text_reencryption'] and d['checks']['ordinary_context_body_text_reencryption']) for d in decoded.values()):raise AssertionError('ordinary reencryption')
        transcript.append({**candidate,'messages':decoded})
    gzjson(out/'generated/TRANSCRIPTS.json.gz',transcript)
    dump(out/'generated/CANDIDATE_KEYS.json',list(candidates.values()))
    eligible=global_counts['CONTRADICTION']+global_counts['CRIB_HIT']
    count={'nominal_b_rows':len(attempts),'summary_combinations':len(summary),'dispositions':dict(global_counts),
           'eligible_group_crib_key_checks':eligible,'three_message_check_instances':eligible*3,
           'complete_crib_hits':global_counts['CRIB_HIT'],'deduplicated_complete_keys':len(candidates),
           'candidate_full_message_decodes':len(transcript)*9,'candidate_message_reads':0,'supplied_word_pairs':0,
           'scale_grammar_checks':len(grammar),'scale_message_grammar_parses':len(grammar)*9,
           'all9_valid_scales':sum(r['all9_valid'] for r in grammar),
           'scale_valid_message_frame_total':sum(r['valid_message_frames'] for r in grammar),
           'grammar_scope':'Exact prefix code, all82 scales, arbitrary b0..82 and fixed83 alphabet order; c2 start/completely closed streams only',
           'all_scales_have_fullmessage_obstruction':all(not r['all9_valid'] for r in grammar),
           'ordinary_valid_full_reencryptions':sum(d['checks']['ordinary_full_text_reencryption'] is True for t in transcript for d in t['messages'].values()),
           'ordinary_valid_context_body_reencryptions':sum(d['checks']['ordinary_context_body_text_reencryption'] is True for t in transcript for d in t['messages'].values()),
           'candidate_raw_encoding_events':sum(d['counts']['raw_encoding_events_total'] for t in transcript for d in t['messages'].values()),
           'candidate_decoded_characters':sum(d['counts']['decoded_characters'] for t in transcript for d in t['messages'].values()),
           'candidate_UNKNOWN_units':sum(d['counts']['UNKNOWN_units'] for t in transcript for d in t['messages'].values()),
           'candidate_unparsed_raw_events':sum(d['counts']['raw_events_unparsed'] for t in transcript for d in t['messages'].values()),
           'ciphertext_accesses':1,'nulls':0,'scorers':0,'unknown_key_solver_runs':0,'source_fetches':0}
    dump(out/'RUN_COUNTS.json',count)
    dump(out/'READING.json',{'status':'NO_CANDIDATES' if not candidates else 'PENDING_ACTUAL_READING','read_candidates':[],'read_message_outputs':0})
    print(json.dumps(count,indent=2))


def read_candidate(out,candidate_id):
    verified_preparation(out)
    with gzip.open(out/'generated/TRANSCRIPTS.json.gz','rt',encoding='utf-8') as f:records=json.load(f)
    matches=[t for t in records if t['candidate_id']==candidate_id]
    if len(matches)!=1:raise ValueError('exact candidate ID required')
    t=matches[0]
    print(json.dumps({'candidate_id':candidate_id,'alphabet':t['alphabet_id'],'a':t['a'],'b':t['b'],'crib_origins':t['crib_origins']},ensure_ascii=True))
    for n in NAMES:
        d=t['messages'][n]
        print(json.dumps({'message':n,'FULL':d['full'],'HEADER':d['header'],'BODY':d['body'],'metadata':d['metadata'],'halt':d['halt'],'counts':d['counts'],'checks':d['checks']},ensure_ascii=True))


def mark(out,candidate_id,verdict):
    verified_preparation(out)
    keys=json.loads((out/'generated/CANDIDATE_KEYS.json').read_text('utf-8'))
    if candidate_id not in {k['candidate_id'] for k in keys}:raise ValueError('unknown candidate')
    reading=json.loads((out/'READING.json').read_text('utf-8'))
    if candidate_id in {r['candidate_id'] for r in reading['read_candidates']}:raise ValueError('already read-marked')
    reading['read_candidates'].append({'candidate_id':candidate_id,'verdict':verdict,
         'full_header_body_outputs_actually_read':9,'UNKNOWN_and_unparsed_placeholders_retained':True,
         'criterion':'Substantive coherent uncribbed FI/EN; short words or imposed crib do not supply SIGNAL'})
    reading['read_message_outputs']=9*len(reading['read_candidates'])
    reading['status']='COMPLETE' if len(reading['read_candidates'])==len(keys) else 'PARTIAL_UNREAD_UNCLEAR'
    dump(out/'READING.json',reading)


def finalize(out):
    inp=verified_preparation(out)
    count=json.loads((out/'RUN_COUNTS.json').read_text('utf-8'))
    reading=json.loads((out/'READING.json').read_text('utf-8'))
    keys=json.loads((out/'generated/CANDIDATE_KEYS.json').read_text('utf-8'))
    summaries=json.loads((out/'generated/ATTEMPT_SUMMARY.json').read_text('utf-8'))
    read_ids={r['candidate_id'] for r in reading['read_candidates']}
    unread=[k['candidate_id'] for k in keys if k['candidate_id'] not in read_ids]
    signal=any(r['verdict']=='SIGNAL' for r in reading['read_candidates'])
    status='SIGNAL' if signal else ('UNCLEAR' if unread else 'NOTHING')
    count['candidate_message_reads']=reading['read_message_outputs']
    rows=['# Prefix-coded affine wheel - fixed alphabet/generated-crib rows','',
          'One invented83-symbol adaptation, all29 pinned orders/eight GENERATED GUESS cribs, two predefined shared groups, b0..82. No supplied-word trial credit. c0 metadata/c1 initial state/first plaintext code at c2; raw header/body carry is fixed.', '',
          'Every nominal b attempt, encoded crib, derived actual(a,b), first contradiction, complete alphabet reference and assumptions reference is retained in manifest-pinned `generated/ATTEMPTS.json.gz`. Capacity skips do not define a tested key. Shared identical openings repeat constraints rather than independently confirm a key.','',
          '| Alphabet | Crib | Group | Unsupported b | Too long b | Contradiction b | CRIB HIT b |','|---|---|---|---:|---:|---:|---:|']
    for s in summaries:
        c=s['counts'];rows.append('| %s | %s | %s | %d | %d | %d | %d |'%(s['alphabet_id'],s['crib_id'],s['group'],c.get('UNSUPPORTED',0),c.get('ENCODED_TOO_LONG',0),c.get('CONTRADICTION',0),c.get('CRIB_HIT',0)))
    rows+=['','Grammar-only necessary checks are separate:82 scales x9 message parses; no alphabet, b or plaintext rendering participates. First invalid/trailing witnesses for every failing scale remain in `generated/PARSER_VALIDITY.json`.','',
           'Status: '+status+'. Candidate reads: '+str(reading['read_message_outputs'])+'. Unread IDs: '+(','.join(unread) if unread else 'none')+'.','']
    (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(rows),encoding='utf-8',newline='\n')
    scope=['# Scope and regeneration - prefix-coded affine wheel','',
      'This is our fixed experimental prefix code and affine gap carrier, not a published/Noita source mechanism. All9 messages were already exposed. Cribs are generated guesses; zero historical supplied-word credit. No scorer, null, solver tuning or recovery search.', '',
      'If every a has a parse obstruction in at least one original message, the exact declared complete-stream grammar/framing cannot encode all9 for any b or fixed83 order. This is a necessary grammar result only; other codes, coordinates, offsets, schedules and nontext protocols remain outside scope. A prefix CRIB HIT still needs uncribbed text inspection and ordinary valid-text reencryption.', '',
      'c0 and c1 carry metadata/state, not plaintext. Code completion determines header versus body ownership; a pending82 at c15 is carried to c16. Invalid targets/trailing82 remain UNKNOWN and halt. Unparsed raw events are retained as counts and explicit indices; their plaintext length is unknown. Ordinary from-text checks are withheld for invalid/incomplete output, and numerical wire replay is separate.', '',
      'Use a fresh output folder; dependencies are Python3.12 standard library and only exact INPUTS-pinned public local files. Preserve fixed registry/crib order and original source snapshot.','',
      '```text',*inp['regeneration'][:2],inp['regeneration'][3],'```','',
      'If keys are produced, read each entire nine-message transcript with --stage read --candidate EKEYnnnn, then mark only actually read outputs with --stage mark --candidate EKEYnnnn --verdict NOTHING or SIGNAL before finalize. No automatic reading credit.']
    (out/'SCOPE_REGEN.md').write_text('\n'.join(scope)+'\n',encoding='utf-8',newline='\n')
    generated_names=['EXECUTED_SOURCE.py','CONTROL_RECEIPT.json','FIXED_ALPHABETS.json','FIXED_CRIBS.json','ASSUMPTIONS.json','MESSAGE_ACCESS_RECEIPT.json','PARSER_VALIDITY.json','ATTEMPTS.json.gz','ATTEMPT_SUMMARY.json','TRANSCRIPTS.json.gz','CANDIDATE_KEYS.json']
    manifest=[pin(out/'generated'/n,'generated/'+n) for n in generated_names]
    result={'date':DATE,'status':status,'screen':'One fixed prefix-coded affine wheel known-plaintext test',
      'counts':count,'source':inp['source'],'controls':'PASS four exact identifiable key/full-text recoveries plus all83/escape/invalid/header-carry oracles',
      'assumptions':inp['assumptions'],'grammar_necessary_conclusion':('All82 nonzero a values fail complete grammar in at least one original message; exact full-stream grammar/framing incompatible for every b/alphabet.' if count['all_scales_have_fullmessage_obstruction'] else 'Some scales remain parse-compatible; grammar alone does not exclude them.'),
      'candidate_keys':keys,'actual_reading':reading,'unread_candidate_ids':unread,
      'reading_claim':'Zero reading if no complete crib hit; parser-only passes are not plaintext decodes. Unread candidates remain UNCLEAR.',
      'limits':['Only29 fixed alphabets/eight generated guesses/two opening groups/exact b0..82 derivation under identity label coordinates.','No claims for other escape codes, resets, raw offsets, alphabets, nonlinear key families or plaintext.','Whole-group matches consume reused equal opening constraints; they are not independent corroboration.','SIGNAL requires sustained coherent uncribbed text and ordinary reencryption; a crib fit or printable output does not solve messages.'],
      'generated_manifest':manifest,'generated_total_bytes':sum(p['bytes'] for p in manifest),
      'compact_rows':pin(out/'KEY_TRIAL_ROWS.md','KEY_TRIAL_ROWS.md'),'scope_regeneration':pin(out/'SCOPE_REGEN.md','SCOPE_REGEN.md'),
      'regeneration':inp['regeneration'],'root_edits':0,'commits':0,'freeze_review_map':0}
    dump(out/'RESULT.json',result)
    print(json.dumps({'status':status,'counts':count,'generated_files':len(manifest),'generated_total_bytes':result['generated_total_bytes'],'source':inp['source']},indent=2))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=pathlib.Path,required=True)
    p.add_argument('--out',type=pathlib.Path,required=True)
    p.add_argument('--stage',choices=('prepare','run','read','mark','finalize'),required=True)
    p.add_argument('--candidate')
    p.add_argument('--verdict',choices=('NOTHING','SIGNAL'))
    args=p.parse_args();root=args.root.resolve();out=args.out.resolve()
    if args.stage=='prepare':prepare(root,out)
    elif args.stage=='run':run(root,out)
    elif args.stage=='read':read_candidate(out,args.candidate)
    elif args.stage=='mark':
        if not args.candidate or not args.verdict:p.error('mark needs explicit candidate/verdict after actual reading')
        mark(out,args.candidate,args.verdict)
    else:finalize(out)


if __name__=='__main__':main()
