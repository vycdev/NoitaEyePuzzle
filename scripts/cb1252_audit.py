"""Independent physical/known-key replay of this public puzzle experiment."""
from cb1252_controls import *

def decode_known(ct,deck,moves):
    out=[]
    for row in ct:
        d=deck[:];text=[]
        for y in row:
            r=d.index(y);assert r%3==0 and r//3<27
            a=r//3;text.append(a);d=[d[x]for x in moves[a]]
        out.append(text)
    return out
def run():
    clock('stage4_replay_before');packets=read(G/'pilot_full.json');rows=[];characters=0;extension_witnesses=0
    for r in packets:
        text,deck,moves=[r[k]for k in ('text','deck','moves')]
        ct,states=encode(text,deck,moves);assert physical(text,deck,moves)==ct
        assert decode_known(ct,deck,moves)==text;characters+=sum(map(len,text))
        if r['noise']=='literal':actual_maps(r['closed'],states)
        fs=canonical(r['closed']['classes']);b,c=[r['tests'][k]for k in ('b','c')]
        if b['status']=='FEASIBLE':assert extends(b['permutations'],fs,N)and commuting(b['permutations']);extension_witnesses+=1
        if c['status']=='FEASIBLE':assert extends([power(c['H'],e)for e in c['exponents']],fs,N);extension_witnesses+=1
        rows.append(dict(tag=r['tag'],lang=r['lang'],case=r['case'],kind=r['kind'],noise=r['noise'],physical=True,known_key_roundtrip=True))
    ct=eye();proofs=[];common=read(R/'COMMON_OBSTRUCTIONS.json');ws,_=geometry()
    tree=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8)and j in (4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
    opening=[[[i,t],[j,t]]for i,j,n in tree for t in range(n)]
    for tag,cc in common.items():
        for core in cc['minimum_cores']:
            d=source_partition([w for w in ws if w['id']in core['flags']],opening);w=core['witness'];ff={}
            for a in w['arrows']:
                ff.setdefault(a['map'],{})[a['x']]=a['y']
                for left,right in a['observed_coordinates']:
                    assert ct[left[0]][left[1]]==a['x']and ct[right[0]][right[1]]==a['y']
                    assert d.find(pos(left))==d.find(pos(right))
            f,g=[ff[k]for k in w['maps']];x=w['x']
            assert f[g[x]]==w['fg']and g[f[x]]==w['gf']and w['fg']!=w['gf']
            proofs.append(dict(tag=tag,flags=core['flags'],four_observed_arrows=core['all_arrows_observed'],
                square=[x,w['fg'],w['gf']],source_equality_and_coordinate_checks=True))
    dump('REPLAY',dict(packets=len(rows),characters=characters,rows=rows,extension_witnesses_verified=extension_witnesses,common_certificates=proofs,
        scope='All stored final pilot plants independently physically encoded and decoded with their known puzzle keys. Every noiseless closed arrow agrees with true physical maps. Every reported complete extension/H witness checked again. Edited maps may falsely describe copies; rejecting those premises is not a false solver infeasibility.'))
    clock('stage4_replay_complete',packets=len(rows),characters=characters)
def manifest():
    clock('stage4_manifest_before');files=[]
    for p in sorted(G.rglob('*')):
        if p.is_file()and not any(s in p.parts for s in ('tmp','cache')):files.append(pin(p,False))
    dump('BULK_MANIFEST',dict(files=files,regenerate='See REPRODUCE.md',dependencies=dict(Python='3.12.15',ortools='9.15.6755',python_sat='1.9.dev17'),
        no_readable_Eye_text=True,no_Eye_key_fit=True,no_recovery_gate_credit=True))
    clock('stage4_manifest_complete',files=len(files))
if __name__=='__main__':globals()[sys.argv[1]]()
