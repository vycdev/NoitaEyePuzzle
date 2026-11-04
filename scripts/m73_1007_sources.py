"""Public-source freshness plan; exact metadata allowlist, no other-task code."""
from m73_1007_common import *
import urllib.request, unicodedata
def walk(x,ids,hashes):
    if isinstance(x,dict):
        for k,v in x.items():
            if k.isdigit() and 1<int(k)<100000:ids.add(int(k))
            if k in ('book','bid','book_id') and isinstance(v,int):ids.add(v)
            walk(v,ids,hashes)
    elif isinstance(x,list):
        for v in x:walk(v,ids,hashes)
    elif isinstance(x,int) and 1<x<100000:ids.add(x)
    elif isinstance(x,str):
        if re.fullmatch('[a-f0-9]{64}',x):hashes.add(x)
        ids.update(map(int,re.findall(r'(?:pg|epub/)(\d+)',x)))
def plan():
    args=['git','ls-files','results/*99[0-9]*/*SOURCE*.json','results/*99[0-9]*/*FRESHNESS*.json','results/*100[0-5]*/*SOURCE*.json','results/*100[0-5]*/*FRESHNESS*.json']
    paths=subprocess.check_output(args,text=True).splitlines()
    forbidden=['finnish_natural_1004','fn1004','tc1006','tolerant_bound_1006','jl964','joint_long_964','naming_1x_995']
    paths=[p for p in paths if not any(x in p for x in forbidden)]
    # The inherited inventory contains the pre990 corpus union. Never open its
    # listed historical sources or forbidden paths; only this public metadata.
    paths+=['results/marathon71_996_20261104/COMMITTED_BOOKS996.json','results/marathon71_996_20261104/GATE_SOURCE_PLAN996.json','results/marathon72_1002_20261104/FRESHNESS1002.json']
    paths=sorted(set(paths));write(R/'SOURCE_ALLOWLIST1007.json',dict(before_reads=True,paths=paths,forbidden_filtered_before_content=True,forbidden=forbidden,filename_discovery='Git index source/freshness metadata names only; excluded1004filenames were displayed but no content opened. No filesystem recursive search.'))
    ids=set();hashes=set();audit=[]
    for p in paths:
        x=read(ROOT/p);walk(x,ids,hashes);audit.append(dict(path=p,sha256=sha(ROOT/p)))
    lane1=Path('/Users/vycdev/code/NoitaEyePuzzle')
    for p in ['results/naming_1x_995_20261104/FRESHNESS995.json','results/naming_1x_995_20261104/FRESHNESS_CLOSE995.json']:
        walk(read(lane1/p),ids,hashes);audit.append(dict(path=str(lane1/p),sha256=sha(lane1/p)))
    ids.update([4980,2917]);candidates=list(range(72040,72161))
    write(R/'GATE_SOURCE_PLAN1007.json',dict(before_gate_generation=True,candidate_order=candidates,excluded_ids=sorted(ids),excluded_hashes=sorted(hashes),audit=audit,selection='First4English public books with>=100000literal normalized characters, disjoint ID/raw/exact/collapsed hashes; metadata and length only. Same books for mechanisms, no across-model independence claim.',qualification='Forbidden ongoing1004/1006paths are never read. Freshness is checked against committed allowlisted corpus inventories, inherited reservations, and named995metadata in lane1; undisclosed concurrent choices cannot be audited.',screen_pilot_train_books=[4980,2917]))
def fetch():
    plan=read(R/'GATE_SOURCE_PLAN1007.json');ids=set(plan['excluded_ids']);hashes=set(plan['excluded_hashes']);rows=[];chosen=[]
    for bid in plan['candidate_order']:
        if bid in ids:continue
        url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/'books'/f'pg{bid}.txt'
        try:
            if not p.exists():
                req=urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle-local-hobby-research/1.0'})
                with urllib.request.urlopen(req,timeout=25)as response:p.write_bytes(response.read())
            text=p.read_text(encoding='utf-8-sig');la=re.search(r'^Language:\s*(.*)',text,re.M);ti=re.search(r'^Title:\s*(.*)',text,re.M)
            a=re.search(r'\*\*\* START OF .*?\*\*\*',text);z=re.search(r'\*\*\* END OF .*?\*\*\*',text)
            assert la and la[1].strip()=='English'and a and z,'LANGUAGE_OR_FRAMING'
            norm=''.join(c for c in unicodedata.normalize('NFC',text[a.end():z.start()]).lower()if c in ALPH['A27'])
            assert len(norm)>=100000,'SOURCE_SHORT'
            row=dict(book=bid,alphabet='A27',url=url,title=ti[1].strip()if ti else'',raw_sha256=sha(p),normalized_sha256=hashlib.sha256(norm.encode()).hexdigest(),collapsed_sha256=hashlib.sha256(' '.join(norm.split()).encode()).hexdigest(),characters=len(norm))
            assert not hashes.intersection(row[k]for k in ['raw_sha256','normalized_sha256','collapsed_sha256']),'SOURCE_HASH_COLLISION'
            (G/'books'/f'A27_{bid}.txt').write_text(norm);chosen.append(bid);rows.append(row)
        except Exception as e:rows.append(dict(book=bid,url=url,rejected=repr(e)))
        write(R/'GATE_SOURCES1007.json',dict(label='PREPARING',chosen=chosen,rows=rows,plan_sha256=sha(R/'GATE_SOURCE_PLAN1007.json')))
        clock('public_source_checkpoint',book=bid,chosen=len(chosen))
        if len(chosen)==4:break
    assert len(chosen)==4,('PUBLIC_SOURCE_EXTERNAL_BLOCKER',rows)
    write(R/'GATE_SOURCES1007.json',dict(label='FRESHNESS_PASS',chosen=chosen,rows=rows,plan_sha256=sha(R/'GATE_SOURCE_PLAN1007.json'),qualification=plan['qualification']))
if __name__=='__main__':stage('sources_'+sys.argv[1],{'plan':plan,'fetch':fetch}[sys.argv[1]])
