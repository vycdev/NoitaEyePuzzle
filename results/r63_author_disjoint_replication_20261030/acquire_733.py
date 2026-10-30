import pathlib,json,datetime,time,urllib.request,hashlib,re
D=pathlib.Path(__file__).resolve().parent
books=[(11,'en','Alice’s Adventures in Wonderland','Lewis Carroll / Charles Lutwidge Dodgson'),(1661,'en','The Adventures of Sherlock Holmes','Arthur Conan Doyle'),(2160,'en','The Expedition of Humphry Clinker','Tobias Smollett'),(345,'en','Dracula','Bram Stoker'),(768,'en','Wuthering Heights','Emily Brontë / Ellis Bell'),(4300,'en','Ulysses','James Joyce'),(47398,'fi','Muistoja Naantalista','Theodolinda Hahnsson'),(56825,'fi','Aili','Maila Talvio / Maila Mikkola'),(53469,'fi','Leeni','Hilda Tihlä'),(73036,'fi','Merkillisiä tapahtumia','Eino Into Parmanen'),(49120,'fi','Kilpakosijat','Maiju Lassila / Algot Untola'),(79167,'fi','Yösalo','Jalmari Hahl')]
exclusions={'Charles Dickens':['1400 Great Expectations','98 A Tale of Two Cities'],'Jane Austen':['1342 Pride and Prejudice'],'Elias Lönnrot / traditional oral contributors':['5186 and 7000 Kalevala; compiler not sole original creator; Crawford translator'], 'Aleksis Kivi':['11940 Seitsemän veljestä'],'Juhani Aho / Johannes Brofeldt':['13691 Lastuja I–III','13920 Kevät ja takatalvi','10481 Rautatie','13593 Yksin'], 'Zacharias Topelius':['36190 Välskärin kertomuksia 1; Finnish translator Juhani Aho'], 'Jacob Grimm and Wilhelm Grimm':['45046 Koti-satuja'], 'Mark Twain / Samuel Clemens':['74 Tom Sawyer','76 Huckleberry Finn'],'Mary Wollstonecraft Shelley':['84 Frankenstein'],'Charlotte Brontë / Currer Bell':['1260 Jane Eyre'],'Herman Melville':['2701 Moby-Dick'],'Minna Canth / Ulrika Wilhelmina Johnson':['10492 Agnes','13140 Hanna'],'Arvid Järnefelt':['13682 Isänmaa'],'Teuvo Pakkala':['13733 Elsa']}
def put(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
candidates=[dict(id=i,language=l,title=t,author=a,landing_url=f'https://www.gutenberg.org/ebooks/{i}',text_url=f'https://gutenberg.pglaf.org/cache/epub/{i}/pg{i}.txt') for i,l,t,a in books]
freeze={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'ordered_primary':candidates,'ordered_reserves':[],'excluded_original_authors_and_works':exclusions,'eligibility':'Publicly accessible without login, public domain, correct language, usable prose, >=50000 normalized characters; no old work alternate editions, translations, or repackagings; one original author per work. Never substitute on encoder results.', 'normalization':'707 inherited JavaScript uppercase; strip first Gutenberg START line and first END marker, replace maximal non A-Z (EN) or non A-ZÄÖÅ (FI) runs with space and trim; no accent folding.', 'acquisition':'Gutenberg listed public mirror, one request per candidate, sequential 2s spacing, 30s request timeout, 8MB limit, no retries or bypass; 30 minute maximum','policy':['https://www.gutenberg.org/MIRRORS.ALL','https://www.gutenberg.org/policy/robot_access.html']}
p=D/'BIBLIOGRAPHY_FREEZE.json'
with p.open('x') as f: json.dump(freeze,f,ensure_ascii=False,indent=2); f.write('\n')
start=time.monotonic(); rows=[]
for b in candidates:
    if time.monotonic()-start>=1800: rows.append({**b,'status':'NOT_ATTEMPTED_TIME_LIMIT'}); continue
    try:
        req=urllib.request.Request(b['text_url'],headers={'User-Agent':'ResearchTextSubset/733 (public-domain texts)'})
        with urllib.request.urlopen(req,timeout=30) as r:
            raw=r.read(8000001); typ=r.headers.get('Content-Type'); final=r.url
        if len(raw)>8000000 or (typ and 'text/plain' not in typ): raise ValueError(f'length or content type {len(raw)} {typ}')
        s=raw.decode('utf-8-sig'); lang='English' if b['language']=='en' else 'Finnish'
        if not re.search(r'Language:\s*'+lang,s[:12000],re.I): raise ValueError('language header absent')
        if not re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I) or not re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I): raise ValueError('envelope absent')
        dest=D/'generated'/'texts'/f"pg{b['id']}.txt"; dest.write_bytes(raw)
        rows.append({**b,'status':'ACQUIRED_PENDING_JS_ELIGIBILITY','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'content_type':typ,'final_url':final,'path':str(dest.relative_to(D))})
    except Exception as e: rows.append({**b,'status':'ACCESS_FAILED','error':repr(e)})
    put(D/'ACQUISITION.json',{'started_utc':freeze['utc'],'elapsed_seconds':time.monotonic()-start,'attempts':rows})
    print(b['id'],rows[-1]['status'],flush=True)
    time.sleep(2)
put(D/'ACQUISITION.json',{'started_utc':freeze['utc'],'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-start,'attempts':rows})
