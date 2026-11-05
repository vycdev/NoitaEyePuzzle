"""Corrected1035 committed-metadata-only source audit; no protected aliases."""
from na1058_common import *
clock('stage0_start')
subprocess.run(['git','fetch','origin','main'], check=True)
excluded = ['joint_long','jl964','tt1015','tolerant_windows_1015','longjob',
            'long_job','1045','1047','1050','/raw/','/truth/','/answers/']
spec = [':(glob)results/*/*.json'] + [':(exclude,icase)results/*'+s+'*' for s in excluded]
steps = {1004,*range(1006,1058)}
ids=set(); hashes=set(); blobs={}; records=[]; heads=[]; coverage=set()
step_pattern=re.compile(r'(?<!\d)(?:'+ '|'.join(map(str,sorted(steps)))+r')(?!\d)')
metadata_pattern=re.compile('RESERV|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE',re.I)
denied_pattern=re.compile('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT',re.I)
def scan(x, trail=''):
    if isinstance(x,dict):
        for k,v in x.items():
            low=k.lower()
            if low in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'} and str(v).isdigit(): ids.add(int(v))
            if low=='id' and 'book' in trail.lower() and str(v).isdigit(): ids.add(int(v))
            if low=='books' or ('ids' in low and any(s in low for s in ['used','reserv','book','source','gutenberg','forbidden'])):
                if isinstance(v,list): ids.update(int(z) for z in v if str(z).isdigit())
            scan(v,trail+'/'+k)
    elif isinstance(x,list):
        for v in x: scan(v,trail)
    elif isinstance(x,str):
        if re.fullmatch('[a-fA-F0-9]{64}',x): hashes.add(x.lower())
        ids.update(map(int,re.findall(r'(?:gutenberg\.org/(?:ebooks|cache/epub)/|\bPG|\bpg|A27_|A30_)(\d{2,6})',x)))
for lane in range(1,16):
    clone=ROOT.with_name('NoitaEyePuzzle'+('' if lane==1 else '-lane'+str(lane)))
    if not (clone/'.git').exists(): continue
    for ref in (['HEAD','origin/main'] if lane in [1,2] else ['HEAD']):
        h=subprocess.check_output(['git','rev-parse',ref],cwd=clone,text=True).strip()
        heads.append(dict(lane=lane,ref=ref,head=h))
        # Git excludes protected namespaces before emitting candidate names.
        paths=subprocess.check_output(['git','ls-files','--',*spec],cwd=clone,text=True).splitlines()
        if ref!='HEAD':
            paths+=subprocess.check_output(['git','diff','--name-only','--diff-filter=AM','HEAD',h,'--',*spec],cwd=clone,text=True).splitlines()
        allow=[p for p in paths if p.count('/')==2 and p.endswith('.json')
               and not any(s in p.lower() for s in excluded)
               and metadata_pattern.search(p.rsplit('/',1)[1])
               and not denied_pattern.search(p.rsplit('/',1)[1])
               and step_pattern.search(p)]
        selected={}
        if allow:
            tree=subprocess.check_output(['git','ls-tree','-r',h,'--',*sorted(set(allow))],cwd=clone,text=True)
            for line in tree.splitlines():
                info,p=line.split('\t',1);selected[p]=info.split()[2]
        missing=sorted(set(selected.values())-blobs.keys())
        if missing:
            batch=subprocess.run(['git','cat-file','--batch'],input=('\n'.join(missing)+'\n').encode(),cwd=clone,capture_output=True,check=True).stdout
            pos=0
            for oid in missing:
                end=batch.index(b'\n',pos);header=batch[pos:end].decode().split();size=int(header[2]);pos=end+1
                raw=batch[pos:pos+size];pos+=size+1
                assert header[0]==oid and header[1]=='blob'
                blobs[oid]=dict(bytes=size,sha256=hashlib.sha256(raw).hexdigest())
                try: scan(json.loads(raw))
                except (ValueError,UnicodeError): pass
        for p,oid in selected.items():
            coverage.update(int(m.group()) for m in step_pattern.finditer(p))
            records.append(dict(lane=lane,ref=ref,path=p,blob=oid,**blobs[oid]))
        print('metadata_head_complete',lane,ref,len(selected),len(blobs),flush=True)
inherited=[]
for rel in ['results/root_prior_1048_20261105/RESERVATIONS1048.json',
            'results/a4_short_naming_1051_20261105/RESERVATIONS1051.json',
            'results/redteam_p1_anneal_1052_20261105/RESERVATIONS1052.json',
            'results/marathon81_1054_20261105/RESERVATIONS1054.json']:
    p=ROOT/rel
    if p.exists(): scan(read(p)); inherited.append(pin(p))
write(G/'reservation_inventory.json',dict(heads=heads,records=records,used_or_reserved_ids=sorted(ids),hashes=sorted(hashes)))
chosen=[n for n in range(58700,59000) if n not in ids][:8]
pins=['AGENTS.md','notes/IDEAS.md','data/research-map.json','notes/MARATHON81_20261105.md',
      'notes/PRIME_DEGREE_GROUP_REGISTERS_20261030.md','notes/PASSAGE_MAP_GROUP_STRUCTURE_20261029.md',
      'scripts/cl1035_stage0.py','scripts/cl1035_hash_audit.py',
      'results/cl_short_1035_20261104/SCOPE_AUDIT1035.json',
      'scripts/m61_core751.cpp','scripts/efrt959_frame.py',
      'scripts/cl1030_null_kernel.cpp','scripts/cl1030_null_detect.cpp',
      'results/marathon81_1054_20261105/GATE_FREEZE1054.json',
      'results/marathon81_1054_20261105/RECOUNT1054.json',
      'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json']
pins += [str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('m81_1054_*') if p.is_file()]
write(R/'PINS1058.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p) for p in pins],
    packet_sha256=PACKET_SHA,packet_read=False,readability_card=None,
    readability_policy='1054 has no readability judge; no card required unless a candidate reaches a later frozen gate.',
    workers_max=2,numerical_workers_used=1,threads=1,machine_minutes=200,closeout_minutes=20,
    owned=['scripts/na1058_*','results/nonabelian_1058_20261105','notes/NONABELIAN_20261105.md','notes/pending/step1058_IDEAS_ROWS.md']))
write(R/'RESERVATIONS1058.json',dict(status='RESERVED_BEFORE_ANY_PLANT',reserved_ids=chosen,
    pilot_books=chosen[:2],gate_books=chosen[2:6],spare_books=chosen[6:],plants_generated=0,
    books_fetched=0,seed_namespace='1058xxxxxx',records=len(records),unique_blobs=len(blobs),
    direct_coverage=sorted(coverage),missing_direct_metadata=sorted(steps-coverage),
    inherited=inherited,forbidden_union=sorted(ids),hash_union_count=len(hashes),
    inventory=pin(G/'reservation_inventory.json'),
    limits='Conservative inherited unions cover protected and missing metadata. Source title/language and all three hash checks required before use; no candidates fetched or planted at this stage. All available clone HEADs and lane1/lane2 origin/main scanned read-only.'))
write(R/'SCOPE1058.json',dict(initial_filename_discovery='An initial rg --files scripts/results/notes/data call displayed result filenames too broadly. No protected content was read or hashed. Subsequent content access uses exact allowlists and committed metadata filtering.',
    protected_content_reads=0,private_fixture_access=False,other_clone_writes=0,
    map_input_plan='Stage1 only: authenticated933/959 framed packet once, ciphertext structure only, pinned core751 detector, and overlap-union merging as767-770; no recovery or plaintext fit.',
    aliases_followed=False,shared_ledger_writes=False,
    stage0_timing='Two own audit sessions were interrupted before completion: per-blob Git calls, then repeated uncompiled step-regex filtering were too slow on the shared host. Batched Git and precompiled filename filters replace them without changing audit inputs. No plants existed;15minute milestone missed, overall budget remains binding.'))
clock('stage0_complete',records=len(records),unique_blobs=len(blobs),reserved_ids=chosen)
checkpoint('reserve fresh sources and pin Stage0 scope before plants')
