#!/usr/bin/env python3
"""Published pair-length companion; fresh synthetic keys, unchanged oracle."""
import hashlib
import json
from pathlib import Path
import random
import sys
sys.dont_write_bytecode=True
from oc1342_run import ROOT, OUT, G, call, dump, norm, model
from oc1342_sources import checkpoint

def main():
    freeze=json.loads((OUT/'actual_pair_protocol.json').read_text())
    assert hashlib.sha256((ROOT/'scripts/oc1342_model.py').read_bytes()).hexdigest()==freeze['unknown_model_sha256']
    raw=(ROOT/'generated/os1341/candidates/seeker_comment_verbatim.txt').read_text()
    books=json.loads((OUT/'control_books.json').read_text());rows=[]
    checkpoint('actual_pair_start',Eye_cells=0)
    for space in [False,True]:
        label='space' if space else 'letters';abc='abcdefghijklmnopqrstuvwxyz'+(' ' if space else '')
        seq=[abc.index(x) for x in norm(raw,space)];a=len(abc)
        def crib(s):return [s[:136],s[:5]+s[136:248]+[None]*6]
        pt=[seq[:136],seq[:5]+seq[136:248]+seq[:6]]
        assert list(map(len,pt))==[136,123] and pt[0][:5]==pt[1][:5] and pt[0][5]!=pt[1][5]
        key=model.sample_key(83,a,13427000+space);ct=model.encrypt(pt,key,83)
        assert ct==model.pull_encrypt(pt,key,83)
        p=dict(n=83,a=a,ciphertext=ct,crib=crib(seq))
        tag=label+'_actualpair_true'
        dump(G/'answers'/(tag+'.json'),dict(key=key,plaintext=pt,seed=13427000+space))
        result,row=call(tag+'_full_witness',dict(p,crib=pt,fixed_key=key),10)
        assert result['status']=='FEASIBLE'
        result,row=call(tag,p,25);rows.append(row|dict(mode='actual_pair',normalization=label,kind='true',known_characters=253,total_characters=259))
        wrong=[('book'+str(i),[abc.index(c) for c in norm((ROOT/b['body_path']).read_text(),space)[:248]]) for i,b in enumerate(books)]
        sh=seq[:248];random.Random(13428000+space).shuffle(sh)
        wrong.extend([('shuffled',sh),('offset',seq[1:249] if len(seq)>248 else seq[1:]+seq[:1])])
        for control,seq2 in wrong:
            result,row=call(label+'_actualpair_wrong_'+control,dict(n=83,a=a,ciphertext=ct,crib=crib(seq2)),25)
            rows.append(row|dict(mode='actual_pair',normalization=label,kind='wrong',control=control,known_characters=253,total_characters=259))
    dump(OUT/'actual_pair.json',dict(rows=rows,Eye_cells=0,rule='Per normalization: true feasible and >=9/10 wrong rejected. Caps are UNKNOWN.'))
    checkpoint('actual_pair_complete',rows=len(rows),Eye_cells=0)

if __name__=='__main__':main()
