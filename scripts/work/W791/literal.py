"""Call the literal engine and read all complete panels, including practice controls."""
import subprocess
from common import TMP, K, LOG, literal_parameters

def values(xs):
    return ' '.join(map(str,xs))

def literal(packets):
    data=[values(j for _,j in LOG)]
    for lang in (0,1):
        for word in K.KEYWORDS:
            for odd in (0,1):
                order,marked=literal_parameters(lang,word,False)
                data.append(values(K.ALPHA[lang].index(c) for c in order))
                data.append(str(sum(marked)))
    data.append(str(len(packets)))
    for name,d,w,frame,known in packets:
        data.extend([name,str(frame),values(known),values(d)])
        data.extend(str(len(row))+' '+values(row) for row in w)
    lines=subprocess.check_output([TMP/'literal'],input='\n'.join(data)+'\n',text=True).splitlines()
    out={name:{'stats':[],'readings':[]} for name,*_ in packets}
    for line in lines:
        tag,name,*args=line.split()
        record=out[name]
        if tag=='A':
            record.update(distinct=int(args[0]),cpu=float(args[1]))
        elif tag=='P':
            args=list(map(int,args))
            text=''.join(K.ALPHA[args[5]][i] for i in args[9:])
            record['readings'].append([args[:9],text])
        else:
            assert tag=='S'
            a=list(map(int,args))
            assert len(a)==11+27+31+150
            def sparse(start,stop):
                return {i:x for i,x in enumerate(a[start:stop]) if x}
            row=dict(zip('frame lang rev odd tried complete all legal first longest shortest'.split(),a[:11]))
            row.update(maxes=a[11:20],outside=a[20:29],whole=a[29:38],fill=sparse(38,69),stop=sparse(69,None))
            assert sum(row['fill'].values())==row['tried']
            assert sum(row['stop'].values())+sum(row['whole'])==9*row['complete']
            assert sum(row['outside'])==row['first']
            record['stats'].append(row)
    for name,d,w,frame,known in packets:
        record=out[name]
        assert len(record['stats'])==(1 if frame else 16)
        assert sum(sum(x['whole']) for x in record['stats'])==len(record['readings'])
        if not frame:
            assert sum(x['tried'] for x in record['stats'])==2*332*83*32
    return out
