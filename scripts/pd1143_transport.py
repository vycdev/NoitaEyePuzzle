"""Synthetic copied-passage transport at variable, unpublished starts."""
from pd1143_drive_models import *
def run():
    clock('stage2_variable_copy_transport_before');rows=[]
    for d in DESIGNS:
        cases=[]
        for case in range(8):
            seed=1143299000+case;rr=random.Random(seed);starts=[rr.randrange(70,121) for _ in range(3)];block=[]
            for _ in range(40):block.append(rr.choice([a for a in range(27) if a not in block[-2:]]))
            pt=[]
            for start in starts:
                for attempt in range(1000):
                    row=[rr.randrange(27) for _ in range(49)]
                    for t in range(49,180):
                        if start<=t<start+40:a=block[t-start]
                        else:a=rr.choice([a for a in range(27) if a not in row[max(49,len(row)-2):]])
                        row.append(a)
                    if all(row[t] not in row[max(49,t-2):t] for t in range(49,180)):break
                else:raise RuntimeError('DECLARED_TRANSPORT_SOURCE_LIMIT')
                pt.append(row)
            key=key_draw(d,seed);ct=encode(d,key,pt);assert literal(d,key,pt)==ct
            memory=(1 if d['mode'] in [0,2] else 2) if d['source']=='P' else 0
            for i,j in itertools.combinations(range(3),2):
                x=ct[i][starts[i]+memory:starts[i]+40];y=ct[j][starts[j]+memory:starts[j]+40];assert pattern(x)==pattern(y)
            cases.append(dict(seed=seed,starts=starts,length=40,context_discarded=memory,matching_transport_length=40-memory,all3pair_transports=True))
        rows.append(dict(design=d['id'],cases=cases))
    write(R/'VARIABLE_COPY_TRANSPORT1143.json',dict(status='PASS',designs=12,packets=96,pair_transports=288,rows=rows,starts='Three independent70..120starts on180character synthetic bodies, all beyond the earlier published<=60origins. No source coordinates enter the encoder.',source='Random27rank no-lag1/2-echo suffixes. This deliberately retains the C/E source degeneration; P transport follows its finite source memory. Not additional1054, power or gate credit.'))
    clock('stage2_variable_copy_transport_complete')
if __name__=='__main__':run()
