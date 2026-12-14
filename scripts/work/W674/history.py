"""Finite bridge across the public snapshot series. Never execute upstream text."""
from sources import R,G,read,desc,RAW,json,time,subprocess
from release import RELEASE
from lex import lex,find
import re,collections,hashlib
BASE=RAW+RELEASE.split('Builds-data-contents/')[0]
PATHS=['gun/gun.lua','gun/procedural/gun_procedural.lua','gun/procedural/gun_procedural_better.lua',
       'gun/procedural/wand_petri.lua','perks/perk.lua','lib/utilities.lua']

def main():
    start=time.monotonic()
    listing=read(BASE+'README.md',G/'builds.md')
    table=[]
    for ln in listing.decode().splitlines():
        if ln.startswith('|') and ln.count('|')==4 and not ln.split('|')[3].strip():
            date,manifest=ln.split('|')[1:3]
            mid=re.search(r'\d+',manifest).group()
            table.append([date.split('–')[0].strip(),mid])
    assert len(table)==42
    cache=G/'history';cache.mkdir(exist_ok=True)
    index={};files={};status=collections.Counter();used={}
    for i,(date,mid) in enumerate(table):
        row=[]
        for path in PATHS:
            url=BASE+'Builds-data-contents/'+mid+'/scripts/'+path
            if mid=='2326595580679356504':
                b=(G/'release/scripts'/path).read_bytes()
            else:
                r=subprocess.run(['curl','-q','-sSL','--retry','2','--max-time','20','--max-filesize','131072',
                                  '-w','%{http_code}',url],stdout=subprocess.PIPE)
                code=r.stdout[-3:].decode(errors='replace')
                if r.returncode or code!='200':
                    missing='curl'+str(r.returncode) if r.returncode else code
                    status[missing]+=1;row.append(missing);continue
                b=r.stdout[:-3]
            status['ok']+=1
            sha=desc(b)[1]
            if sha not in files:
                (cache/(sha+'.lua')).write_bytes(b)
                tok=list(lex(b.decode(errors='replace')))
                f=find(tok)
                words=[s for s,n in tok]
                samples=[]
                for k,s in enumerate(words):
                    if s=='for' and tok[k][1] in f.get('down',[]):
                        snippet=' '.join(words[k:k+45])
                        samples.append(hashlib.sha256(snippet.encode()).hexdigest()[:16])
                files[sha]=dict(size=len(b),sites=f,loops=samples)
            row.append(sha)
        index[mid]=row
        print(i,date,mid,status,flush=True)
    out=dict(base=BASE,readme=desc(listing),rows=table,paths=PATHS,index=index,status=status,
             files=files,seconds=time.monotonic()-start)
    (R/'history.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
