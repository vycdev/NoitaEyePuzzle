"""Read committed source descriptors only; reject protected namespaces first."""
from an1063_common import *
STEPS={1004,*range(1006,1063)}
DENY=['joint_long','jl964','longjob','long_job','lj1050','1045','1050','tt1015','tolerant_windows_1015','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
def audit(tag=''):
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
    ids={35414,49621,47634,75017};hashes=set();rows=[];seen=set();heads=[];coverage=set()
    def walk(x,key=''):
        if isinstance(x,dict):
            for k,v in x.items():walk(v,k.lower())
        elif isinstance(x,list):
            if any(v in key for v in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','reserved_gate','candidate_ids','retired_used']):
                ids.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
            for v in x:walk(v,key)
        elif isinstance(x,int) and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(x)
        elif isinstance(x,str):
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)))
            hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
    tags=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS']
    for lane in range(1,16):
        root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
        if not (root/'.git').exists():continue
        refs=['HEAD','origin/main'] if lane==1 else ['HEAD']
        for ref in refs:
            head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip()
            heads.append(dict(lane=lane,ref=ref,head=head))
            specs=[f':(glob)results/*/*{tag}*.json' for tag in tags]
            excludes=[':(exclude,icase)results/*'+v+'*' for v in DENY if '/' not in v]
            # Enumerate top-level JSON metadata only, applying namespace exclusions first.
            paths=subprocess.check_output(['git','ls-files','--',':(glob)results/*/*.json',*excludes],cwd=root,text=True).splitlines()
            if ref=='origin/main':paths+=subprocess.check_output(['git','diff','--name-only','HEAD',ref,'--',':(glob)results/*/*.json',*excludes],cwd=root,text=True).splitlines()
            safe=[]
            for p in sorted(set(paths)):
                if any(v in p.lower() for v in DENY) or len(Path(p).parts)!=3:continue
                if not any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS):continue
                if re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I):continue
                safe.append(p)
            allowed={p for p in safe if re.search('|'.join(tags),Path(p).name,re.I)}
            # Corrected1035 also finds explicit reservation fields in other safe metadata.
            for k in range(0,len(safe),200):
                z=subprocess.run(['git','grep','--threads=1','-I','-l','-e','"used_ids"','-e','"reserved_or_used_book_ids"',head,'--',*safe[k:k+200]],cwd=root,text=True,capture_output=True)
                assert z.returncode in [0,1]
                allowed.update(v.split(':',1)[1] for v in z.stdout.splitlines())
            safe=sorted(allowed)
            raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in safe).encode());pos=0
            for p in safe:
                end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1
                if header.endswith(b' missing'):continue
                size=int(header.split()[-1]);data=raw[pos:pos+size];pos+=size+1
                h=hashlib.sha256(data).hexdigest();rows.append(dict(lane=lane,head=head,path=p,sha256=h,bytes=size))
                coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
                if h not in seen:
                    seen.add(h)
                    try:walk(json.loads(data))
                    except ValueError:pass
    dest=G/(f'freshness_{tag}_inventory.json' if tag else 'freshness_inventory.json')
    write(dest,dict(files=rows,ids=sorted(ids),hashes=sorted(hashes)))
    return dict(heads=heads,observations=len(rows),unique_blobs=len(seen),coverage=sorted(coverage),missing_steps=sorted(STEPS-coverage),inventory=pin(dest),filter=DENY,ids=sorted(ids),hashes=sorted(hashes))
def main():
    clock('stage0_before',restart_does_not_reset_clock=True)
    old=read(OLD/'PINS1057.json');files=[]
    for p in old['files']:
        assert sha(p['path'])==p['sha256'],p['path'];files.append(pin(p['path']))
    for f in ['CONTINUATION1057.json','PILOT_FREEZE1057.json','PILOT_INPUT_SEAL1057.json','PILOT_OUTPUT_SEAL1057.json','BUILD1057.json','PROTOCOL1057.json']:
        files.append(pin(OLD/f))
    for p in read(OLD/'PILOT_FREEZE1057.json')['files']:
        assert sha(p['path'])==p['sha256'];files.append(pin(p['path']))
    files.append(pin(read(OLD/'BUILD1057.json')['binary']['path']))
    for f in ['tables/A27.actions','tables/A27_order5.bin','tables/A4_A27.logs']:files.append(pin(OLD/'generated'/f))
    menu_metadata=read(ROOT/'results/a4_short_naming_1051_20261105/PINS1051.json')
    menu=next(p for p in menu_metadata['files'] if p['path'].endswith('/EYE_MENU_A27.json'))
    excluded=menu_metadata['excluded_512']
    for p in [menu,excluded]:assert sha(p['path'])==p['sha256'];files.append(pin(p['path']))
    if '--completed-inventory' in sys.argv:
        x=read(G/'freshness_inventory.json');coverage=sorted({n for row in x['files'] for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',row['path'])})
        inv=dict(ids=x['ids'],hashes=x['hashes'],observations=len(x['files']),unique_blobs=len({p['sha256'] for p in x['files']}),coverage=coverage,missing_steps=sorted(STEPS-set(coverage)),inventory=pin(G/'freshness_inventory.json'),filter=DENY,heads=[dict(lane=lane,head=head) for lane,head in sorted({(p['lane'],p['head']) for p in x['files']})],resume='Completed audit retained after initial24-book assertion; only18unreserved catalog books exist. Reduced administrative reservation to16, no plant generated or inspected.')
    else:inv=audit()
    used=set(inv['ids']);catalog=read(locate('results/skeleton_fields_1026_20261104/generated/CATALOG_A27.json'))['ids']
    random.Random(1063000000).shuffle(catalog);chosen=[int(v) for v in catalog if int(v) not in used][:16];assert len(chosen)==16
    write(R/'PINS1063.json',dict(start_utc=START.isoformat(),files=files,workers=1,library_threads=1,eye_ciphertext_read=False,eye_menu_content_read=False,eye_menu_hash_only=menu,excluded_512_hash_only=excluded,menu_pin_status='PROTOCOL1057 omits the menu designation. Resolved through explicit1051PINS metadata: original A27menu plus the512-entry excluded shape list. Hash verification only; contents unopened.',historical_results_read_only=True))
    compact={k:v for k,v in inv.items() if k not in ['ids','hashes']}
    write(R/'RESERVATIONS1063.json',dict(status='RESERVED_BEFORE_ANY_NEW_PLANT',audit=compact,reserved_ids=chosen,used_ids=[],books=[dict(book=v,A=27,role='development' if i<8 else 'gate') for i,v in enumerate(chosen)],excluded_1055_1060=[35414,49621,47634,75017],seeds='1063xxxxxx',plant_count=0,scope='Accessible committed source descriptors only; protected aliases excluded before reads, no claim about private contents. Includes1009/1056PINSsupplement and FREEZE/PROTOCOL/MODELS descriptors per corrected1035filter.'))
    clock('stage0_checkpoint',reserved=chosen,observations=inv['observations'])
if __name__=='__main__':main()
