"""Input-only P1 adapter and independent physical/source acceptance."""
import json, subprocess,time
import common555 as c
c.install();c.history()

def propose(packet,stem,cap,seed=555):
    start=time.monotonic();p=packet['params'];target=c.ROOT/f'generated/solver/{stem}.native'
    target.write_text(' '.join(map(str,[p['n'],p['a'],p['f'],p['m']]))+'\n'+
        '\n'.join(' '.join(map(str,[len(row),*row])) for row in packet['ciphertext'])+'\n'+
        ' '.join(map(str,[p['motif_min'],*p['motif_offsets'],*p['prefix']]))+'\n')
    raw=target.with_suffix('.tsv')
    result=subprocess.run([str(c.ROOT/'generated/actions555'),str(target),str(raw),str(max(.001,cap-(time.monotonic()-start)))],
        capture_output=True,text=True,check=True)
    native=json.loads(result.stderr);classes=[]
    from solver270 import parse_witness,legal,physical
    from source_probability import probability
    for line in raw.read_text().splitlines():
        encoded,ss,rr,*pairs=line.split('\t');read=list(map(int,rr.split(',')))
        F=read+sorted(set(range(p['n']))-set(read))[:p['f']-p['a']]
        key=parse_witness([ss,rr,','.join(map(str,sorted(F))),*pairs],p)
        flat=tuple(map(int,encoded));assert flat==c.canon(flat)
        text=c.history().split(flat,p['lengths'])
        assert legal(key) and physical(key,text)==packet['ciphertext']
        assert c.history().old.encode(key,text)==packet['ciphertext']
        assert c.history().old.decode(key,packet['ciphertext'])==text
        source=probability(p,text)
        if source:classes.append(dict(plaintext=flat,key=key,source=str(source)))
    out=dict(tag=packet['tag'],classes=classes,complete=native['complete'],final_status=native['final_status'],
        native=native,seconds=time.monotonic()-start)
    c.save(f'generated/solver/{stem}.output.json',out);return out
