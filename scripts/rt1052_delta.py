"""Refresh only changed committed metadata after the complete all-lane audit."""
from rt1052_common import *
from rt1052_stage0 import DENY,STEPS
def audit_delta():
    clock('preplant_delta_start');base=read(G/'freshness_PREPLANT.json');ids=set(base['ids']);hashes=set(base['hashes']);rows=[];heads=[]
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
    def eligible(p):
        if any(v in p.lower()for v in DENY)or not p.endswith('.json')or len(Path(p).parts)!=3:return False
        if not any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p)for n in STEPS):return False
        if re.search(r'EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I):return False
        if not re.search(r'RESERV|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE|SELECTION|PINS',Path(p).name,re.I):return False
        return '1051'not in p or bool(re.search(r'RESERV|SOURCE|BOOK|PINS',Path(p).name,re.I))
    def walk(x,k=''):
        if isinstance(x,dict):
            for kk,v in x.items():walk(v,kk.lower())
        elif isinstance(x,list):
            if any(s in k for s in ['book','used_ids','reserved_ids','source_ids','reserved_or_used']):ids.update(int(v)for v in x if isinstance(v,(str,int))and str(v).isdigit())
            for v in x:walk(v,k)
        elif isinstance(x,int)and k in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(x)
        elif isinstance(x,str):
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)));hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
    for prior in base['heads']:
        root=Path(prior['root']);ref=prior['ref'];new=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(root=str(root),ref=ref,head=new))
        if new==prior['head']:continue
        changed=subprocess.check_output(['git','diff','--no-renames','--name-only',prior['head'],new,'--','results'],cwd=root,text=True).splitlines()
        safe=[p for p in changed if eligible(p)]
        for p in safe:
            proc=subprocess.run(['git','show',new+':'+p],cwd=root,capture_output=True)
            if proc.returncode:continue # A deleted metadata file stays conservatively reserved.
            raw=proc.stdout;walk(json.loads(raw));rows.append(dict(root=str(root),head=new,path=p,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
    result=dict(ids=sorted(ids),hashes=sorted(hashes),heads=heads,base=pin(G/'freshness_PREPLANT.json'),changed_files=rows,rule='Complete prior audit plus every changed allowed metadata blob at latest committed clone HEADs and freshly fetched origin/main; deleted reservations conservatively retained; protected aliases excluded before blob reads.')
    write(G/'freshness_DELTA_V2.json',result);write(R/'FRESHNESS_DELTAV2_1052.json',dict(status='PASS',inventory=pin(G/'freshness_DELTA_V2.json'),base=pin(G/'freshness_PREPLANT.json'),changed_metadata=len(rows),heads=heads));clock('preplant_delta_complete',changed=len(rows))
    return result
