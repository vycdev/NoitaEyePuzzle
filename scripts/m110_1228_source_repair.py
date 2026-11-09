"""Correct the missed1223metadata and reserve replacement Finnish books.

The task asks for disjoint books in1204–1227. This audit collects actual books
and explicit role pools in those committed protocols, not every inherited PG
catalogue candidate ever enumerated.1226remains outside the permitted boundary.
"""
from m110_1228_stage0 import fetch,norm
from m110_1228_common import *
def main():
    setup();clock('source_repair');paths=set();refs=[]
    for f in ['results/relabeljoin_1224_20261109/RESERVATIONS1224.json','results/s2chost_1223_20261109/RESERVATIONS1223.json','results/coreskel3_1225_20261109/RESERVATIONS1225.json']:
        x=json.loads(subprocess.check_output(['git','show','HEAD:'+f]));paths.add(f)
        for p in x.get('metadata',[]):
            s=p['path']
            if s.startswith('results/') and re.search(r'(?:RESERVATION|SOURCE|BOOK).*?(?:120[4-9]|121[0-9]|122[0-5])',s,re.I) and not any(z in s for z in ('contgate_1226','nearcopy_1227')):paths.add(s)
    paths.add('results/marathon109_1222_20261109/RESERVATIONS_REFRESH1222.json');paths.add('results/nearcopy_1227_20261109/RESERVATIONS1227.json')
    ids=set();titles=set();records=[]
    def visit(x,key='',parent=''):
        if isinstance(x,dict):
            if 'book' in x and isinstance(x['book'],(int,str)):
                ids.add(x['book']);records.append(dict(book=x['book'],language=x.get('language'),title=x.get('title'),role=x.get('role')))
            if 'title' in x and isinstance(x['title'],str):titles.add(norm(x['title']))
            for k,v in x.items():
                if k.lower() not in ('metadata','excluded_books','excluded_ids','numeric_union','strict_previous_union','prior_union','inherited_union','previous_union'):
                    visit(v,k,parent)
        elif isinstance(x,list):
            if key in ('English','Finnish'):
                for v in x:
                    if isinstance(v,(int,str)):ids.add(v)
            for v in x:visit(v,key,parent)
    for p in sorted(paths):
        try:data=subprocess.check_output(['git','show','HEAD:'+p])
        except subprocess.CalledProcessError:continue
        x=json.loads(data);visit(x);refs.append(dict(path=p,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    selected=[79948,79900,79898,79897,79754]
    assert not set(selected)&ids,(selected,set(selected)&ids)
    dump('SOURCE_REUSE_CORRECTION1228',dict(utc=utc(),missed_metadata='results/s2chost_1223_20261109/RESERVATIONS1223.json',overlap=['RB:suomala-46','RB:asiamies'],
        impact='All original2400FIadmission draws and completedtail0/1FIpanels reused1223books; no independent fresh-FIadmission credit. Their outputs/negative roots stay preserved; no gate credit was ever earned. Tail002was interrupted during physical construction before any root/Eyecall.',
        source_control_scope='Known-key correctness is unaffected by prior corpus reuse. Literal fixed keys do not use these books. Exact S3root contradictions are corpus-independent.',
        repair='Prospectively selected newPGFIworks from direct1204-1225and1227actualbook/explicit-role metadata. Inherited catalogue-only candidate/exclusion arrays are not treated as actual1204-1227book use. No all-history freshness claim. Exact1226disjointness still cannot be audited under the task boundary.',refs=refs,actual_role_book_count=len(ids),replacement_ids=selected))
    res=dict(utc=utc(),metadata=refs,selected=[dict(book=b,language='FI',role=r,url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt') for b,r in zip(selected,['panel','panel','pilot','gate','contrast'])],
        disjoint_declared1204_1225_1227=True,disjoint1226='NOT_CERTIFIED_ACCESS_BOUNDARY',no_plants=True,scope='Actual books/explicit role pools for the task-specified last24steps, including rejected candidate selections; not inherited catalogue inventories from all historical steps.')
    dump('RESERVATIONS_REPAIR1228',res);books=[]
    for e in res['selected']:
        raw=G/f"books/REPAIR_PG{e['book']}.raw.txt";body=G/f"books/REPAIR_PG{e['book']}.body.txt";s=fetch(e['url'],raw)
        a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z
        h=s[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='Finnish';title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();assert norm(title) not in titles
        text=s[a.end():z.start()];tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()));counts={k:tok[k] for k in ('ja','että','och','det','the','and')};assert len(text)>20000 and counts['ja']>=20 and counts['että']>=2 and counts['ja']>4*(counts['och']+1)
        body.write_text(text);books.append(e|dict(title=title,raw=pin(raw),body=pin(body),content_counts=counts));print(e['book'],title,counts,flush=True)
    old=read(R/'SOURCES1228.json');en=[x for x in old['books'] if x['language']=='EN']
    dump('SOURCES_REPAIR1228',dict(utc=utc(),status='CONTENT_VERIFIED',books=en+books,prior_version=pin(R/'SOURCES1228.json'),claim='Fresh against accessible direct book-role metadata1204-1225and1227; no all-history independence and no1226audit claim.'))
    res['sources']=pin(R/'SOURCES_REPAIR1228.json');res['complete']=True;dump('RESERVATIONS_REPAIR1228',res)
    checkpoint('source audit correct1223reuse and reserve verified replacement Finnish books')
if __name__=='__main__':main()
