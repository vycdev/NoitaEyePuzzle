"""Exact212 replay, with byte-identical legacy code; never runs old mains."""
import sys,json,time,datetime,hashlib,csv,math
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'legacy212'))
import common as O
import language as L
import experiment as E
import classes170 as C

def main():
    start=time.monotonic();books=L.read_books();maps,ranks=L.rank_maps(books)
    assert maps==O.load('MAPS.json')['maps']
    reference=O.load('STAGE2_PILOT.json');out=[];models={}
    for a in (4,6):
        lm,tr=L.build(books,maps,a);models[a]=lm
        if a==4:
            for b in books:
                if not b['heldout']:continue
                x=L.mapped(b,maps,a);s=-lm.named([x])/len(x)/math.log(2)
                old=next(r['order3_bits'] for r in reference['cross_entropy'] if r['a']==a and r['book']==b['book'])
                assert s==old,(s,old)
                out.append(dict(a=a,book=b['book'],language=b['language'],order3_bits=s,exact=True))
    rows=[];a=6;lm=models[a];LENGTH=137
    for i in range(64):
        lang='en' if i%2==0 else 'fi';b=next(b for b in books if b['heldout'] and b['language']==lang)
        x=L.mapped(b,maps,a);r=O.rng(212000000+i,'pilot_6_137');s=r.randrange(len(x)-LENGTH);pt=x[s:s+LENGTH].tolist();sh=pt.copy();r.shuffle(sh)
        rows.append(lm.anonymous([pt])-lm.anonymous([sh]))
    wins=sum(s>0 for s in rows);assert wins==51
    import statistics
    assert statistics.median(rows)==reference['pilots'][0]['anonymous3']['median_llr_nats']
    tag=212002100;p,pt,meta=E.natural(books,maps,4,tag);key=E.makekey(p,tag);ct=E.old.encode(key,pt);lm=models[4]
    C.rng=O.rng;walk=C.Walk(key,ct,tag,'margin');classes={};seen=set();attempts=0
    while len(classes)<32 and attempts<5000:
        length=C.LENGTHS[attempts%5];res=walk.endpoint(length,time.monotonic()+180);assert res is not None
        k,q=res;attempts+=1
        if C.canonical(q)==C.canonical(pt):continue
        sig=C.class_hash(q)
        if (sig,length) in seen:continue
        seen.add((sig,length));classes.setdefault(sig,lm.anonymous(q))
    score=lm.anonymous(pt);rank=1+sum(s>score for s in classes.values());margin=score-max(classes.values())
    saved=next(r for r in O.load('STAGE3_MARGIN.json')['cases'] if r['id']==tag)
    assert rank==saved['lm_only']['rank']==3 and margin==saved['lm_only']['margin']
    result=dict(passed=True,A4_order3_heldout=out,A6_anonymous_continuous_pilot=dict(wins=wins,pairs=64,median_llr_nats=statistics.median(rows),exact=True),productive_A4=dict(case=tag,rank=rank,margin_nats=margin,wrong_classes=len(classes),exact=True,walk_counters=walk.counters()),seconds=time.monotonic()-start,legacy_code=[dict(path=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted((ROOT/'legacy212').glob('*.py'))],utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    (ROOT/'STAGE0_PRECHECK.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
