"""Public natural-prose preparation with source-only freshness decisions."""
from m71_996_common import *
import urllib.request, unicodedata
def fetch(alpha,bid,min_chars=30000):
    p=G/'books'/f'pg{bid}.txt'; url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    if not p.exists():
        request=urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle-local-hobby-research/1.0'})
        with urllib.request.urlopen(request,timeout=35) as response: p.write_bytes(response.read())
    raw=p.read_text(encoding='utf-8-sig')
    a=re.search(r'\*\*\* START OF .*?\*\*\*',raw); z=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
    lang=re.search(r'^Language:\s*(.*)',raw,re.M); title=re.search(r'^Title:\s*(.*)',raw,re.M)
    assert a and z and lang and lang[1].strip()==('English' if alpha=='A27' else 'Finnish'), 'LANGUAGE_OR_FRAMING'
    text=''.join(c for c in unicodedata.normalize('NFC',raw[a.end():z.start()]).lower() if c in ALPH[alpha])
    assert len(text)>=min_chars, 'SOURCE_SHORT'
    (G/'books'/f'{alpha}_{bid}.txt').write_text(text)
    return dict(book=bid,alphabet=alpha,title=title[1].strip() if title else '',url=url,raw_sha256=sha(p),normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),collapsed_sha256=hashlib.sha256(' '.join(text.split()).encode()).hexdigest(),characters=len(text))
def screen():
    rows=[fetch(a,b) for a,bs in {'A27':[4980,2917],'A30':[11940,13593]}.items() for b in bs]
    write(R/'SCREEN_SOURCES996.json',dict(rows=rows,screen_and_pilot_books={'A27':[4980,2917],'A30':[11940,13593]},not_fresh_gate_books=True))
def inventory():
    files=subprocess.check_output(['git','ls-files','results/*/SOURCE*.json','results/*/BOOKS*.json','results/*/FRESHNESS*.json'],text=True).splitlines()
    forbidden=['/generated/','joint_long_964','jl964','/n1x995','/naming_1x_995','/nfn994','/numeric_free_naming_994','/a30fn993','/clrt992']
    paths=sorted({p for p in files if not any(s in p for s in forbidden) and not p.startswith(str(R.relative_to(ROOT))+'/')})
    write(R/'SOURCE_ALLOWLIST996.json',dict(before_reads=True,paths=paths,excluded_namespaces=forbidden,selection='Git-index filenames SOURCE*, BOOKS*, FRESHNESS* only, no recursive content search. Read only public source metadata. No long-job file access.'))
    old=read(R/'COMMITTED_BOOKS996.json'); ids=set(old['excluded_ids']); hs=set(old['excluded_hashes']); audit=[]
    def walk(x):
        if isinstance(x,dict):
            for k,v in x.items():
                if k.isdigit() and 1<int(k)<100000: ids.add(int(k))
                if k in ['book','bid','book_id'] and isinstance(v,int): ids.add(v)
                walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
        elif isinstance(x,int) and 1<x<100000: ids.add(x)
        elif isinstance(x,str):
            if re.fullmatch('[a-f0-9]{64}',x): hs.add(x)
            for n in re.findall(r'(?:pg|epub/)(\d+)',x): ids.add(int(n))
    for p in paths:
        walk(read(ROOT/p)); audit.append(dict(path=p,sha256=sha(ROOT/p)))
    ids.update([4980,2917,11940,13593])
    return ids,hs,audit
def gate():
    ids,hashes,audit=inventory()
    # Reserve candidate order before fetching or creating any gate packet.
    candidates={'A27':list(range(71001,71101)),'A30':list(range(79001,79161))}
    write(R/'GATE_SOURCE_PLAN996.json',dict(candidate_order=candidates,selection='First four metadata-valid >=100000-character books per needed alphabet, disjoint book IDs and raw/exact/collapsed normalized hashes against committed inventory and screen sources. No language scoring or plant construction during selection.',excluded_ids=sorted(ids),excluded_hashes=sorted(hashes),audit=audit,before_gate_generation=True))
    needed=sorted({r['alphabet'] for r in read(R/'SCREEN996.json')['rows'] if r['label']=='MECH_COMPATIBLE'})
    chosen={}; rows=[]
    for alpha in needed:
        chosen[alpha]=[]
        for bid in candidates[alpha]:
            if bid in ids: continue
            try:
                row=fetch(alpha,bid,100000)
                assert not hashes.intersection({row[k] for k in ['raw_sha256','normalized_sha256','collapsed_sha256']}), 'SOURCE_HASH_COLLISION'
                chosen[alpha].append(bid); rows.append(row)
            except Exception as e: rows.append(dict(book=bid,alphabet=alpha,rejected=str(e)))
            clock('gate_source_checkpoint',alphabet=alpha,book=bid,chosen=len(chosen[alpha]))
            if len(chosen[alpha])==4: break
        assert len(chosen[alpha])==4, ('PUBLIC_SOURCE_EXTERNAL_BLOCKER',alpha)
    write(R/'GATE_SOURCES996.json',dict(label='FRESHNESS_PASS',chosen=chosen,rows=rows,source_plan_sha256=sha(R/'GATE_SOURCE_PLAN996.json'),allowlist_sha256=sha(R/'SOURCE_ALLOWLIST996.json'),metadata_only_selection=True,scope='All public committed source metadata in the frozen allowlist plus inherited excluded reservations; no private inputs or job copy.'))
if __name__=='__main__': stage('sources_'+sys.argv[1],{'screen':screen,'gate':gate}[sys.argv[1]])
