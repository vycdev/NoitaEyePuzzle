"""Keyword-supplied conjugated ciphertext-autokey attempts; no key fitting.

--prepare creates the shared source-provenanced KEYS packet without Eye access.
--run uses that fixed packet; literal reserved outputs remain UNKNOWN slots.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct
import time
import unicodedata

ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK=Path(__file__).resolve().parents[1]
OUT=WORK/'results/tier1_keyword_autokey_20261010'
ALPHABET='ABCDEFGHIJKLMNOPQRSTUVWXYZ \u00c5\u00c4\u00d6'
STARTERS=['lumikki','Kolmisilm\u00e4','Noita','Sampo','Kalevala','V\u00e4in\u00e4m\u00f6inen','Ilmarinen','Louhi']
MEMBERS=['data/scripts/gun/gun_actions.lua','data/materials.xml','data/biome/_biomes_all.xml','data/scripts/biomes/orbrooms/orb_plan.txt']
PRIORS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','notes/LORE_CLUES.md','notes/DEV_STATEMENTS.md','data/research-map.json',
        'results/tier1_mythology_sources_20261010/INPUTS.json','results/tier1_mythology_sources_20261010/RESULT.json',
        'results/tier1_orb_plan_20261010/INPUTS.json','results/tier1_orb_plan_20261010/RESULT.json',
        'results/tier1_game_codebooks_20261010/INPUTS.json','results/tier1_game_codebooks_20261010/RESULT.json',
        'scripts/tier1_game_codebooks.py']
FAMILY='one-key conjugated ciphertext-autokey F83'


def sha(data):return hashlib.sha256(data).hexdigest()


def receipt(p):
    d=p.read_bytes();return dict(path=str(p),bytes=len(d),sha256=sha(d))


def write(p,value,compact=False):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,ensure_ascii=False,indent=None if compact else 2,separators=(',',':') if compact else None)+'\n',encoding='utf-8',newline='\n')


def normalize(key):
    return ' '.join(unicodedata.normalize('NFC',unicodedata.normalize('NFC',key).upper()).split())


def source_helpers():
    p=ROOT/'scripts/tier1_game_codebooks.py';tree=ast.parse(p.read_text('utf-8'))
    needed={'wak_index','lua_uncomment','lua_records','xml_tags'}
    nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in needed]
    assert {x.name for x in nodes}==needed
    ns={'re':re,'Counter':Counter,'struct':struct}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p)+' [guarded source-only definitions]','exec'),ns)
    return ns


def tablet_blocks(s):
    s=s.lstrip('\ufeff').replace('\r','')
    heads=list(re.finditer(r'(?m)^Orb(?:room)?\s+(\d+)\b[^\n]*',s));out=[]
    assert [int(m[1]) for m in heads]==[7,3,0,1,4,10,8,9,6,5,2]
    for j,m in enumerate(heads):
        body=s[m.end():heads[j+1].start() if j+1<len(heads) else len(s)]
        body=re.split(r'(?m)^\s*---+\s*$',body,maxsplit=1)[0]
        parts=re.split(r'(?m)^\s*\*\)\s*vaihtoehto[^\n]*\n',body,maxsplit=1)
        for variant,text in zip(['primary','explicit_alternative'],parts):
            lines=[]
            for line in text.splitlines():
                t=line.strip()
                if not t or t.startswith(('/','[','*')) or t.startswith('Teksti?') or re.fullmatch(r'\d+\)',t) or re.fullmatch(r'[\d,\s]+',t):continue
                lines.append(t)
            quote=' '.join(lines).strip().strip('"')
            if quote:out.append(dict(orb=int(m[1]),variant=variant,quotation=quote))
    assert len(out)==12
    return out


def prepare():
    old=json.loads((ROOT/'results/tier1_game_codebooks_20261010/INPUTS.json').read_text('utf-8'))
    orb=json.loads((ROOT/'results/tier1_orb_plan_20261010/INPUTS.json').read_text('utf-8'))
    priors={n:receipt(ROOT/n) for n in PRIORS}
    inputs=dict(family=FAMILY,phase='Exact4-member source allowlist before source extraction; no Eye access.',
                prior_receipts=priors,archive=old['archive'],payload_allowlist=MEMBERS,Eye_input_read=False,
                exact_read_allowlist=[str(ROOT/x) for x in PRIORS]+[old['archive']['path'],str(ROOT/'data/derived/messages.json')])
    write(OUT/'INPUTS.json',inputs)
    p=Path(old['archive']['path']);raw=p.read_bytes();assert sha(raw)==old['archive']['sha256']
    h=source_helpers();idx=h['wak_index'](raw);assert len(idx)==12144
    texts={};member_receipts={}
    for name in MEMBERS:
        o,n=idx[name];data=raw[o:o+n]
        expected=orb['asset'] if name==MEMBERS[-1] else old['source_assets'][name]
        assert len(data)==expected['bytes'] and sha(data)==expected['sha256']
        texts[name]=data.decode('utf-8-sig');member_receipts[name]=dict(bytes=n,sha256=sha(data),offset=o)
    keys=[];by_normal={}
    def add(literal,origin):
        norm=normalize(literal)
        if not norm:return
        if norm not in by_normal:
            by_normal[norm]=len(keys)
            keys.append(dict(id=f'K{len(keys)+1:04d}',literal=literal,normalized=norm,normalization_sha256=sha(norm.encode('utf-8')),
                             Unicode_ordinals=[ord(c) for c in norm],ordinal_mod83=[ord(c)%83 for c in norm],literal_aliases=[],origins=[]))
        item=keys[by_normal[norm]]
        if literal not in item['literal_aliases']:item['literal_aliases'].append(literal)
        if origin not in item['origins']:item['origins'].append(origin)
    for n,key in enumerate(STARTERS):add(key,dict(kind='explicit_user_starter',ordinal=n))
    records=h['lua_records'](texts[MEMBERS[0]],'actions','name');assert len(records)==307
    for n,r in enumerate(records):add(r['id'],dict(kind='October_spell_ID',member=MEMBERS[0],field='id',declaration_index=n,member_sha256=member_receipts[MEMBERS[0]]['sha256']))
    materials=[r for r in h['xml_tags'](texts[MEMBERS[1]],'CellData(?:Child)?') if 'name' in r];assert len(materials)==389
    for n,r in enumerate(materials):add(r['name'],dict(kind='October_material_name',member=MEMBERS[1],field='name',declaration_index=n,member_sha256=member_receipts[MEMBERS[1]]['sha256']))
    biomes=[r for r in h['xml_tags'](texts[MEMBERS[2]],'Biome') if 'biome_filename' in r];assert len(biomes)==144
    for n,r in enumerate(biomes):add(r['biome_filename'],dict(kind='October_biome_literal_filename',member=MEMBERS[2],field='biome_filename',declaration_index=n,member_sha256=member_receipts[MEMBERS[2]]['sha256']))
    blocks=tablet_blocks(texts[MEMBERS[-1]])
    for block in blocks:
        base=dict(member=MEMBERS[-1],orb=block['orb'],variant=block['variant'],member_sha256=member_receipts[MEMBERS[-1]]['sha256'],draft_not_final_localization=True)
        add(block['quotation'],dict(kind='October_tablet_whole_quotation',**base))
        for n,word in enumerate(re.findall(r"[A-Za-z\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6]+(?:'[A-Za-z\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6]+)?",block['quotation'])):
            add(word,dict(kind='October_tablet_literal_word',word_index=n,**base))
    packet=dict(schema='Eye_keyword_packet_v1',date='2026-10-10',normalization='NFC uppercase NFC; collapse whitespace to one SPACE. Preserve ???, punctuation, underscores and digits; no transliteration or keyword fitting.',
                code_convention='Literal Unicode ordinal mod83; full ordinals also supplied. These are key-generation coordinates, not a source assertion about encryption.',
                source_archive=dict(path=str(p),bytes=len(raw),sha256=sha(raw),index_entries=len(idx)),source_members=member_receipts,
                source_scope='Eight independently supplied starters; all307 spell IDs/389 material names/144 literal biome_filename values in original declaration order; primary11 tablet quotation blocks and explicitly marked orb7 alternative plus their literal words. No localized display-name table/alternate editions or external dictionary.',
                raw_game_counts=dict(spells=307,materials=389,biomes=144),tablet_quotation_blocks=len(blocks),unique_normalized_keys=len(keys),keys=keys,
                regenerate='python scripts/tier1_keyword_autokey.py --prepare')
    target=OUT/'generated/KEYS.json';write(target,packet,True)
    inputs.update(phase='Shared keyword packet ready before Eye access.',source_members=member_receipts,packet=receipt(target),
                  normalization=packet['normalization'],duplicate_check='No exact named-key ciphertext-autokey menu found in current ledger/map. Literal rank-coordinate constraints do not automatically constrain unknown keyword conjugacy.',
                  script=receipt(Path(__file__)),dependencies=['Python3.12 standard library'],generated_manifest={'generated/KEYS.json':receipt(target)})
    write(OUT/'INPUTS.json',inputs)
    print(json.dumps(dict(packet=str(target),sha256=inputs['packet']['sha256'],bytes=inputs['packet']['bytes'],keys=len(keys)),ensure_ascii=True),flush=True)
    return packet


def alphabet(key,kind):
    if kind=='numeric_mixed':
        values=list(dict.fromkeys(ord(c)%83 for c in key));return values+[i for i in range(83) if i not in values]
    assert kind=='stable_columnar';return sorted(range(83),key=lambda i:(ord(key[i%len(key)]),i))


def invert(sigma):
    assert sorted(sigma)==list(range(83));rank=[0]*83
    for i,c in enumerate(sigma):rank[c]=i
    return rank


def decrypt(cipher,rank,primer,sign):
    last=primer;plain=[]
    for c in cipher:
        now=rank[c];plain.append((sign*(now-last))%83);last=now
    return plain


def encrypt(values,sigma,primer,sign):
    last=primer;cipher=[]
    for value in values:
        last=(last+sign*value)%83;cipher.append(sigma[last])
    return cipher


def display(values):return ''.join(ALPHABET[v-1] if 1<=v<=30 else '?' for v in values)


def longest(values):
    best=run=0;start=at=0
    for j,v in enumerate(values):
        if 1<=v<=30:
            if run==0:at=j
            run+=1
            if run>best:best=run;start=at
        else:run=0
    return best,start


def fixtures():
    count=0
    for key in [normalize(x) for x in STARTERS]:
        for kind in ['numeric_mixed','stable_columnar']:
            sigma=alphabet(key,kind);rank=invert(sigma)
            for primer in [0,ord(key[0])%83,ord(key[-1])%83]:
                for sign in [1,-1]:
                    texts=['NOITA SAMPO','V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN LOUHI']
                    for text in texts:
                        values=[ALPHABET.index(c)+1 for c in text];c=encrypt(values,sigma,primer,sign)
                        assert decrypt(c,rank,primer,sign)==values
                        assert all(x!=y for x,y in zip(c,c[1:]));assert encrypt(decrypt(c,rank,primer,sign),sigma,primer,sign)==c
                    assert encrypt([1,2,30],sigma,primer,sign)==encrypt([1,2,30],sigma,primer,sign)
                    # Same word at different previous ciphertext ranks gives constant rank offset, not equal literal ciphertext.
                    word=[1,26,27,30,1,26,27,30];first=encrypt(word,sigma,primer,sign);shifted=encrypt(word,sigma,(primer+11)%83,sign)
                    assert {(rank[y]-rank[x])%83 for x,y in zip(first,shifted)}=={11}
                    assert all((first[i]==first[j])==(shifted[i]==shifted[j]) for i in range(len(word)) for j in range(len(word)))
                    assert len(set(first))<len(first)
                    assert display([0,31,82,1,27,28,29,30])=='???A \u00c5\u00c4\u00d6'
                    count+=1
    return dict(result='PASS',settings=192,roundtrip_texts=576,shared_reset=True,no_adjacent_cipher_repeats=True,
                shifted_equal_word_rank_offsets=True,reserved_unknown_slots=True,scope='Local literal decoder fixtures; no hidden key search/recovery gate.')


def run():
    target=OUT/'generated/KEYS.json'
    if not target.exists():raise ValueError('Run --prepare and share packet before --run')
    packet=json.loads(target.read_text('utf-8'));inputs=json.loads((OUT/'INPUTS.json').read_text('utf-8'))
    assert receipt(target)['sha256']==inputs['packet']['sha256']
    checks=fixtures();inputs.update(phase='Declared keyword menu/synthetic checks before Eye access.',fixture_checks=checks,
        family=FAMILY,plaintext_alphabet=ALPHABET,nonzero_plaintext_codes='1..30 only;0/31..82 explicit UNKNOWN',
        menu=dict(constructions=['numeric_mixed','stable_columnar'],primers=['zero','first_ordinal_mod83','last_ordinal_mod83'],signs=[1,-1],frames=['full','body16'],direction='canonical_forward',cases_per_key=24,independent_keys_per_case=1),
        success='Substantive readable Finnish/English jointly under one fixed rule and exact valid-plaintext re-encryption; no numeric-score/p-value success. Nine-message all-valid alphabet membership is necessary.',
        candidate_output='Every key best diagnostic case preserves all9 strings with ? UNKNOWN slots, and starter best strings in compact result. No word/model fitting. Numeric residual roundtrip is diagnostic only; invalid codes cannot be called valid plaintext re-encryption.')
    write(OUT/'INPUTS.json',inputs)
    print('Pre-Eye reset/encrypt-decrypt/nonrepeat/shifted-word fixtures PASS.',flush=True)
    start=time.monotonic();msg=ROOT/'data/derived/messages.json';obj=json.loads(msg.read_text('utf-8'));names=list(obj['messages']);bodies=[obj['messages'][n]['values'] for n in names];assert len(names)==9
    summaries=[];best_outputs=[];all_valid_cases=[];total_cases=0;all_valid_message_cases=0
    for entry in packet['keys']:
        key=entry['normalized'];cases=[];best=None;best_plains=None
        for kind in ['numeric_mixed','stable_columnar']:
            sigma=alphabet(key,kind);rank=invert(sigma)
            for label,primer in [('zero',0),('first_ordinal_mod83',ord(key[0])%83),('last_ordinal_mod83',ord(key[-1])%83)]:
                for sign in [1,-1]:
                    for frame in ['full','body16']:
                        cipher=[s if frame=='full' else s[16:] for s in bodies]
                        plains=[decrypt(s,rank,primer,sign) for s in cipher]
                        assert all(encrypt(v,sigma,primer,sign)==s for v,s in zip(plains,cipher))
                        valid=[sum(1<=v<=30 for v in p) for p in plains];lengths=list(map(len,plains));runs=[longest(p)[0] for p in plains]
                        whole=[n for n,p in zip(names,plains) if all(1<=v<=30 for v in p)]
                        case=dict(construction=kind,primer=label,primer_rank=primer,sign=sign,frame=frame,valid_letters_and_spaces=sum(valid),slots=sum(lengths),
                                  valid_fraction=sum(valid)/sum(lengths),all_valid_messages=whole,per_message_valid=valid,longest_valid_run=max(runs),
                                  numeric_residual_reencrypt_exact=True,valid_plaintext_reencrypt_messages=len(whole))
                        cases.append(case);total_cases+=1;all_valid_message_cases+=len(whole)
                        if len(whole)==9:
                            all_valid_cases.append(dict(key_id=entry['id'],normalized=key,case=case,plaintext={n:display(p) for n,p in zip(names,plains)}))
                            print('ALL_VALID_CANDIDATE',entry['id'],json.dumps(all_valid_cases[-1],ensure_ascii=True),flush=True)
                        order=(len(whole),case['valid_fraction'],case['longest_valid_run'])
                        if best is None or order>(len(best['all_valid_messages']),best['valid_fraction'],best['longest_valid_run']):best=case;best_plains=plains
        summaries.append(dict(key_id=entry['id'],normalized=key,cases=cases,best_diagnostic=best))
        best_outputs.append(dict(key_id=entry['id'],normalized=key,setting=best,plaintext_UNKNOWN_preserved={n:display(p) for n,p in zip(names,best_plains)},
                                 longest_runs=[dict(message=n,start=longest(p)[1],length=longest(p)[0],literal=display(p)[longest(p)[1]:longest(p)[1]+longest(p)[0]]) for n,p in zip(names,best_plains)]))
    gen=OUT/'generated';write(gen/'KEY_RESULTS.json',summaries,True);write(gen/'BEST_DIAGNOSTIC_OUTPUTS.json',best_outputs,True);write(gen/'ALL_VALID_CANDIDATES.json',all_valid_cases)
    top=sorted(best_outputs,key=lambda x:(len(x['setting']['all_valid_messages']),x['setting']['valid_fraction'],x['setting']['longest_valid_run']),reverse=True)[:8]
    rows=['# Keyword-derived ciphertext-autokey trials','',
          'One independent keyword per case; 24 fixed cases per normalized key. ? retains every reserved/invalid slot. Best fraction/run is diagnostic, not a language score or key optimization. Literal aliases sharing one normalization are the same tested key.','',
          '| ID | Literal keyword | Normalized keyword | Family | Cases | All-valid message cases | Best valid slots | Longest valid run | Result |',
          '| --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |']
    for entry,summary in zip(packet['keys'],summaries):
        b=summary['best_diagnostic'];validmsg=sum(len(x['all_valid_messages']) for x in summary['cases'])
        literal=entry['literal'].replace('|','\\|').replace('\n',' ');norm=entry['normalized'].replace('|','\\|')
        rows.append(f'| {entry["id"]} | {literal} | {norm} | conjugated ciphertext-autokey | 24 | {validmsg} | {b["valid_letters_and_spaces"]}/{b["slots"]} | {b["longest_valid_run"]} | '+('CANDIDATE inspect' if validmsg else 'NOTHING under declared alphabet')+' |')
    rows +=['','Exact source provenance, aliases, keyword SHA and character codes: ignored `generated/KEYS.json`, pinned in INPUTS. Full fixed-case counts are in ignored `generated/KEY_RESULTS.json`; literal best diagnostic strings with UNKNOWN slots are in ignored `generated/BEST_DIAGNOSTIC_OUTPUTS.json`.','',
             'Canonical forward only; same keyword/construction/sign/primer/reset across all nine messages. Primers alter only the first residual in this ciphertext-feedback family. No opposite-direction/keyword optimization/extra alphabet/p-value sweep.']
    rowpath=OUT/'KEY_TRIAL_ROWS.md';rowpath.write_text('\n'.join(rows)+'\n',encoding='utf-8',newline='\n')
    paths=[target,gen/'KEY_RESULTS.json',gen/'BEST_DIAGNOSTIC_OUTPUTS.json',gen/'ALL_VALID_CANDIDATES.json']
    manifest={str(p.relative_to(OUT)).replace('\\','/'):receipt(p) for p in paths}
    status='UNCLEAR' if all_valid_cases else 'NOTHING'
    result=dict(family=FAMILY,tier=1,date='2026-10-10',status=status,normalized_keywords=len(packet['keys']),starter_keywords=8,cases_per_key=24,
                independent_keys_per_case=1,total_common_rule_cases=total_cases,message_decryptions=total_cases*9,all_valid_message_cases=all_valid_message_cases,
                nine_message_all_valid_cases=len(all_valid_cases),readable_solution_claims=0,unknown_slots_never_dropped=True,
                best_diagnostic_valid_fraction=top[0]['setting']['valid_fraction'],longest_valid_run_over_menu=max(c['longest_valid_run'] for x in summaries for c in x['cases']),
                starter_best_diagnostic_outputs=best_outputs[:8],top_diagnostic_outputs=top,
                per_key_ledger=receipt(rowpath),packet=receipt(target),fixture_checks=checks,generated_manifest=manifest,
                limits=['This finite independently supplied/generated keyword menu only; not an unknown-key conjugacy-family exclusion.',
                        'Literal F83 rank constraints do not transfer automatically to these unknown keyword conjugacies.',
                        'Reserved codes prevent valid plaintext under the declared30-character alphabet; short valid runs are diagnostic only.',
                        'Numeric-residual re-encryption is an algebraic identity and not plaintext evidence.',
                        'October names/tablet drafts motivate keys but do not author this encryption rule; no final localization assertion.',
                        'All9 public messages are known; no blind validation, dictionary/model fitting, language optimization or p-value.'],
                regenerate='python scripts/tier1_keyword_autokey.py --prepare; python scripts/tier1_keyword_autokey.py --run',seconds=time.monotonic()-start)
    result['numeric_line']=f'Keyword ciphertext-autokey {status}: {len(packet["keys"])} normalized keywords x24 common rules={total_cases}; all-valid message cases={all_valid_message_cases}; all9 candidates={len(all_valid_cases)}; max diagnostic valid fraction={result["best_diagnostic_valid_fraction"]:.6f}.'
    inputs.update(phase='Literal keyword attempts complete; no fitted language or statistical structure sweep.',Eye_input_read=True,messages=receipt(msg),
                  generated_manifest=manifest,key_trial_rows=receipt(rowpath),script=receipt(Path(__file__)),regenerate=result['regenerate'])
    write(OUT/'INPUTS.json',inputs);write(OUT/'RESULT.json',result)
    print(json.dumps(dict(numeric_line=result['numeric_line'],seconds=result['seconds']),ensure_ascii=True),flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--prepare',action='store_true');ap.add_argument('--run',action='store_true');args=ap.parse_args()
    if args.prepare:prepare()
    elif args.run:run()
    else:print('First --prepare and share the packet, then --run. No Eye access in prepare.')
