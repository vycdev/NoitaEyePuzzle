from main import *
from local import bounds

def run():
    books=load_books()
    cfg=list(settings())
    rng=stream('frontier')
    data=[]
    for lang,(b,starts,meta) in books.items():
        small=starts[:128]
        trials=[]
        for tag,d,s,e,_ in cfg:
            key=key_for(rng,len(meta['alphabet']))
            xy=[encode(b[i:i+64],key,d,s,e)[0] for i in rng.sample(small,2)]
            trials.append(task('plant'+lang+'.'+tag,d,s,e,xy))
        # One practice file per language.
        path=TMP/('practice'+lang)
        path.write_bytes(b[:small[-1]+64])
        data.append(batch(path.name,small,trials).replace(path.name,path.name+' 0 '+str(path.stat().st_size),1))
    panels,_=eyes()
    for lang,(b,starts,_) in books.items():
        l,h=bounds(lang,b)
        data.append(batch(lang,starts,[task(lang+'.'+k,d,s,e,wires) for k,d,s,e,wires in settings(panels)]).replace(lang,f'{lang} {l} {h}',1))
    exe=build('frontier')
    t=time.perf_counter()
    with (TMP/'boundary.log').open('w') as err,(TMP/'boundary.txt').open('w') as out:
        subprocess.run([exe],cwd=TMP,input=''.join(data),text=True,stdout=out,stderr=err,timeout=480,check=True)
    rows={}
    for line in (TMP/'boundary.txt').read_text().splitlines():
        k,*nums=line.split()
        rows[k]=list(map(int,nums))
        print(k,rows[k])
    assert len(rows)==48
    save('frontier',dict(seconds=time.perf_counter()-t,fields='shared separate E4max E4starts E4inVerse visits joinsA joinsB postings blocks'.split(),rows=rows))
if __name__=='__main__':run()
