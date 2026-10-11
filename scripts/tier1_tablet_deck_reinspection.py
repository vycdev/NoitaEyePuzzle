#!/usr/bin/env python3
"""Reconstruct twelve already-computed full deck cases for language inspection.

No new cipher/key trial or framed rule. Original full endpoint-deck algorithm,
not the later cyclic-channel IV convention. Only pure pinned AST definitions
execute; original CLI, source readers, templates and fitting are not invoked.
"""
import argparse
import ast
import gzip
import hashlib
import json
from pathlib import Path
import re
import string
import unicodedata

ROOT_DEFAULT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT_REL = Path('results/tier1_tablet_deck_reinspection_20261010')
OLD_REL = Path('results/tier1_printable_keyword_deck_20261010')
POOL_REL = Path('results/tier1_tablet_phrase_keys_20261010')
IDS = ['K0846','K0919','K0929','K0937','K0960','K0989','K1016','K1061','K1088','K1098','K1138','K1169']
SETTING = {'deck':'numericmix','order':'canonical','depth':0,'frame':'full'}
OLD_SHA = '5923919a12215133857f96c7ca77b84a366528b9e7a289e2fccbad4fe19e3d0c'
AUTO_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
POOL_SHA = '3a9ff8acb2abc3c4df13e42c363235b440adc5bb7d97aec41a3932c7b7919a29'
COUNT_SHA = '928c05801442f60d8d285bb8427432370cfa6c0f5a581e6746c2af7ed346163c'
SELECT_SHA = 'd463bb5109eb6ff9c4d4379737703f85892dbac10cff0d45518589812ac54950'
TEXT_SHA = 'f31d148d86bbae77565b2911a3994587e02765a29e8be793e2f7071a7709d054'
MESSAGES_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
DOCS = ['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json']
CORE = ['events','invalid_events','invalid_positions_and_ranks','all_valid','exact_reencryption']


def sha(b): return hashlib.sha256(b).hexdigest()


def pin(p, rel=None):
    b=p.read_bytes()
    return {'path':str(p),'relative':rel,'bytes':len(b),'sha256':sha(b),'lf_normalized_sha256':sha(b.replace(b'\r\n',b'\n'))}


def write_json(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


def write_text(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s,encoding='utf-8',newline='\n')


def load_definitions(root):
    old=root/'scripts/tier1_printable_keyword_deck.py'
    auto=root/'scripts/tier1_keyword_autokey.py'
    sources={};functions={};ns={'string':string,'unicodedata':unicodedata}
    for p,expected,names,constants in [(old,OLD_SHA,{'plaintext_order','encrypt','decrypt'},{'PUNCTUATION','INVENTORY','CANONICAL','UNKNOWN'}),
                                      (auto,AUTO_SHA,{'normalize','alphabet'},set())]:
        b=p.read_bytes();assert sha(b.replace(b'\r\n',b'\n'))==expected
        s=b.decode('utf-8');tree=ast.parse(s);nodes=[]
        for n in tree.body:
            if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in constants:
                nodes.append(n)
            elif isinstance(n,ast.FunctionDef) and n.name in names:
                assert not n.decorator_list
                assert not any(isinstance(x,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal)) for x in ast.walk(n))
                nodes.append(n)
                functions[n.name]=sha(ast.get_source_segment(s,n).replace('\r\n','\n').encode('utf-8'))
        assert {n.name for n in nodes if isinstance(n,ast.FunctionDef)}==names
        assert {n.targets[0].id for n in nodes if isinstance(n,ast.Assign)}==constants
        exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p)+':guarded_pure_definitions','exec'),ns)
        sources[p.name]=pin(p)
    assert len(ns['CANONICAL'])==len(set(ns['CANONICAL']))==82
    return ns,sources,functions


def source_pool(root):
    p=root/POOL_REL/'generated/KEYS.json';b=p.read_bytes()
    assert len(b)==115657 and sha(b)==POOL_SHA
    j=json.loads(b);assert [k['id'] for k in j['keys']]==IDS
    return j['keys'],j


def saved_records(root):
    p=root/OLD_REL/'generated/case_counts.jsonl.gz';b=p.read_bytes()
    assert len(b)==1970377 and sha(b)==COUNT_SHA
    found={k:[] for k in IDS}
    with gzip.open(p,'rt',encoding='utf-8') as f:
        for line in f:
            x=json.loads(line)
            if x['key_id'] in found and x['setting']==SETTING:found[x['key_id']].append(x)
    assert all(len(v)==1 for v in found.values()),'STOP: missing/ambiguous original config record'
    records=[found[k][0] for k in IDS]
    # No unselected plaintext exists in this metadata stream; filter only12.
    assert all('plaintext' not in m for x in records for m in x['messages'])
    return records


def carried_state(cards,deck):
    state=deck[:]
    for card in cards:
        state.insert(0,state.pop(state.index(card)))
    return state


def independent_oracle(cards,deck,order,unknown):
    # Rank by last-seen timestamp plus untouched original order, independent
    # of the decoder's evolving list-pop implementation.
    last={};out=[];invalid=[]
    for t,card in enumerate(cards):
        state=sorted(last,key=last.get,reverse=True)+[c for c in deck if c not in last]
        rank=state.index(card)
        out.append(order[rank-1] if rank else unknown)
        if rank==0:invalid.append({'index':t,'card':card,'observed_rank':0})
        last[card]=t
    return ''.join(out),invalid


def controls(ns,keys):
    order=ns['CANONICAL'];enc=ns['encrypt'];dec=ns['decrypt'];unknown=ns['UNKNOWN']
    samples=['','A','AA','AAA','The eyes reveal the world! Noita?',
             'Noita ja Kolmisilm\u00e4. \u00c4\u00e4 \u00d6\u00f6 \u00c5\u00e5',order,
             order[-1]*16+'NOITA AND KALEVALA.']
    checks=oracle=body=diff=empty=hold=span=0
    decks=[]
    for k in keys:
        word=k['normalized'];assert ns['normalize'](k['literal'])==word
        deck=ns['alphabet'](word,'numeric_mixed')
        # Explicit equivalence of pinned autokey numeric_mixed and old
        # numericmix construction; source/template readers never execute.
        prefix=list(dict.fromkeys(ord(c)%83 for c in word))
        assert deck==prefix+[i for i in range(83) if i not in prefix]
        assert sorted(deck)==list(range(83))
        assert ns['plaintext_order'](word,'canonical')==order
        decks.append(tuple(deck))
        for text in samples:
            cards=enc(text,deck,order,0);d=dec(cards,deck,order,0)
            assert d['plaintext']==text and d['invalid_events']==0
            assert d['exact_reencryption'] is (True if cards else None)
            assert enc(text,deck,order,0)==cards and all(a!=b for a,b in zip(cards,cards[1:]))
            checks+=1;empty+=not cards
            ot,oi=independent_oracle(cards,deck,order,unknown)
            assert (ot,oi)==(d['plaintext'],d['invalid_positions_and_ranks']);oracle+=1
            if len(cards)>=16:
                state=carried_state(cards[:16],deck)
                assert enc(text[16:],state,order,0)==cards[16:]
                assert dec(cards[16:],state,order,0)['plaintext']==text[16:]
                body+=1
                diff+=dec(cards[16:],deck,order,0)['plaintext']!=text[16:]
        bad=[deck[0],deck[1],deck[1]];d=dec(bad,deck,order,0)
        assert d['invalid_positions_and_ranks']==[{'index':0,'card':deck[0],'observed_rank':0},{'index':2,'card':deck[1],'observed_rank':0}]
        assert d['exact_reencryption'] is None and d['plaintext'][0]==unknown
        assert independent_oracle(bad,deck,order,unknown)==(d['plaintext'],d['invalid_positions_and_ranks']);hold+=1
        cycle=enc(order[-1]*83,deck,order,0);assert sorted(cycle)==list(range(83));span+=1
    assert diff>0
    return {'status':'PASS before messages.json access in this reinspection',
            'known_key_full_roundtrips_reset_noadj_checks':checks,'independent_recency_oracle_checks':oracle,
            'carried_state_body_roundtrips':body,'known_text_body_reset_differs_cases':diff,
            'empty_checks':empty,'initial_hold_repeat_UNKNOWN_checks':hold,'all83_far_endpoint_cycles':span,
            'literal_source_keys':12,'distinct_derived_initial_decks':len(set(decks)),
            'scope':'Known supplied-key implementation controls; no unknown-key recovery/blinding/unseen-text power.'}


def commands():
    return {'mechanical':['python scripts/tier1_tablet_deck_reinspection.py --root-inputs <ROOT> --prepare',
                          'python scripts/tier1_tablet_deck_reinspection.py --root-inputs <ROOT> --run'],
            'manual':'Read all108 FULL outputs including16 decoded headers; only if no coherent passage, use --record-no-coherent.',
            'dependencies':'Python3 standard library only; no randomness, scorer, null or fitting.'}


def prepare(root,out):
    ns,sources,defs=load_definitions(root);keys,pool=source_pool(root)
    oldi=json.loads((root/OLD_REL/'INPUTS.json').read_text(encoding='utf-8'))
    assert ns['CANONICAL']==oldi['protocol']['inventory_canonical_increasing_Unicode']
    selected_path=root/OLD_REL/'generated/selected_transcripts.json';b=selected_path.read_bytes()
    assert len(b)==231761 and sha(b)==SELECT_SHA
    selected=json.loads(b);assert not any(x['key_id'] in IDS for x in selected['cases'])
    text_path=root/OLD_REL/'generated/selected_transcripts.txt';b=text_path.read_bytes()
    assert len(b)==37326 and sha(b)==TEXT_SHA
    records=saved_records(root)
    fixture=controls(ns,keys)
    src=Path(__file__).resolve()
    allow=DOCS+['scripts/tier1_printable_keyword_deck.py','scripts/tier1_keyword_autokey.py','data/derived/messages.json']+[str(OLD_REL/x).replace('\\','/') for x in ['INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md','generated/case_counts.jsonl.gz','generated/selected_transcripts.json','generated/selected_transcripts.txt']]+[str(POOL_REL/x).replace('\\','/') for x in ['INPUTS.json','RESULT.json','generated/KEYS.json']]
    pins=[pin(root/x,x) for x in allow if x!='data/derived/messages.json']
    inp={'date':'2026-10-10','activity':'reconstruction and first language inspection of already-computed outputs',
         'new_cipher_family_literal_key_trials':0,'new_framed_rules':0,'owned_paths':['scripts/tier1_tablet_deck_reinspection.py',str(OUT_REL).replace('\\','/')+'/**'],
         'exact_allowlist':allow,'input_pins':pins,'guarded_sources':sources,'guarded_definitions_sha256':defs,
         'guard_scope':'Only original plaintext_order/encrypt/decrypt and PUNCTUATION/INVENTORY/CANONICAL/UNKNOWN plus autokey normalize/alphabet. No original CLI, load_template, source/context reader, import or unlisted transitive read.',
         'recipe_spelling':'Saved numericmix maps to pinned autokey alphabet(normalized_keyword,numeric_mixed). Both are deduplicated Unicode ordinal mod83 then untouched labels0..82; independent recipe/known-key checks passed.',
         'original_setting':SETTING,'selected_key_ids':IDS,
         'source_keys':[{'id':k['id'],'literal':k['literal'],'normalized_sha256':k['normalization_sha256'],'origins':k['origins']} for k in keys],
         'source_provenance':{'source_packet_sha256':POOL_SHA,'draft_not_final_localization':pool['draft_not_final_localization'],'selector':pool['selector'],'limit':'Source-authored orb/tablet draft quotations supply whole literal keys; they do not authenticate an Eye cipher/key derivation.'},
         'prior_inspection_skip':{'target_case_overlap':0,'prior_selected_cases':len(selected['cases']),'basis':'Pinned original selected-case metadata, not payload reading.'},
         'saved_case_selection':[{'key_id':x['key_id'],'setting':x['setting'],'unique_match_count':1,'saved_case_record_sha256':sha(json.dumps(x,sort_keys=True,separators=(',',':')).encode('utf-8')),'events':x['events'],'UNKNOWN':x['UNKNOWN'],'all_valid_messages':x['all_valid_messages']} for x in records],
         'pre_messages_controls':fixture,'messages':{'relative':'data/derived/messages.json','access':'Not opened/read/hashed in prepare stage'},
         'framing':'Original full deck model decodes every card INCLUDING c0. All16 decoded header slots retained; body display is full[16:] with carried deck. This is not an initial-IV channel or old body16 reset variant.',
         'validation':'Compare saved events/UNKNOWN/validity/invalid positions/exact-reencryption metadata for all108 messages and12 cases. Literal full/body reencryption only valid corresponding plaintexts; UNKNOWN wire state replay never validates plaintext.',
         'success':'Substantive coherent Finnish/English, preserving original case/punctuation/UNKNOWN and exact plaintext reencryption; chance fragments and validity insufficient.',
         'limits':['No new trial/settings/key/corpus/source audit, solver, score, p-value/null, freeze/reviewer/map entry or general exclusion.',
                   'All-nine public ciphertext and saved derived metadata previously exposed; not a new/blind holdout.',
                   'Only12 previously computed config records reconstructed; other keys/rules/frames remain uninspected here.'],
         'executed_source':pin(src),'regeneration':commands()}
    write_json(out/'INPUTS.json',inp);write_json(out/'generated/SAVED_CASE_METADATA.json',records)
    write_text(out/'generated/EXECUTED_SOURCE.py.txt',src.read_text(encoding='utf-8'))
    print(json.dumps({'stage':'PREPARED_NO_MESSAGES_ACCESS','setting':SETTING,'unique_saved_records':12,'controls':fixture},ensure_ascii=True))


def manifest(out):
    return [pin(out/'generated'/x,'generated/'+x) for x in ['EXECUTED_SOURCE.py.txt','SAVED_CASE_METADATA.json','TRANSCRIPTS.json','TRANSCRIPTS.txt']]


def trial_rows(result):
    lines=['# Tablet complete82 deck output reinspection','',
           'ZERO new cipher/key trials and ZERO new framed rules. These twelve numericmix/canonical/depth0/full cases were previously computed but unread. One supplied whole source-draft quotation per original literal key. Original full model decodes c0; body display carries state after sixteen decoded headers.','',
           '| Reinspected original ID | Original setting | Saved metadata match | Full/body plaintext re-encryption | Full outputs read | Result |',
           '| --- | --- | --- | --- | ---: | --- |']
    for row in result['rows']:
        status='NOTHING in all9 full outputs: no coherent passage.' if result['manual_inspection']['complete'] else 'UNCLEAR: reconstructed; manual inspection pending.'
        lines.append(f"| {row['key_id']} | numericmix / canonical /0 /full | 1 unique case;9/9 messages exact | {row['full_valid_literal_reencryptions']}/9 full;{row['body_valid_literal_reencryptions']}/9 carried body | {9 if result['manual_inspection']['complete'] else 0} | {status} |")
    return '\n'.join(lines)+'\n'


def run(root,out):
    inp=json.loads((out/'INPUTS.json').read_text(encoding='utf-8'))
    assert inp['messages']['access']=='Not opened/read/hashed in prepare stage'
    assert inp['executed_source']['sha256']==sha(Path(__file__).read_bytes())
    assert inp['pre_messages_controls']['status']=='PASS before messages.json access in this reinspection'
    ns,_,_=load_definitions(root);keys,_=source_pool(root)
    records=json.loads((out/'generated/SAVED_CASE_METADATA.json').read_text(encoding='utf-8'))
    # First direct Eye-input read occurs here, after all fixed-rule controls.
    mp=root/'data/derived/messages.json';b=mp.read_bytes();assert len(b)==834847 and sha(b)==MESSAGES_SHA
    messages=json.loads(b)['messages'];assert list(messages)==['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    payloads=[];summary=[];lines=[];order=ns['CANONICAL'];unknown=ns['UNKNOWN']
    for k,saved in zip(keys,records):
        assert k['id']==saved['key_id'] and saved['setting']==SETTING
        deck=ns['alphabet'](k['normalized'],'numeric_mixed')
        prior={x['message']:x for x in saved['messages']}
        row={'key_id':k['id'],'original_setting':SETTING,'saved_record_match_count':1,'messages':9,'metadata_messages_matched':0,'events':0,'body_slots':0,'UNKNOWN_full':0,'UNKNOWN_body':0,'full_valid_literal_reencryptions':0,'body_valid_literal_reencryptions':0}
        lines.extend([f"KEY {k['id']} - whole normalized source-draft quotation",'ORIGINAL SETTING: numericmix/canonical/depth0/full'])
        key_out=[]
        for mid,m in messages.items():
            cards=m['values'];assert all(type(c)is int and 0<=c<83 for c in cards)
            d=ns['decrypt'](cards,deck,order,0)
            assert all(d[x]==prior[mid][x] for x in CORE),'STOP: reconstructed original message metadata mismatch'
            text=d['plaintext'];body=text[16:]
            state=carried_state(cards[:16],deck)
            full_exact=ns['encrypt'](text,deck,order,0)==cards if d['all_valid'] else None
            body_valid=bool(body) and unknown not in body
            body_exact=ns['encrypt'](body,state,order,0)==cards[16:] if body_valid else None
            assert full_exact is d['exact_reencryption']
            assert body_exact is True if body_valid else body_exact is None
            outrec={'key_id':k['id'],'message':mid,'plaintext':text,'header16':text[:16],'body16_carried':body,
                    'events':len(cards),'UNKNOWN':d['invalid_events'],'invalid_positions_and_ranks':d['invalid_positions_and_ranks'],
                    'saved_metadata_exact':True,'full_valid_literal_reencryption':full_exact,'body_valid_literal_reencryption':body_exact,
                    'body_UNKNOWN':body.count(unknown)}
            key_out.append(outrec)
            lines.extend([f"MESSAGE {mid}; full={len(text)} body={len(body)} UNKNOWN={d['invalid_events']}; full/body literal exact={full_exact}/{body_exact}",
                          'FULL: '+json.dumps(text,ensure_ascii=False),'HEADER16: '+json.dumps(text[:16],ensure_ascii=False),'BODY CARRIED: '+json.dumps(body,ensure_ascii=False),''])
            row['metadata_messages_matched']+=1;row['events']+=len(cards);row['body_slots']+=len(body)
            row['UNKNOWN_full']+=d['invalid_events'];row['UNKNOWN_body']+=body.count(unknown)
            row['full_valid_literal_reencryptions']+=full_exact is True;row['body_valid_literal_reencryptions']+=body_exact is True
        assert row['events']==saved['events'] and row['UNKNOWN_full']==saved['UNKNOWN']
        assert row['full_valid_literal_reencryptions']==saved['all_valid_messages']
        assert (row['full_valid_literal_reencryptions']==9)==saved['all_nine_valid']
        payloads.extend(key_out);summary.append(row)
    write_json(out/'generated/TRANSCRIPTS.json',payloads);write_text(out/'generated/TRANSCRIPTS.txt','\n'.join(lines)+'\n')
    totals={x:sum(row[x] for row in summary) for x in ['messages','metadata_messages_matched','events','body_slots','UNKNOWN_full','UNKNOWN_body','full_valid_literal_reencryptions','body_valid_literal_reencryptions']}
    result={'date':'2026-10-10','activity':'prior-output exact-rule reconstruction and bounded language inspection','status':'UNCLEAR: all108 full outputs awaiting manual assessment',
            'new_cipher_family_literal_key_trials':0,'new_framed_rules':0,'previously_computed_cases_reconstructed':12,'distinct_literal_keys_reinspected':12,
            'original_setting':SETTING,'totals':totals,'rows':summary,'controls':inp['pre_messages_controls'],
            'manual_inspection':{'complete':False,'full_outputs_read':0,'keys_read':0,'coherent_passages':None,'criterion':inp['success']},
            'limits':inp['limits'],'source_provenance':inp['source_provenance'],'generated_manifest':manifest(out),'regeneration':commands()}
    inp['messages']=pin(mp,'data/derived/messages.json');inp['messages']['access']='Only after recorded known-key controls in this activity; no blinding claim.'
    inp['generated_manifest']=result['generated_manifest']
    write_json(out/'INPUTS.json',inp);write_json(out/'RESULT.json',result);write_text(out/'KEY_TRIAL_ROWS.md',trial_rows(result))
    print(json.dumps({'stage':'RECONSTRUCTED_PRIOR_CASES','totals':totals,'new_trials':0,'new_framed_rules':0},ensure_ascii=True))


def assess(out):
    r=json.loads((out/'RESULT.json').read_text(encoding='utf-8'))
    for x in r['generated_manifest']:
        b=(out/x['relative']).read_bytes();assert len(b)==x['bytes'] and sha(b)==x['sha256']
    assert r['totals']['messages']==108 and r['totals']['metadata_messages_matched']==108
    r['status']='NOTHING in108 full outputs: no substantive coherent Finnish/English'
    r['manual_inspection']={'complete':True,'full_outputs_read':108,'keys_read':12,'coherent_passages':0,
                            'scope':'Every selected full plaintext read, including first16 decoded header slots; original case/punctuation/UNKNOWN preserved.',
                            'method':'Read all pinned reconstructed transcripts without language scorer/filter/ranking; chance fragments/validity insufficient.',
                            'criterion':'Substantive coherent English/Finnish under original fixed rule, with literal plaintext reencryption.'}
    write_json(out/'RESULT.json',r);write_text(out/'KEY_TRIAL_ROWS.md',trial_rows(r))
    print(json.dumps({'stage':'MANUAL_ASSESSMENT_RECORDED','read':108,'coherent':0,'new_trials':0,'new_framed_rules':0}))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root-inputs',type=Path,default=ROOT_DEFAULT);p.add_argument('--out',type=Path)
    g=p.add_mutually_exclusive_group(required=True);g.add_argument('--prepare',action='store_true');g.add_argument('--run',action='store_true');g.add_argument('--record-no-coherent',action='store_true')
    a=p.parse_args();out=a.out or Path(__file__).resolve().parents[1]/OUT_REL
    if a.prepare:prepare(a.root_inputs,out)
    elif a.run:run(a.root_inputs,out)
    else:assess(out)


if __name__=='__main__':main()
