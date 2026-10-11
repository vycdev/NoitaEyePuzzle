"""Tier1 supplied-word periodic mask on a nonzero83 gap carrier.
One rule, original eight words. No scorer/null/fitting; all outputs are inspected.
"""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import time
import unicodedata

DATE = '2026-10-11'
PACKET = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
HELPER = 'scripts/tier1_keyword_autokey.py'
OLD = 'scripts/tier1_plaintext_feedback_autokey.py'
OLD_DIR = 'results/tier1_plaintext_feedback_autokey_20261010/'
PACKET_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
INVENTORY = ''.join(sorted(' ' + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + 'abcdefghijklmnopqrstuvwxyz'
                           + '0123456789' + '\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6' + '.,:;!?\'-"()/='))
STARTERS = ['lumikki', 'Kolmisilm\u00e4', 'Noita', 'Sampo', 'Kalevala', 'V\u00e4in\u00e4m\u00f6inen', 'Ilmarinen', 'Louhi']
READS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json', OLD,
         OLD_DIR+'INPUTS.json', OLD_DIR+'RESULT.json', OLD_DIR+'KEY_TRIAL_ROWS.md', HELPER, PACKET]
METHOD = {
    'independent_supplied_keywords': 1, 'rules_per_word': 1,
    'label_order': "D=alphabet(normalized K,'numeric_mixed'), R=inverse(D)",
    'plaintext_inventory': INVENTORY, 'inventory_order': 'Fixed Unicode ascending82, unchanged prior inventory.',
    'mask': 'k[t]=P.index(K[t mod len(K)]), repeats forever; no plaintext feedback.',
    'decode': 'd=(R(c[t+1])-R(c[t])) mod83. d0 UNKNOWN; otherwise p=(d-1-k[t]) mod82.',
    'encode': 'distance=1+((p+k[t]) mod82); next= D[(R(previous)+distance) mod83].',
    'framing': 'Canonical full forward, shared reset/event phase0. c0 observed metadata, not decoded text. c1 event0.',
    'header': '15 decoded slots c1..c15 retained; body c16/event15 carries mask phase and observed c15.',
    'unknown': 'Zero gap remains one explicit UNKNOWN; observed previous and periodic clock update, so next event resynchronizes.',
    'inspection': 'All72 FULL(header15+body), header15 and body strings, exact case/spacing/punctuation.',
    'ordinary_validation': 'Parse rendered characters into P82 and reencrypt; UNKNOWN never counts as ordinary validation.',
    'isomorphism_limit': 'Same plaintext actions at equal key phase give R-conjugated translations for any IV. Different phases not automatically equivalent.',
    'limits': 'Invented83 carrier, not Noita-authored; no flatness/mod101 claim. No universal interpretation of actual isomorphs. Complete82 validity expected, not SIGNAL.',
    'success': 'Sustained coherent FI/EN under one fixed word/rule plus ordinary full/carried-body reencryption.',
    'statistics': None, 'nulls': 0, 'all_nine_already_exposed': True,
}

def load(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def save(p,x):
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


def pin(p,rel=None):
    b=p.read_bytes()
    return {'path':rel or str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),
            'canonical_LF_sha256':hashlib.sha256(b.replace(b'\r\n',b'\n')).hexdigest()}


def helpers(root):
    b=(root/HELPER).read_bytes()
    assert len(b)==21034 and hashlib.sha256(b).hexdigest()==HELPER_SHA
    tree=ast.parse(b.decode('utf-8-sig')); nodes=[]; guards={}
    for name in ['normalize','alphabet','invert']:
        n=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
        nodes.append(n); guards[name]=hashlib.sha256(ast.dump(n,include_attributes=False).encode()).hexdigest()
    ns={'unicodedata':unicodedata}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),HELPER+':selected-pure-AST','exec'),ns)
    return ns,guards


def encode(values,D,mask,seed,phase=0):
    assert mask and seed in D and all(p is not None and 0<=p<82 for p in values)
    current=D.index(seed); out=[seed]
    for j,p in enumerate(values):
        current=(current+1+(p+mask[(phase+j)%len(mask)])%82)%83
        out.append(D[current])
    return out


def decode(cipher,R,mask,phase=0):
    assert cipher and mask
    previous=R[cipher[0]]; values=[]; events=[]
    for j,c in enumerate(cipher[1:]):
        current=R[c]; d=(current-previous)%83; k=mask[(phase+j)%len(mask)]
        p=None if d==0 else (d-1-k)%82
        values.append(p); events.append({'t':phase+j,'cipher_index':j+1,'distance':d,'mask':k,'p':p})
        previous=current
    return values,events


def oracle_encode(values,D,mask,seed,phase=0):
    # Independent materialized clockwise circle: enumerate successors, then select.
    current=seed; out=[seed]
    for j,p in enumerate(values):
        circle=D[D.index(current)+1:]+D[:D.index(current)+1]
        current=circle[(p+mask[(phase+j)%len(mask)])%82]
        out.append(current)
    return out


def oracle_decode(cipher,D,mask,phase=0):
    out=[]
    for j,(previous,current) in enumerate(zip(cipher,cipher[1:])):
        if previous==current: out.append(None); continue
        circle=D[D.index(previous)+1:]+D[:D.index(previous)+1]
        out.append((circle.index(current)-mask[(phase+j)%len(mask)])%82)
    return out


def render(values):
    return ''.join('[UNKNOWN]' if p is None else INVENTORY[p] for p in values)


def parse(text):
    assert '[UNKNOWN]' not in text
    return [INVENTORY.index(ch) for ch in text]


def fixtures(h,entries):
    assert len(INVENTORY)==len(set(INVENTORY))==82 and INVENTORY==''.join(sorted(INVENTORY))
    transitions=0
    for k in range(82):
        assert {1+(p+k)%82 for p in range(82)}==set(range(1,83))
        for previous in range(83):
            for p in range(82):
                assert (previous+1+(p+k)%82)%83!=previous; transitions+=1
    known=['THIS IS A SUPPLIED KEY. Keep CASE, spaces and marks!',
           'Vaka vanha V\u00e4in\u00e4m\u00f6inen: tiet\u00e4j\u00e4, Sampo ja Noita.',INVENTORY,'']
    configs=[]; full=body=translations=aba=0
    for e in entries:
        K=h['normalize'](e['literal']); assert K==e['normalized'] and K
        D=h['alphabet'](K,'numeric_mixed'); R=h['invert'](D); mask=[INVENTORY.index(ch) for ch in K]
        assert sorted(D)==list(range(83)) and all(R[D[i]]==i for i in range(83))
        configs.append((tuple(D),tuple(mask)))
        for text in known:
            values=[INVENTORY.index(ch) for ch in text]
            for iv in (D[0],D[82]):
                wire=encode(values,D,mask,iv); found,_=decode(wire,R,mask)
                assert found==values==oracle_decode(wire,D,mask)
                assert wire==oracle_encode(values,D,mask,iv)
                assert parse(render(found))==values and encode(parse(render(found)),D,mask,iv)==wire
                assert all(a!=b for a,b in zip(wire,wire[1:])); full+=1
            header=[(7*j+3)%82 for j in range(15)]; whole=header+values
            wire=encode(whole,D,mask,D[0]); found,_=decode(wire,R,mask)
            assert found==whole
            assert encode(parse(render(found[15:])),D,mask,wire[15],15)[1:]==wire[16:]
            assert decode(wire[15:],R,mask,15)[0]==values; body+=1
        values=[0,81,1,80,INVENTORY.index(' '),INVENTORY.index('\u00c4')]
        baseline=encode(values,D,mask,D[0])
        for rank in range(83):
            wire=encode(values,D,mask,D[rank])
            assert [R[c] for c in wire]==[(R[c]+rank)%83 for c in baseline]
            assert decode(wire,R,mask)[0]==values; translations+=1
            p0=(-mask[0])%82; p1=(81-mask[1%len(mask)])%82
            aw=encode([p0,p1],D,mask,D[rank]); assert aw[0]==aw[2] and aw[0]!=aw[1]; aba+=1
        # Complete82 allows every nonhold next label; repeated +1 reaches all83.
        route=encode([(-mask[t%len(mask)])%82 for t in range(83)],D,mask,D[0])
        assert len(set(route))==83
        # Reserved gap does not poison following state/clock; unlike lagged feedback.
        valid=encode([4,9,20,31],D,mask,D[10]); damaged=valid[:]; damaged[1]=damaged[0]
        got,ev=decode(damaged,R,mask)
        assert got[0] is None and got[2:]==[20,31] and ev[1]['t']==1
        assert got==oracle_decode(damaged,D,mask)
    assert len(set(configs))==8
    return {'status':'PASS','before_Eye':True,'nonrepeat_transition_checks':transitions,
            'all82_periodic_masks_action_bijections':82,'known_FI_EN_inventory_empty_full_checks':full,
            'known_carried_boundary_checks':body,'all83_IV_translation_checks':translations,'ABA_controls':aba,
            'all83_label_reach_per_word':8,'reserved_gap_resynchronization':True,'known_key_not_recovery':True}


def prepare(root,out):
    assert not (out/'INPUTS.json').exists(),'Fresh output directory required.'
    out.mkdir(parents=True,exist_ok=True); g=out/'generated'; g.mkdir(exist_ok=True)
    context={rel:pin(root/rel,rel) for rel in READS}
    assert context[PACKET]['bytes']==765762 and context[PACKET]['sha256']==PACKET_SHA
    entries=load(root/PACKET)['keys'][:8]
    assert [e['literal'] for e in entries]==STARTERS and [e['id'] for e in entries]==[f'K{j:04d}' for j in range(1,9)]
    h,guards=helpers(root)
    old=load(root/(OLD_DIR+'RESULT.json'))
    assert old['method']['plaintext_inventory']==INVENTORY
    assert 't<L else p[t-L]' in old['method']['decode']
    checks=fixtures(h,entries)
    configs=[]
    for e in entries:
        K=e['normalized']; D=h['alphabet'](K,'numeric_mixed'); mask=[INVENTORY.index(ch) for ch in K]
        config={'key_id':e['id'],'literal':e['literal'],'normalized':K,'D':D,'R':h['invert'](D),'P':INVENTORY,'mask':mask,'phase0':0}
        config['tuple_sha256']=hashlib.sha256(json.dumps({k:config[k] for k in ['D','P','mask','phase0']},sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        configs.append(config)
    assert len({c['tuple_sha256'] for c in configs})==8
    save(g/'CONFIGS.json',configs); save(g/'FIXTURES.json',checks)
    (g/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    (g/'KEYWORD_HELPER_SOURCE.py').write_bytes((root/HELPER).read_bytes())
    source=pin(Path(__file__),'scripts/tier1_periodic_mask_gap.py')
    inp={'date':DATE,'tier':1,'owned_paths':['scripts/tier1_periodic_mask_gap.py','results/tier1_periodic_mask_gap_20261011/**'],
         'exact_read_allowlist':READS+['data/derived/messages.json after fixtures only'],
         'input_manifest':context,'guarded_pure_helper_functions':['normalize','alphabet','invert'],
         'guarded_AST_sha256':guards,'keyword_subset':entries,'method':METHOD,'fixtures':checks,
         'duplicate_preflight':{'exact_prior_execution_found':False,'ledger_scope':'Exact current periodic-mask row queued0 executions; prior8-word plaintext-feedback uses primer then p[t-L].',
            'map_scope':'Periodic substitution/rotor nodes are label-at-phase maps, not gap feedback; interval-width39 does not cover full82 actions.',
            'source_difference':'Only mask schedule changes from lagged feedback to keyword repetition; sortedP82 and numeric_mixed83 unchanged.',
            'novelty_claim':False,'earlier_read_output_truncation':'Initial authorized source/receipt print was truncated; exact required inventory/recurrence and row summary subsequently read in targeted output.'},
         'execution_source':source,'source_locked_before_Eye':True,'dependencies':'Python3 standard library only','random_seeds':[],
         'regeneration':'See REGEN.md; prepare fixtures before run; read and mark every key before finalize.',
         'all_nine_previously_public_not_blind':True}
    save(out/'INPUTS.json',inp)
    print(json.dumps({'prepared_keys':8,'unique_configs':8,'fixtures':checks,'execution_source':source}))


def run(root,out):
    inp=load(out/'INPUTS.json'); g=out/'generated'
    assert not (g/'TRANSCRIPTS.json').exists(),'One actual run only.'
    assert pin(Path(__file__))['sha256']==inp['execution_source']['sha256']
    assert (g/'EXECUTED_SOURCE.py').read_bytes()==Path(__file__).read_bytes()
    assert pin(root/HELPER)['sha256']==HELPER_SHA and pin(root/PACKET)['sha256']==PACKET_SHA
    assert load(g/'FIXTURES.json')['status']=='PASS'
    configs=load(g/'CONFIGS.json')
    # First actual candidate message access, after saved supplied-key controls.
    ep=root/'data/derived/messages.json'; receipt=pin(ep,'data/derived/messages.json')
    assert receipt['sha256']==EYE_SHA and receipt['bytes']==834847
    messages=load(ep)['messages']; assert len(messages)==9
    inp['Eye_input']=receipt; save(out/'INPUTS.json',inp)
    records=[]; counts=[]; totals=Counter()
    for config in configs:
        D=config['D']; R=config['R']; mask=config['mask']; subtotal=Counter()
        for name,m in messages.items():
            cipher=m['values']; assert len(cipher)>=16 and all(0<=c<83 for c in cipher)
            values,events=decode(cipher,R,mask); assert values==oracle_decode(cipher,D,mask)
            header=values[:15]; body=values[15:]
            text=render(values); bt=render(body)
            full=None if any(p is None for p in values) else encode(parse(text),D,mask,cipher[0])==cipher
            carried=None if any(p is None for p in body) else encode(parse(bt),D,mask,cipher[15],15)[1:]==cipher[16:]
            assert full is not False and carried is not False
            # Explicit gaps may replay reserved0, but this is not ordinary plaintext validation.
            replay=[cipher[0]]; pos=R[cipher[0]]
            for ev in events:
                pos=(pos+ev['distance'])%83; replay.append(D[pos])
            assert replay==cipher
            rec={'key_id':config['key_id'],'message':name,'metadata_c0':cipher[0],'FULL':text,'HEADER15':render(header),'BODY':bt,
                 'full_slot_count':len(values),'body_slot_count':len(body),
                 'UNKNOWN_full_cipher_positions':[e['cipher_index'] for e in events if e['p'] is None],
                 'ordinary_full_reencrypt':full,'ordinary_carried_body_reencrypt':carried,'numeric_wire_replay':True,
                 'body_previous_cipher_c15':cipher[15],'body_event_phase':15%len(mask)}
            assert rec['HEADER15']+rec['BODY']==rec['FULL']
            records.append(rec)
            subtotal.update({'outputs':1,'full_slots':len(values),'body_slots':len(body),'header_slots':15,
                'UNKNOWN_slots':len(rec['UNKNOWN_full_cipher_positions']),
                'UNKNOWN_body_slots':sum(p is None for p in body),'ordinary_full_checks':full is True,
                'ordinary_carried_body_checks':carried is True,'numeric_wire_checks':1})
        counts.append({'key_id':config['key_id'],'literal':config['literal'],'tuple_sha256':config['tuple_sha256'],**dict(subtotal)})
        totals.update(subtotal)
    save(g/'TRANSCRIPTS.json',records); save(g/'INSPECTION.json',{'read_keys':[],'read_message_pairs':[],'batches':[],'coherent_passages':0})
    result={'date':DATE,'tier':1,'status':'UNCLEAR - manual inspection pending','family':'periodic keyword mask on83 nonzero gap carrier',
            'candidate_keys':8,'new_literal_pairs':8,'unique_models':8,'aliases':0,'capacity_skips':0,'rules_per_key':1,
            'counts':dict(totals),'per_key':counts,'fixtures':inp['fixtures'],'execution_source':inp['execution_source'],
            'method':METHOD,'source_edits_after_Eye':False,'nulls':0,'p_value':None,'Eye_input':receipt}
    save(out/'RESULT.json',result); print(json.dumps({'counts':dict(totals),'actual_executed_pairs':8,'outputs':len(records)}))


def read(out,start,stop):
    assert 0<=start<stop<=8
    configs=load(out/'generated/CONFIGS.json'); records=load(out/'generated/TRANSCRIPTS.json')
    for cfg in configs[start:stop]:
        print('\nKEY',cfg['key_id'],repr(cfg['literal']))
        subset=[x for x in records if x['key_id']==cfg['key_id']]; assert len(subset)==9
        for rec in subset:
            print(rec['message'],'HEADER15|BODY = exact FULL:')
            print(rec['HEADER15']+'|'+rec['BODY'])
            print('UNKNOWN cipher positions:',rec['UNKNOWN_full_cipher_positions'],'ordinary full/body:',rec['ordinary_full_reencrypt'],rec['ordinary_carried_body_reencrypt'])
    print('END COMPLETE KEYS',start,stop)


def mark(out,start,stop):
    assert 0<=start<stop<=8
    configs=load(out/'generated/CONFIGS.json'); ins=load(out/'generated/INSPECTION.json')
    records=load(out/'generated/TRANSCRIPTS.json')
    ids=[c['key_id'] for c in configs[start:stop]]
    assert not set(ids).intersection(ins['read_keys'])
    ins['read_keys']+=ids
    ins['read_message_pairs'] += [[x['key_id'],x['message']] for x in records if x['key_id'] in ids]
    ins['batches'].append({'start_inclusive':start,'stop_exclusive':stop,'outputs':9*(stop-start),
                           'assessment':'Actually read all FULL/header15/carried-body strings, preserving case/punctuation/spacing/UNKNOWN.0 sustained coherent FI/EN; chance fragments not SIGNAL.'})
    save(out/'generated/INSPECTION.json',ins); print('MARKED KEYS',len(ins['read_keys']))


def finalize(out):
    r=load(out/'RESULT.json'); ins=load(out/'generated/INSPECTION.json'); configs=load(out/'generated/CONFIGS.json')
    r['status']='NOTHING - all72 outputs read;0 sustained coherent FI/EN' if len(ins['read_keys'])==8 else 'UNCLEAR - some outputs unread'
    r.update({'manually_read_keys':len(ins['read_keys']),'manually_read_full_outputs':len(ins['read_message_pairs']),
              'manually_read_header15_outputs':len(ins['read_message_pairs']),'manually_read_body_outputs':len(ins['read_message_pairs']),
              'coherent_passages':0,'inspected_ids':ins['read_keys'],'unread_ids':[c['key_id'] for c in configs if c['key_id'] not in ins['read_keys']],
              'limit':'Negative only this one rule/eight supplied words; not a family exclusion. Complete82 validity and roundtrip are expected, not recovery.'})
    r['generated_manifest']={'generated/'+n:pin(out/'generated'/n,'generated/'+n) for n in ['EXECUTED_SOURCE.py','KEYWORD_HELPER_SOURCE.py','CONFIGS.json','FIXTURES.json','TRANSCRIPTS.json','INSPECTION.json']}
    lines=['# Periodic mask gap supplied-key rows','','One independent keyword per row, one fixed rule. c0 metadata; header15/carried body. No scoring/nulls.','','|Literal key|Expected|Test|Numbers|Tier1 result|','|---|---|---|---|---|']
    for x in r['per_key']:
        read_status='NOTHING: all9 outputs read,0 coherent' if x['key_id'] in ins['read_keys'] else 'UNCLEAR: computed, unread'
        lines.append(f"|{x['key_id']} {x['literal']}|Sustained coherent FI/EN|Periodic P82 mask/nonzero83 gaps; one word|9 outputs; {x['UNKNOWN_slots']} UNKNOWN; ordinary full/body {x['ordinary_full_checks']}/{x['ordinary_carried_body_checks']}|{read_status}|")
    (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    save(out/'RESULT.json',r); print(json.dumps({'status':r['status'],'read_outputs':r['manually_read_full_outputs'],'counts':r['counts']}))


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,default=Path('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle'))
    ap.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1]/'results/tier1_periodic_mask_gap_20261011')
    ap.add_argument('--stage',choices=['prepare','run','read','mark','finalize'],required=True)
    ap.add_argument('--start',type=int,default=0); ap.add_argument('--stop',type=int,default=8)
    a=ap.parse_args()
    if a.stage=='prepare':prepare(a.root.resolve(),a.out.resolve())
    elif a.stage=='run':run(a.root.resolve(),a.out.resolve())
    elif a.stage=='read':read(a.out.resolve(),a.start,a.stop)
    elif a.stage=='mark':mark(a.out.resolve(),a.start,a.stop)
    else:finalize(a.out.resolve())


if __name__=='__main__':
    main()
