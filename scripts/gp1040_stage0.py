from gp1040_common import *
DENY=['joint_long','jl964','longjob','long_job','/generated/','/raw/','/truth/','/answers/']
def audit(tag,extra_steps=()):
    clock('freshness_'+tag)
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
    ids=set(); hashes=set(); rows=[]; mentions=[]; fields=[];heads=[];coverage=set();cache={}
    steps={1004,*range(1006,1040),*extra_steps}
    specs=[f':(glob)results/*_{n}_*/*.json'for n in steps]+[f':(exclude,glob)**/*{v}*/**'for v in ['joint_long','jl964','longjob','long_job']]+[f':(exclude,glob)**/*{v}*'for v in ['joint_long','jl964','longjob','long_job']]
    def walk(z,path,trail=()):
        if isinstance(z,dict):
            for k,v in z.items():
                low=k.lower()
                if low in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'}and str(v).isdigit():
                    ids.add(int(v));mentions.append(dict(path=path,book=int(v),role=z.get('role'),status=z.get('status')))
                if isinstance(v,list)and (low in {'books','used_books','source_books'}or low.endswith('ids')and any(t in low for t in ['used','reserv','book','source','gutenberg'])):
                    vs=[int(t)for t in v if isinstance(t,(str,int))and str(t).isdigit()];ids.update(vs);fields.append(dict(path=path,field=k,ids=vs))
                walk(v,path,trail+(k,))
        elif isinstance(z,list):
            for v in z:walk(v,path,trail)
        elif isinstance(z,str):
            hashes.update(re.findall(r'\b[0-9a-f]{64}\b',z));ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bpg|A27_|A30_)(\d{3,6})',z)))
    for lane in range(1,16):
        root=ROOT.with_name('NoitaEyePuzzle'if lane==1 else f'NoitaEyePuzzle-lane{lane}')
        if not(root/'.git').exists():continue
        for ref in (['HEAD','origin/main']if root==ROOT else ['HEAD']):
            head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(root=str(root),ref=ref,head=head))
            # Corrected1035filter applies before git grep can discover any protected filename.
            res=subprocess.run(['git','grep','--threads=1','-Il','-E','"(used_ids|reserved_ids|reserved_or_used_book_ids|fresh_books|source_books|book_ids|books|book|bid|book_id|gutenberg_id|pg_id|ebook_id)"',head,'--',*specs],cwd=root,text=True,capture_output=True)
            assert res.returncode in [0,1],res.stderr
            paths=[]
            for s in res.stdout.splitlines():
                p=s.split(':',1)[1]
                assert not any(v in p.lower()for v in DENY)
                if len(Path(p).parts)!=3:continue
                if re.search(r'EYE|ANSWER|TRUTH|WITNESS|CALLS|MENU|GENERATED_MANIFEST',Path(p).name,re.I):continue
                if not re.search(r'RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PROTOCOL|SEAL|BASELINE|PINS',Path(p).name,re.I):continue
                paths.append(p)
            print('audit',root.name,ref,len(paths),flush=True)
            data=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n'for p in paths).encode());pos=0
            for p in paths:
                end=data.index(b'\n',pos);size=int(data[pos:end].split()[-1]);pos=end+1;raw=data[pos:pos+size];pos+=size+1;h=hashlib.sha256(raw).hexdigest()
                rows.append(dict(root=str(root),head=head,path=p,bytes=size,sha256=h))
                coverage.update(n for n in steps if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
                if h not in cache:
                    cache[h]=True
                    try:walk(json.loads(raw),p)
                    except ValueError:pass
    inventory=dict(files=rows,mentions=mentions,fields=fields,ids=sorted(ids),hashes=sorted(hashes),heads=heads)
    write(G/f'freshness_{tag}.json',inventory)
    write(R/f'FRESHNESS_{tag}1040.json',dict(status='AUDITED',metadata_files=len(rows),unique_blobs=len(cache),id_fields=len(fields),steps=sorted(steps),covered_steps=sorted(coverage),missing_steps=sorted(steps-coverage),inventory=pin(G/f'freshness_{tag}.json'),filter='Exclude joint_long*/jl964/longjob/long_job BEFORE content search; committed top-level book/reservation metadata only',heads=heads))
    return inventory
def main():
    clock('stage0_start')
    assets=[ROOT/'scripts'/n for n in ['gr1029_engine.cpp','rt1023_engine.cpp','rt1023_common.py','rt1023_sources.py','rt1023_nulls.py','m76_1025_null.cpp','a27_eye947_detect759.cpp','hy1019_engine.cpp','gr1029_arms.py']]
    assets += [OLD/(n+'.json')for n in ['ENGINE1029','ARM_FREEZE1029','ARM_SELECTION1029','ARM_OUTPUT_SEAL1029','SOURCE_JOIN_ANATOMY1029','ANATOMY1029']]
    assets += [H13/'MODELS1013.json',ROOT/'results/hybrid_naming_1019_20261104/generated/batch_engine',ROOT/'results/hybrid_naming_1019_20261104/BUILD1019.json',ROOT/'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json',ROOT/'results/cl_short_1035_20261104/SCOPE_AUDIT1035.json']
    engine=read(OLD/'ENGINE1029.json');assert engine['beam_width_price']==8192
    assets.append(Path(engine['binary']['path']));assert sha(assets[-1])==engine['binary']['sha256']
    for m in read(H13/'MODELS1013.json')['models']:
        assert sha(m['path'])==m['sha256'];assets.append(Path(m['path']))
    seal=read(P25/'PILOT_INPUT_SEAL1025.json')
    for v in seal['inputs']+seal['answers']:
        assert sha(v['path'])==v['sha256'];assets.append(Path(v['path']))
    assets += [P25/'PILOT_INPUT_SEAL1025.json',P25/'EYE_RUN1025.json']
    frame=read(P25/'EYE_RUN1025.json')
    pins=dict(start_utc=START.isoformat(),files=[pin(p)for p in dict.fromkeys(assets)],eye_expected_hash_from_committed_metadata_only=frame['packet_expected_sha256'],eye_read=False,workers=1,budget_machine_minutes=200,closeout_reserved_minutes=20,awake_hours=4,owned=['scripts/gp1040_*','results/grow_prior_1040_20261105/','notes/GROW_PRIOR_20261105.md','notes/pending/step1040_IDEAS_ROWS.md'])
    assert not any(p.get('missing')for p in pins['files']);write(R/'PINS1040.json',pins)
    inv=audit('INITIAL')
    prefer={27:[56602,56603,56605,56608],30:[64477,60577,53293,70141]}
    write(R/'RESERVATIONS1040.json',dict(status='PREFERRED_SOURCES_RESERVED_BEFORE_USE',preferred_books=prefer,book_ids=sum(prefer.values(),[]),used_ids=[],training_ids=[],heldout_ids=[],plant_ids=[],pilot_ids=[],audit=pin(R/'FRESHNESS_INITIAL1040.json'),preferred_mentions=[m for m in inv['mentions']if m['book']in sum(prefer.values(),[])],seeds='1040xxxxxx',rule='Preferred inherited reservations admitted only if no actual planting; all training and heldout books new and disjoint from all audit IDs and hashes.'))
    clock('stage0_complete')
if __name__=='__main__':main()
