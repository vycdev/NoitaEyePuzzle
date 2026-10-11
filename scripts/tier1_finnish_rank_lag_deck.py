"""Eight literal keys: Finnish A=0 keyword prefix for the existing lagged deck.

Only the initial cipher-deck keyword expansion changes. Regenerate into a new
directory: python scripts/tier1_finnish_rank_lag_deck.py --repo . --out <directory>
Read ALL generated/TRANSCRIPTS.txt outputs manually before assigning a verdict.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path

MODEL = 'scripts/tier1_lag_rank_hold_deck.py'
MODEL_LF_SHA = 'a64fc3b73decae3e06b432861e17fa92a84e7d8e2d295a27d0e62f114dec4d81'
MODEL_RAW_SHA = '0f84edf66fa714e10cfb072f34169508b2fdd59266dcc16b5e4e51042baf74cb'
IMPORT = 'results/tier1_lag_rank_hold_deck_20261011/IMPORT_NOTE.md'
KEYS = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
KEYS_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
PRIOR = 'results/tier1_lag_rank_hold_deck_20261011/RESULT.json'
FI29 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'
BASE = ''.join(sorted(' '+'ABCDEFGHIJKLMNOPQRSTUVWXYZ'+'abcdefghijklmnopqrstuvwxyz'+
                     '0123456789'+'\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6'+'. ,:;!?\'-"()/='.replace('. ','.')))
RULE = 'emit-D-r__swap-0-r__rotate-tail-left-OLD-prev-rank__prev-rank-r'
DOCS = ['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json']


def sha(b): return hashlib.sha256(b).hexdigest()
def pin(p):
    b=p.read_bytes()
    return {'path':str(p),'bytes':len(b),'sha256':sha(b),
            'canonical_LF_sha256':sha(b.replace(b'\r\n',b'\n'))}
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def fingerprint(x): return sha(json.dumps(x,ensure_ascii=True,separators=(',',':')).encode())


def pure_model(repo):
    raw=(repo/MODEL).read_bytes()
    lf=raw.replace(b'\r\n',b'\n')
    assert sha(lf)==MODEL_LF_SHA and MODEL_LF_SHA in (repo/IMPORT).read_text(encoding='utf-8-sig')
    assert sha(raw)==MODEL_RAW_SHA or raw==lf
    names={'state','clone','step','encode_ranks','encode_text','decode','render'}
    nodes=[n for n in ast.parse(raw.decode('utf-8-sig')).body
           if isinstance(n,ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes}==names
    for n in nodes:
        assert not n.decorator_list
        assert not any(isinstance(x,ast.Name) and x.id in
                       {'open','Path','exec','eval','__import__'} for x in ast.walk(n))
    ns={}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),MODEL+'::pure-deck','exec'),ns)
    return ns,{'source':pin(repo/MODEL),'selected_pure_definitions':sorted(names),
               'AST_SHA256':{n.name:sha(ast.dump(n,include_attributes=False).encode()) for n in nodes}}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',required=True,type=Path)
    ap.add_argument('--out',required=True,type=Path)
    a=ap.parse_args();repo=a.repo.resolve();out=a.out.resolve()
    assert not out.exists(),'preserve receipts; use a new output directory'
    assert len(BASE)==len(set(BASE))==82 and len(FI29)==29
    model,guards=pure_model(repo)
    kb=(repo/KEYS).read_bytes();assert sha(kb)==KEYS_SHA
    keys=json.loads(kb)['keys'][:8]
    old=json.loads((repo/PRIOR).read_text(encoding='utf-8-sig'))
    old_tuples={r['tuple_sha256'] for r in old['rows']}
    configs=[];controls=[]
    for key in keys:
        k=key['normalized'];assert all(ch in FI29 for ch in k)
        prefix=list(dict.fromkeys(FI29.index(ch) for ch in k))
        D=prefix+[i for i in range(83) if i not in prefix]
        P=''.join(dict.fromkeys(k));P+=''.join(ch for ch in BASE if ch not in P)
        assert sorted(D)==list(range(83)) and len(set(P))==82
        cfg={'D':D,'P82':P,'key_id':key['id'],'literal':key['literal']}
        cfg['tuple_sha256']=fingerprint([D,P,RULE,0])
        assert cfg['tuple_sha256'] not in old_tuples
        plain='KNOWN HEADER FOR THE EYE / SILM\u00c4.'
        wire,end=model['encode_text'](plain,cfg)
        dec=model['decode'](wire,cfg)
        assert dec['chars']==list(plain) and dec['end']==end
        assert all(x!=y for x,y in zip(wire,wire[1:]))
        body_wire,_=model['encode_text'](plain[16:],cfg,dec['states'][16])
        assert body_wire==wire[16:]
        controls.append({'key_id':key['id'],'known_full_roundtrip':'PASS',
                         'known_carried_body_roundtrip':'PASS','no_repeat':'PASS'})
        configs.append(cfg)
    assert len({c['tuple_sha256'] for c in configs})==8
    inputs={'date':'2026-10-11','tier':1,'status':'DECLARED DIRECT KEY SCREEN',
        'hypothesis':'A traditional letter-index keyword prefix, instead of codepoint residues, supplies the initial lagged held deck.',
        'expected':'Substantive coherent Finnish/English under one supplied word, with ordinary plaintext reencryption.',
        'method':{'initial_D':'Dedup normalized key letters as indices0..28 in ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ, then unused numeric labels0..82.',
                  'P82':'Unchanged keyword-mixed Unicode-sorted complete82 inventory.',
                  'update':RULE,'initial_previous_rank':0,'framing':'c0 decoded; all16 headers update state; body16 carries state.',
                  'unsupported':'Rank0 remains UNKNOWN, executes original numerical update, never skipped.',
                  'change':'ONLY initial D keyword expansion; no new shuffle/clock/primer/reading/alphabet menu.',
                  'key_cost':1,'rules_per_word':1,'nulls':0,'p_value':None,
                  'limit':'Invented adaptation; conditional isomorph requires matching prior-rank memory. No authored Noita, mod101, flatness or all-isomorph claim.'},
        'allowlisted_inputs':[pin(repo/p) for p in DOCS+[MODEL,KEYS,PRIOR,IMPORT]],
        'Eye_after_controls_only':EYE,'guards':guards,'controls':controls,
        'prior_fingerprints_checked':len(old_tuples),'derived_aliases':0,
        'new_pairs':8,'source_pin':pin(Path(__file__)),
        'regenerate':'python scripts/tier1_finnish_rank_lag_deck.py --repo . --out <new-directory>',
        'dependencies':'Python standard library, pinned own pure lag-deck source and original public key/message packets',
        'seeds':None,'no_fitting':True,'all_nine_previously_exposed':True,
        'pre_Eye_correction':'Two source guard attempts stopped before key/Eye access: first compared raw execution hash to normalized LF bytes; second required uniform line endings although the original execution source contains mixed endings. Guard now accepts only the exact original raw hash or its committed canonical-LF bytes, with both pinned from the prior import receipt. No model/key/menu changed.'}
    save(out/'INPUTS.json',inputs)  # No Eye opened before controls and declaration.
    raw=(repo/EYE).read_bytes();assert sha(raw)==EYE_SHA
    frames=json.loads(raw)['messages']
    assert list(frames)==['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    gen=out/'generated';gen.mkdir()
    (gen/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    transcripts=[];rows=[];rendered=[]
    for cfg in configs:
        row={'key_id':cfg['key_id'],'literal':cfg['literal'],'tuple_sha256':cfg['tuple_sha256'],
             'frames':0,'full_slots':0,'body_slots':0,'UNKNOWN_full':0,'UNKNOWN_body':0,
             'ordinary_full_checks':0,'ordinary_body_checks':0,'wire_checks':0}
        for name,frame in frames.items():
            c=frame['values'];d=model['decode'](c,cfg);chars=d['chars']
            assert model['encode_ranks'](d['ranks'],model['state'](cfg))[0]==c
            body=chars[16:];uf=chars.count(None);ub=body.count(None)
            if not uf:
                assert model['encode_text'](''.join(chars),cfg)[0]==c;row['ordinary_full_checks']+=1
            if not ub:
                assert model['encode_text'](''.join(body),cfg,d['states'][16])[0]==c[16:];row['ordinary_body_checks']+=1
            row['frames']+=1;row['wire_checks']+=1;row['full_slots']+=len(chars)
            row['body_slots']+=len(body);row['UNKNOWN_full']+=uf;row['UNKNOWN_body']+=ub
            record={'key_id':cfg['key_id'],'literal':cfg['literal'],'message':name,
                    'full':model['render'](chars),'header16':model['render'](chars[:16]),
                    'body':model['render'](body),'UNKNOWN_full':uf,'UNKNOWN_body':ub}
            transcripts.append(record)
            rendered.append(cfg['key_id']+' '+cfg['literal']+' '+name+'\nHEADER16: '+record['header16']+'\nBODY: '+record['body']+'\n')
        rows.append(row)
    save(gen/'TRANSCRIPTS.json',transcripts)
    (gen/'TRANSCRIPTS.txt').write_text('\n'.join(rendered),encoding='utf-8',newline='\n')
    result={'date':'2026-10-11','tier':1,'status':'UNCLEAR: manual ALL72 reading pending',
            'new_executed_pairs':8,'rows':rows,'coherent_passages':None,
            'Eye_pin':pin(repo/EYE),'method':inputs['method'],'controls':controls,
            'generated_manifest':[{'path':'generated/'+name,**{k:v for k,v in pin(gen/name).items() if k!='path'}}
                                  for name in ['EXECUTED_SOURCE.py','TRANSCRIPTS.json','TRANSCRIPTS.txt']],
            'regenerate':inputs['regenerate'],'dependencies':inputs['dependencies'],'seeds':None}
    save(out/'RESULT.json',result)
    print(json.dumps({'new_pairs':8,'frames':len(transcripts),'UNKNOWN_full':sum(r['UNKNOWN_full'] for r in rows),
                      'UNKNOWN_body':sum(r['UNKNOWN_body'] for r in rows),'ordinary_full':sum(r['ordinary_full_checks'] for r in rows),
                      'ordinary_body':sum(r['ordinary_body_checks'] for r in rows)}))


if __name__=='__main__':main()
