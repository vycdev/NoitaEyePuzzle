from joint import *
def main():
    key=sys.argv[1]
    P,S=read();parts=sum(split(P,S,key),[])
    seed=int.from_bytes(hashlib.sha256(f'W613|construct_{key}|0'.encode()).digest()[:4],'big')
    data=f'{seed} {len(parts)}\n'+''.join(str(len(p))+' '+' '.join(map(str,p))+'\n' for p in parts)
    out={}
    result=subprocess.check_output([G/'construct'],input=data,text=True)
    for line in result.splitlines():
        if line.startswith('end'):
            _,count,cpu=line.split()
            out.update(proposals=int(count),cpu=float(cpu))
            continue
        k,x=line.split()
        assert len(x)==83 and x.count('?')==int(k) and max(x.count('A'),x.count('B'))<=41
        actual=[construct(p,x) for p in parts]
        assert all(actual)
        chars=[set() for _ in range(83)]
        for p,q in zip(parts,actual):
            for v,z in zip(p,q):chars[v].add(z)
        out[k]=dict(exclusive=[x.count('A'),x.count('B')],used_both=sum(len(z)>1 for z in chars))
    print(key,out)
    (D/f'construct_{key}.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
