"""One-time continuation after interrupted wide B. Fresh runs use wide.py B."""
from wide import *

def resume():
    path=G/'wideB.log'
    first=path.read_bytes()
    lines=first.decode().splitlines()
    lang,count,size,cpu,*vals=lines[-1].split()
    count,size=int(count),int(size)
    assert (lang,count,size)==('ENns',491520,658352)
    assert not (OUT/'wideB.json').exists()
    src={}
    for name,(a,text,_) in reversed(list(books().items())):
        src[name]=(a,text)
        src[name+'ns']=(a-1,text.replace(bytes([a-1]),b''))
    ctrl=controls(src)
    tr={k:v for k,v in prepare().items() if k.endswith('E1')}
    head=''.join(map(line,tr.values()))
    data=head+''.join(line([name,a,len(text)])+line(text) for name,(a,text) in src.items())
    original=json.loads((OUT/'wideA.json').read_bytes())
    assert sha(data.encode())==original['input_sha256']
    a,text=src[lang]
    suffix=text[count:]
    inp=head+line([lang,a,len(suffix)])+line(suffix)
    start=time.perf_counter()
    log,rc=run_native([G/'orbit','BX'],inp)
    elapsed=time.perf_counter()-start
    assert not rc
    base=list(map(int,vals))
    for ln in log.splitlines():
        key,n,amount,tm,*v=ln.split()
        assert key==lang and int(amount)==size-count
        total=[max(x,y) if i<56 and i%7==3 else x+y for i,(x,y) in enumerate(zip(base,map(int,v),strict=True))]
        assert float(cpu)+float(tm)<1450
        lines.append(line([lang,count+int(n),size,float(cpu)+float(tm),*total]).strip())
    end={}
    positions={name:0 for name in src}
    for ln in lines:
        name,num,numall,seconds,*v=ln.split()
        assert int(numall)==len(src[name][1])-79
        assert int(num)==min(positions[name]+16384,int(numall))
        positions[name]=int(num)
        hist=list(map(int,v[-41:]))
        totals=np.array(v[:-41],dtype='i8').reshape(8,7)
        assert sum(hist)==int(num) and np.all(totals[:,0]==sum(i*l for i,l in enumerate(hist)))
        end[name]=dict(count=int(num),size=int(numall),cpu=float(seconds),hist=hist,stats=totals.tolist())
    for name,r in end.items():
        assert r['count']==r['size'] and r['hist']==original['results'][name]['hist']
    assert path.read_bytes()==first
    (G/'wideB.before.log').write_bytes(first)
    (G/'wideB.suffix.log').write_text(log)
    path.write_text('\n'.join(lines)+'\n')
    resume_info=dict(before_sha256=sha(first),suffix_sha256=sha(log.encode()),suffix_input=sha(inp.encode()),
                     resume_offset=count,checkpoint_cpu=float(cpu),suffix_wall_s=elapsed)
    save('wideB',dict(controls=ctrl,rc=rc,wall_s=None,continuation=resume_info,input_sha256=sha(data.encode()),
         traces=original['traces'],columns=original['columns'],results=end))
    compare()
if __name__=='__main__':resume()
