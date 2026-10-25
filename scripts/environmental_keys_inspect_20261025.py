"""Diagnostics only; frozen search source and key material remain untouched."""
import argparse, collections, inspect, json, re, sys
import environmental_keys_20261025 as t

def literal():
    import environmental_keys_sweep_20261025 as s
    source=inspect.getsource(s.inspect)
    # None is the explicit invalid-position sentinel. Keep it in the display and
    # stop the verified source prefix there; Python str membership rejects None.
    before=['if ch not in A:','c if c in A else'];after=['if not isinstance(ch,str) or ch not in A:','c if isinstance(c,str) and c in A else']
    for a,b in zip(before,after):assert source.count(a)==1;source=source.replace(a,b)
    ns=dict(s.__dict__);exec(compile(source,'environmental literal diagnostics [None-safe display only]','exec'),ns);ns['inspect']()
    t.save('DIAGNOSTIC_ADAPTER.json',dict(created_utc=t.utc(),source=t.pin(t.ROOT/'scripts/environmental_keys_sweep_20261025.py'),changed_expressions=list(zip(before,after)),reason='Invalid-position display sentinel needs a type guard before string membership. This affects diagnostics only: no scoring, filter, key, state transition or search result changes.',frozen_search_source_unchanged=True,gate_credit=0))

def procedure():
    import environmental_keys_decks_20261025 as s
    s.inspect();rows=t.load('generated/PROCEDURE_DISPLAYS.json');ks={k['id']:k['key'] for k in t.load('generated/KEYS.json')['keys']};banks,_=s.material();bybank={b['id']:b for b in banks};aliaschecks=0;labels=0
    for r in rows:
        b=next(b for b in banks if b['id']==r['bank'] and b['family']==r['family']);A=b['chars'];maps={A:[]}
        for origin in r['origins']:
            if 'key_id' not in origin:continue
            word=ks[origin['key_id']];head=''.join(dict.fromkeys(c for c in word if c in A));mixed=head+''.join(c for c in A if c not in head);maps.setdefault(mixed,[]).append(origin['key_id'])
        r['label_maps']=[dict(alphabet=m,key_ids=ids) for m,ids in maps.items()]
        for out in r['messages']:out['label_variants']=[dict(alphabet=m,text=''.join(m[A.index(c)] for c in out['text'])) for m in maps]
        labels+=len(maps)
    # Relabelling is an exact quotient: every new alphabet retains each original
    # character's action at its old ordinal. Re-encrypt every selected variant.
    import pickle
    allbanks,decks=pickle.loads((t.GEN/'PROCEDURE_MATERIAL.pkl').read_bytes());messages=s.eye()
    for r in rows:
        b=next(b for b in allbanks if b['id']==r['bank'] and b['family']==r['family'])
        for out in r['messages']:
            wire=messages[out['message']];deck=decks[r['deck']]['deck']
            if r['frame']:deck=deck[wire[0]:]+deck[:wire[0]]
            for var in out['label_variants']:
                relabelled=dict(b,chars=var['alphabet']);encoded=s.mag.encrypt_prefix(relabelled,deck,var['text'],r['slot'],'before' if r['before'] else 'after',include_next=bool(r['before'] and out['status']!='COMPLETE'));assert encoded[:out['matched']]==wire[1:1+out['matched']];aliaschecks+=1
    t.save('generated/PROCEDURE_LABEL_DISPLAYS.json',rows)
    rec=t.load('PROCEDURE_INSPECTION.json');rec.update(selected_label_assignments=labels,label_variant_prefix_reencryptions=aliaschecks,label_quotient='Every literal key can keep standard letters or put its first-occurrence letters/space first in the same alphabet, without changing any action permutation. Ciphertext feasibility is identical. All selected distinct label assignments are displayed and source-reencrypted. Raw numerical constructions retain standard labels.');t.save('PROCEDURE_INSPECTION.json',rec)
    print('procedure label maps',labels,'prefix checks',aliaschecks,flush=True)

def selection():
    t.clock('select all readable prefix displays for manual review')
    literal=t.load('generated/LITERAL_DISPLAYS.json');procedures=t.load('generated/PROCEDURE_LABEL_DISPLAYS.json');cessation=t.load('generated/CESSATION_DISPLAYS.json');lines=[];segments=[]
    for r in literal:
        lines.append('L '+r['family']+' '+r['key_id']+' '+r['job']['job_id']+' '+r['job']['frame']+' :: '+' | '.join(m['message']+':'+m['prefix'] for m in r['messages']))
        for m in r['messages']:
            for seg in re.findall(r'[A-ZÅÄÖ ]{6,}',m['text']):
                if seg.strip():segments.append(dict(family=r['family'],key_id=r['key_id'],message=m['message'],segment=seg))
    for r in procedures:
        for v in r['label_maps']:
            A=v['alphabet'];lines.append('P '+r['family']+' '+r['bank']+' '+r['recipe']+' deck'+str(r['deck'])+' labels='+repr(A)+' :: '+' | '.join(m['message']+':'+next(x['text'] for x in m['label_variants'] if x['alphabet']==A) for m in r['messages']))
    for r in cessation:
        lines.append('C key'+str(r['key'])+' '+json.dumps(r['config'],separators=(',',':'))+' :: '+' | '.join(m['message']+':'+repr(m['display'])+' (bits'+str(m['emitted_bits'])+',stop'+str(m['stop']['reason'] if m['stop'] else None)+')' for m in r['messages']))
    (t.GEN/'MANUAL_READING.txt').write_text('\n'.join(lines)+'\n',encoding='utf8');t.save('generated/LITERAL_LONG_SEGMENTS.json',segments)
    print('reading rows',len(lines),'literal contiguous segments>=6',len(segments),'file',t.pin(t.GEN/'MANUAL_READING.txt'),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['literal','procedure','selection']);a=p.parse_args();globals()[a.stage]()
