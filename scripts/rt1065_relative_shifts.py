from rt1065_screen import *
clock('relative_shift_start')
write(R/'RELATIVE_SHIFT_FREEZE1065.json',dict(before_output=True,rule='Additive alignment-error diagnostic: translate only the source interval or only the target interval by-1/+1, retaining its length. Do not replace original same-offset shifts, do not infer source copies, do not change gate or consumed Eye run. All18 other-map sets unchanged.'))
packet=read(G/'packet1065.json')['ciphertext'];hits=read(R/'MAPS1065.json');rows=[]
for k,h in enumerate(hits):
    for end in ['source','target']:
        for delta in [-1,1]:
            z=dict(h)
            for key in (['s','t'] if end=='source' else ['u','v']):z[key]+=delta
            if min(z['s'],z['u'])<0 or z['t']>len(packet[z['i']]) or z['v']>len(packet[z['j']]):rows.append(dict(passage=k,end=end,delta=delta,status='OUT_OF_BOUNDS'));continue
            f={};rev={};conflicts=[]
            for pos,(a,b) in enumerate(zip(packet[z['i']][z['s']:z['t']],packet[z['j']][z['u']:z['v']])):
                if (a in f and f[a]!=b) or (b in rev and rev[b]!=a):conflicts.append(dict(position=pos,input=a,output=b,earlier_output=f.get(a),earlier_input=rev.get(b)))
                f[a]=b;rev[b]=a
            if conflicts:rows.append(dict(passage=k,end=end,delta=delta,status='NOT_A_PARTIAL_BIJECTION',conflicts=conflicts));continue
            z['arrows']=sorted(f.items());z['d']=z['u']-z['s'];changed=list(hits);changed[k]=z;v=predicates(changed);rows.append(dict(passage=k,end=end,delta=delta,status='VALID_PARTIAL_BIJECTION',models=v))
write(R/'RELATIVE_SHIFTS1065.json',dict(cases=len(rows),counts=dict(collections.Counter(r['status'] for r in rows)),rows=rows,scope='Invalid isomorphs contradict the translated-copy premise; they do not by themselves refute an unknown-source cipher.'))
clock('relative_shift_checkpoint',counts=dict(collections.Counter(r['status'] for r in rows)))
