"""Compact, byte-bound static pilot receipts for the Noita placement puzzle."""
from pathlib import Path
import argparse,datetime,hashlib,json,re
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/eye_counter_trace_20261103'
GEN=OUT/'generated'
def write(n,o): (OUT/n).write_text(json.dumps(o,indent=2)+'\n')
def pilot():
    folder=GEN/'october_ghidra';anchors=json.loads((folder/'anchors.json').read_text());refs=json.loads((folder/'references.json').read_text());names=json.loads((folder/'named_references.json').read_text());meta=json.loads((folder/'meta.json').read_text());by={int(x['requested'],16):x for x in anchors}
    rows=[]
    def check(name,passed,evidence):rows.append(dict(anchor=name,passed=bool(passed),evidence=evidence))
    def function(a):return by.get(a,{})
    def ins(a):return function(a).get('instructions',[])
    def text(a):return '\n'.join(x['asm'].lower() for x in ins(a))
    def at(a,site):return next((x for x in ins(a) if int(x['address'],16)==site),None)
    def ok(a):f=function(a);return f.get('entry') is not None and int(f['entry'],16)==a and f.get('decompile_success',False)
    gate=at(0x5a8d40,0x5a8dc0);jump=at(0x5a8d40,0x5a8dc7)
    check('placement_and_signed_positive_gate',ok(0x5a8d40) and gate and '0xb8' in gate['asm'].lower() and jump and jump['asm'].lower().startswith('jg'),{'entry':function(0x5a8d40).get('entry'),'cmp':gate,'branch':jump,'decompiled':function(0x5a8d40).get('decompile_success')})
    check('game_singleton_getter',ok(0x4371e0) and 'e5371c' in text(0x4371e0) and '5bc6d0' in text(0x4371e0),{'entry':function(0x4371e0).get('entry'),'singleton_slot':'0xe5371c','references':refs.get('0xe5371c',[])[:8]})
    zero=at(0x5bc6d0,0x5bc846)
    check('constructor_zero',ok(0x5bc6d0) and zero and '0xb8' in zero['asm'].lower() and zero['asm'].lower().endswith('0x0'),{'entry':function(0x5bc6d0).get('entry'),'instruction':zero})
    for name,address in [('west_done',0xe43994),('east_done',0xe43982)]:
        allrows=[r for a in [0x97ac70,0x97ac90] for r in ins(a) if hex(address)[2:] in r['asm'].lower() and r['asm'].lower().startswith('mov')]
        check(name+'_writers',ok(0x97ac70) and ok(0x97ac90) and len(allrows)==2,allrows)
    named=next((x for x in names if x['value']=='NEW_GAME_PLUS_COUNT'),{})
    nf={r['function'] for r in named.get('references',[]) if r['function']};gf={r['function'] for r in refs.get('0xe41138',[]) if r['function']};shared=sorted(nf&gf)
    check('new_game_plus_named_binding',bool(shared) and any(f.get('entry') in shared and f.get('decompile_success') for f in anchors),{'name':named,'session_global':'0xe41138','global_references':refs.get('0xe41138',[]),'shared_recovered_functions':shared,'qualification':'Inspect data flow within shared function before accepting name-to-storage identity; co-location alone is not proof.'})
    result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'CANDIDATES_FOR_REVIEW' if all(r['passed'] for r in rows) else 'ANCHOR_MISS','anchors':rows,'ghidra_meta':meta,'manual_binding_review_required':True,'final_pass':False}
    write('PILOT_ANCHORS.json',result);print(json.dumps(result,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('command',choices=['pilot']);a=p.parse_args();pilot()
