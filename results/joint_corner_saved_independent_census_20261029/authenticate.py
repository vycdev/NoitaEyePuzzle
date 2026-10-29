#!/usr/bin/env python3
"""Authenticate and pin only the declared step-236 saved main cohort."""
import hashlib, json
from pathlib import Path
from collections import Counter
SRC = Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029')
OUT = Path(__file__).resolve().parent

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()
def objhash(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def rows(path):
    with path.open() as f:
        for line in f:
            yield json.loads(line)
def main():
    pre=json.loads((SRC/'PRE_PILOT_FREEZE.json').read_text())
    freeze=json.loads((SRC/'MAIN_FREEZE.json').read_text())
    seal=json.loads((SRC/'SEAL.json').read_text())
    man=json.loads((SRC/'GENERATED_MANIFEST.json').read_text())
    post=json.loads((SRC/'POST_SEAL_MANIFEST.json').read_text())
    assert post['files'] and pre['main_ids']==freeze['main_ids'] and len(set(freeze['main_ids']))==32
    for name in ('PRE_PILOT_FREEZE.json','MAIN_FREEZE.json','GENERATED_MANIFEST.json'):
        assert digest(SRC/name)==seal['hashes'][name], name
    names=['generated/main_base.jsonl','generated/main_packets.jsonl','generated/main_detect.jsonl']
    entries={x['path']:x for x in man['files']}
    for name in names:
        e=entries[name]; p=SRC/name
        assert p.stat().st_size==e['bytes'] and digest(p)==e['sha256'], name
    ids=set(freeze['main_ids']); base={}
    for x in rows(SRC/names[0]):
        t=x['trial']; assert t in ids and t not in base
        base[t]={'base_sha256':objhash(x['base']),'book_text_sha256':hashlib.sha256(x['book_text'].encode()).hexdigest(),'book':x['base']['book']}
    assert set(base)==ids
    packets={}; langs={}; source={}; pin=[]
    for x in rows(SRC/names[1]):
        t=x['trial']; cell=x['id']; control=x['control']; identity=(t,cell,control)
        assert t in ids and identity not in packets
        assert cell==x['mechanism']+'-'+x['source_level']
        assert x['mechanism'] in ('TB3','DP2','GX') and x['source_level'] in ('S0','S1')
        assert x['stage']=='main' and x['language'] in ('en','fi')
        assert t not in langs or langs[t]==x['language']; langs[t]=x['language']
        sh=objhash(x['pt']); sk=(t,x['source_level']); assert sk not in source or source[sk]==sh; source[sk]=sh
        packets[identity]=1
        pin.append({'trial':t,'cell':cell,'control':control,'language':x['language'],'book':x['book'], 'plaintext_sha256':sh,'key_sha256':objhash(x['key']),'assignment_sha256':objhash(x['pi']),'ciphertext_sha256':objhash(x['S']),'event_sha256':objhash(x['events']),'edit_sha256':objhash(x['edits'])})
    expected={(t,m+'-'+s,c) for t in ids for m in ('TB3','DP2','GX') for s in ('S0','S1') for c in (False,True)}
    assert set(packets)==expected and Counter(langs.values())=={'en':16,'fi':16}
    found=set()
    for x in rows(SRC/names[2]):
        k=(x['trial'],x['id'],x['control']); assert k in expected and k not in found; found.add(k)
    assert found==expected
    result={'status':'PASS','selection':'only frozen main base, packet and detector streams; no pilot/saved24/regenerated','groups':32,'languages':dict(Counter(langs.values())),'packets':len(packets),'identities':sorted(pin,key=lambda x:(x['trial'],x['cell'],x['control'])),'base':base,'inputs':{name:entries[name] for name in names},'seal_sha256':digest(SRC/'SEAL.json'),'post_seal_manifest_sha256':digest(SRC/'POST_SEAL_MANIFEST.json')}
    (OUT/'generated'/'SELECTION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print('PASS: 32 groups, 16 EN / 16 FI, 384 unique paired identities; input hashes match')
if __name__=='__main__': main()
