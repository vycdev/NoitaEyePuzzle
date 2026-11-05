from rt1052_common import *
DENY=['joint_long','jl964','longjob','long_job','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
STEPS={1004,*range(1006,1052)}
def audit(tag):
    clock('audit_'+tag)
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
    rows=[];cache={};ids=set();hashes=set();fields=[];coverage=set();heads=[]
    def walk(x,k='',trail=''):
        if isinstance(x,dict):
            for kk,v in x.items():walk(v,kk.lower(),trail+'/'+k)
        elif isinstance(x,list):
            if any(s in k for s in ['book','used_ids','reserved_ids','source_ids','reserved_or_used']):
                vv=[int(v)for v in x if isinstance(v,(str,int))and str(v).isdigit()];ids.update(vv);fields.append(dict(field=k,ids=vv))
            for v in x:walk(v,k,trail)
        elif isinstance(x,int)and k in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(x)
        elif isinstance(x,str):
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)))
            hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
    for lane in range(1,16):
        root=ROOT.with_name('NoitaEyePuzzle'if lane==1 else f'NoitaEyePuzzle-lane{lane}')
        if not(root/'.git').exists():continue
        for ref in (['HEAD','origin/main']if root==ROOT else ['HEAD']):
            head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(root=str(root),ref=ref,head=head))
            paths=subprocess.check_output(['git','ls-tree','-r','--name-only',head,'--','results'],cwd=root,text=True).splitlines()
            safe=[]
            for p in paths:
                if any(v in p.lower()for v in DENY):continue
                if not p.endswith('.json')or len(Path(p).parts)!=3:continue
                if not any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p)for n in STEPS):continue
                if re.search(r'EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I):continue
                if not re.search(r'RESERV|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE|SELECTION|PINS',Path(p).name,re.I):continue
                # Step1051 contributes reservation/source metadata only.
                if '1051' in p and not re.search(r'RESERV|SOURCE|BOOK|PINS',Path(p).name,re.I):continue
                safe.append(p)
            raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n'for p in safe).encode());pos=0
            for p in safe:
                end=raw.index(b'\n',pos);size=int(raw[pos:end].split()[-1]);pos=end+1;data=raw[pos:pos+size];pos+=size+1;h=hashlib.sha256(data).hexdigest()
                rows.append(dict(root=str(root),head=head,path=p,sha256=h,bytes=size));coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
                if h not in cache:
                    cache[h]=True
                    try:walk(json.loads(data))
                    except ValueError:pass
    inv=dict(files=rows,ids=sorted(ids),hashes=sorted(hashes),explicit_fields=fields,heads=heads,coverage=sorted(coverage),missing_steps=sorted(STEPS-coverage))
    write(G/f'freshness_{tag}.json',inv)
    write(R/f'FRESHNESS_{tag}1052.json',dict(inventory=pin(G/f'freshness_{tag}.json'),manifests=len(rows),unique_blobs=len(cache),coverage=sorted(coverage),missing_steps=sorted(STEPS-coverage),filter=DENY,heads=heads))
    return inv
def main():
    clock('stage0_start')
    assets=[P1,ROOT/'scripts/hy1019_engine.cpp']
    for d,names in [('hybrid_naming_1019_20261104',['BUILD1019','HYBRID1019','GATE_A27','GATE_A30','GATE_INPUT_SEAL_A27','GATE_INPUT_SEAL_A30','GATE_OUTPUT_SEAL_A27','GATE_OUTPUT_SEAL_A30']),('redteam_hybrid_1023_20261104',['VERDICT1023','EXPOSED1023','FRESH1023']),('root_prior_1048_20261105',['STAT_SPEC1048','PILOT_RANKS1048','PILOT_INPUT_SEAL1048','PREDICTIONS1048','LETTER_MODELS1048']),('grow_prior_1040_20261105',['PLANTS1040','RESERVATIONS1040','SOURCE_QUALITY_CORRECTION1040'])]:
        assets += [ROOT/'results'/d/(n+'.json')for n in names]
    assets += [ROOT/'scripts'/n for n in ['gp1040_plants.py','gp1040_sources.py','rp1048_predict.cpp']]
    assets += [MODELS/f'A{a}_order5.bin'for a in [27,30]]
    assets += [ROOT/'notes'/n for n in ['HYBRID_NAMING_20261104.md','REDTEAM_HYBRID_NAMING_20261104.md','ROOT_PRIOR_20261105.md','GROW_PRIOR_20261105.md']]
    assert sha(P1)==read(ROOT/'results/hybrid_naming_1019_20261104/BUILD1019.json')['binary_sha256']
    write(R/'PINS1052.json',dict(start_utc=START.isoformat(),files=[pin(p)for p in assets],eye_read=False,workers=2,machine_budget_minutes=200,closeout_reserved_minutes=20))
    inv=audit('INITIAL');used=set(inv['ids']);books=[]
    for a in [27,30]:
        catalog=read(L3/f'results/skeleton_fields_1026_20261104/generated/CATALOG_A{a}.json')['ids'];random.Random(1052000000+a).shuffle(catalog)
        chosen=[i for i in catalog if i not in used][:16];assert len(chosen)==16
        books += [dict(A=a,book=i,role='reserved_candidate',used=False)for i in chosen];used.update(chosen)
    write(R/'RESERVATIONS1052.json',dict(status='RESERVED_BEFORE_PLANTS',books=books,used_ids=[],reserved_ids=[b['book']for b in books],seeds='1052xxxxxx',audit=pin(R/'FRESHNESS_INITIAL1052.json'),plant_count=0,refresh_before_planting=True))
    clock('stage0_complete',reserved=len(books),manifests=len(inv['files']))
if __name__=='__main__':main()
