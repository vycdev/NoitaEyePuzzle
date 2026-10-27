"""Raw physical, affine-conjugate and native decoder cross-checks before Eye access."""
import json
import random
import struct
import subprocess
import anchor_site_literal_20261027 as F

def scatter(k,text,marker):
    slots=[k['deck'].index(c) for c in range(83)];out=[]
    if k['frame']==2:slots=[(v-marker)%83 for v in slots]
    if k['frame']!=1:out.append(marker)
    for ch in text:
        j=k['chars'].index(ch);r=(k['o']+k['d']*j)%83;z=(k['a']*j+k['b'])%83
        if k['mode']==2:slots=[(v+k['step'])%83 for v in slots]
        card=slots.index(r);out.append(card)
        if k['mode']==0:slots=[(v+k['step'])%83 for v in slots]
        at=slots[card];slots=[z if v==at else at if v==z else v for v in slots]
        if k['mode']==1:slots=[(v+k['step'])%83 for v in slots]
    return out

def run():
    F.clock('Before independent raw/conjugacy/native preflight');F.wake()
    p=F.read(F.OUT/'PROTOCOL.json');rng=random.Random(F.SEED+91);rows=[];valid=0;damaged=0
    for deck in p['canonical_decks']:
        for member in deck['members']:
            for lang in F.BASE:
                for mode in range(3):
                    for frame in range(3):
                        for rep in range(3):
                            chars=rng.choice(p['alphabets'][lang])['chars'];m=len(chars)
                            d=rng.randrange(1,83);o=rng.randrange(83);s=rng.choice(F.STEPS)
                            a,b,_=rng.choice(F.destinations(d));marker=[0,41,82][rep]
                            k=dict(deck=member['cards'],d=d,o=o,step=s,mode=mode,frame=frame,
                                   a=a%83,b=b%83,chars=chars)
                            text=''.join(rng.choice(chars) for _ in range(127))
                            wire=scatter(k,text,marker);assert wire==F.physical_encrypt(k,text,marker)
                            g,t=member['g'],member['t'];h=s if mode==2 else 0;zs=s if mode else 0
                            row=dict(deck=deck['id'],d=g*d%83,s=g*s%83,phase=(g*(h-o)-t)%83,
                                     a=g*a%83,b=g*(b+zs-o)%83,cut_scale=g,m=m,frame=frame)
                            expected=[chars.index(c) for c in text]
                            assert F.decode(row,wire)==expected
                            rows.append((deck['cards'],row,wire,expected));valid+=1
                            w2=wire[:];at=rng.randrange(len(w2));w2[at]=rng.randrange(83)
                            exp2=F.decode(row,w2);rows.append((deck['cards'],row,w2,exp2));damaged+=1
    file=F.GEN/'NATIVE_PREFLIGHT.bin'
    with file.open('xb') as f:
        def ints(v):f.write(struct.pack('<'+'i'*len(v),*v))
        ints([len(rows)])
        for cards,k,wire,expected in rows:
            ints(cards);ints([k[x] for x in ['d','s','phase','a','b','cut_scale','m','frame']])
            ints([len(wire)]);ints(wire);ints([len(expected)]);ints(expected)
    result=subprocess.run([str(F.GEN/'sweep.exe'),'--audit',str(file)],cwd=F.ROOT,capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    receipt=json.loads(result.stdout)
    F.put(F.OUT/'PREFLIGHT.json',dict(status='PASS',raw_scatter_list_comparisons=valid,
        complete_conjugacy_decodes=valid,corrupted_first_halt_cases=damaged,native=receipt,
        file=F.pin(file),source=F.pin(__file__),eye_opened=False,
        checkpoint=F.clock('Independent physical/conjugacy/native preflight passed')))

if __name__=='__main__':run()
