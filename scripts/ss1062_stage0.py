"""Corrected1035 finite committed-metadata audit; never follow protected aliases."""
from ss1062_common import *
clock('stage0_start')
subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'], check=True)
denied = ['joint_long','jl964','tt1015','tolerant_windows_1015','longjob',
          'long_job','1045','1047','1050','/raw/','/truth/','/answers/']
spec = [':(glob)results/*/*.json'] + [':(exclude,icase)results/*'+s+'*' for s in denied]
steps = {1004,*range(1006,1062)}
step_re = re.compile(r'(?<!\d)(?:'+'|'.join(map(str, sorted(steps)))+r')(?!\d)')
meta_re = re.compile('RESERV|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE|REPAIR', re.I)
deny_re = re.compile('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED', re.I)
ids = {35414,49621,47634,75017}; hashes=set(); blobs={}; records=[]; heads=[]; coverage=set()
def scan(x, trail=''):
    if isinstance(x,dict):
        for k,v in x.items():
            low=k.lower()
            if low in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'} and str(v).isdigit(): ids.add(int(v))
            if low=='id' and 'book' in trail.lower() and str(v).isdigit(): ids.add(int(v))
            if any(s in low for s in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','forbidden_union']):
                if isinstance(v,list): ids.update(int(z) for z in v if isinstance(z,(str,int)) and str(z).isdigit())
            scan(v,trail+'/'+k)
    elif isinstance(x,list):
        for v in x: scan(v,trail)
    elif isinstance(x,str):
        hashes.update(re.findall(r'\b[0-9a-fA-F]{64}\b',x))
        ids.update(map(int,re.findall(r'(?:gutenberg\.org/(?:ebooks|cache/epub)/|\bPG|\bpg|A27_|A30_)(\d{2,6})',x)))
for lane in range(1,16):
    clone=ROOT.with_name('NoitaEyePuzzle'+('' if lane==1 else '-lane'+str(lane)))
    if not (clone/'.git').exists(): continue
    for ref in (['HEAD','origin/main'] if lane in [1,2] else ['HEAD']):
        head=subprocess.check_output(['git','rev-parse',ref],cwd=clone,text=True).strip()
        heads.append(dict(lane=lane,ref=ref,head=head))
        paths=subprocess.check_output(['git','ls-files','--',*spec],cwd=clone,text=True).splitlines()
        if ref!='HEAD': paths+=subprocess.check_output(['git','diff','--name-only','--diff-filter=AM','HEAD',head,'--',*spec],cwd=clone,text=True).splitlines()
        allow=[p for p in sorted(set(paths)) if p.count('/')==2 and p.endswith('.json')
               and not any(s in p.lower() for s in denied) and step_re.search(p)
               and meta_re.search(Path(p).name) and not deny_re.search(Path(p).name)
               and (not re.search('1057|1059',p) or re.search('RESERV',Path(p).name,re.I))]
        selected={}
        if allow:
            tree=subprocess.check_output(['git','ls-tree','-r',head,'--',*allow],cwd=clone,text=True)
            for line in tree.splitlines():
                info,p=line.split('\t',1);selected[p]=info.split()[2]
        missing=sorted(set(selected.values())-blobs.keys())
        if missing:
            batch=subprocess.run(['git','cat-file','--batch'],input=('\n'.join(missing)+'\n').encode(),cwd=clone,capture_output=True,check=True).stdout
            pos=0
            for oid in missing:
                end=batch.index(b'\n',pos); header=batch[pos:end].decode().split();size=int(header[2]);pos=end+1
                raw=batch[pos:pos+size];pos+=size+1
                assert header[0]==oid and header[1]=='blob'
                blobs[oid]=dict(bytes=size,sha256=hashlib.sha256(raw).hexdigest())
                scan(json.loads(raw))
        for p,oid in selected.items():
            coverage.update(int(m.group()) for m in step_re.finditer(p))
            records.append(dict(lane=lane,ref=ref,path=p,blob=oid,**blobs[oid]))
        print('metadata_complete',lane,ref,len(selected),len(blobs),flush=True)
write(G/'reservation_inventory.json',dict(heads=heads,records=records,used_or_reserved_ids=sorted(ids),hashes=sorted(hashes)))
chosen=[n for n in range(61000,61600) if n not in ids][:16]
pins=['AGENTS.md','notes/IDEAS.md','data/research-map.json','notes/MARATHON82_20261105.md',
      'scripts/cl1035_stage0.py','scripts/cl1035_hash_audit.py',
      'scripts/c1k1_eye_frame933.py','scripts/c1k1_eye_pins933.py',
      'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json',
      'results/hybrid_naming_1019_20261104/PINS1019.json',
      'results/hybrid_naming_1019_20261104/CONTROLS1019.json',
      'results/marathon82_1061_20261105/CONTROLS1061.json',
      'results/marathon82_1061_20261105/CONTROL_DEVELOPMENT1061.json',
      'results/marathon82_1061_20261105/KEY_CANONICAL1061.json']
pins += ['scripts/'+name for name in ['hy1019_engine.cpp','hy1019_physical.py','hy1019_eye_nulls.py','hy1019_run.py','hy1019_common.py',
'm82_1061_engine.cpp','m82_1061_independent.cpp','m82_1061_controls.py','m82_1061_deck.py','m82_1061_models.py','m82_1061_oracle.py','m82_1061_source.py','m82_1061_nulls.py','cl1030_null_kernel.cpp','cl1030_null_detect.cpp']]
# The map and invariant receipt are pinned prospectively in the screen freeze, after
# the machine list is fixed. Their bytes have not been opened at Stage0.
write(R/'PINS1062.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p) for p in pins],
      packet_sha256_from_metadata=PACKET_SHA,packet_reads=0,map_reads=0,
      map_clauses=['all18 raw partial bijections','one common global labelling','every raw passage treated as a genuine equal-context copy','no inconsistent merged arrow union'],
      owned=['scripts/ss1062_*','results/special_symbol_1062_20261105','notes/SPECIAL_SYMBOL_20261105.md','notes/pending/step1062_IDEAS_ROWS.md'],
      workers=1,threads=1,hard_awake_minutes=210,closeout_reserve_minutes=15))
write(R/'RESERVATIONS1062.json',dict(status='RESERVED_BEFORE_ANY_PLANT',reserved_ids=chosen,
      candidate_books=chosen,plants_generated=0,books_fetched=0,seed_namespace='1062xxxxxx',
      records=len(records),unique_blobs=len(blobs),direct_coverage=sorted(coverage),
      missing_direct_metadata=sorted(steps-coverage),forbidden_union=sorted(ids),
      owner_released_gate_pool=[35414,49621,47634,75017],released_pool_use='Permitted for1062 by task; not yet selected or planted',inventory=pin(G/'reservation_inventory.json'),
      source_preflight='Candidates require English natural-prose title/language and raw/normalized/collapsed hash disjointness before use; no candidate is planted yet.',
      audit_limits='Protected paths excluded before Git emits names. Missing/protected steps covered conservatively by inherited unions, never claimed as direct metadata reads.1057/1059 reservation metadata only.'))
write(R/'SCOPE1062.json',dict(initial_discovery='Initial filename-only inventory was too broad and displayed protected result names; no protected content read or hashed. All subsequent metadata reads use corrected exclusions and exact committed blobs.',
      prior_exposure='Task and mandatory historical reports disclose81+1+1,labels28/35,and short obstruction witnesses. No raw map or packet read before the prospective machine/code freeze.',
      private_fixture_access=False,protected_content_reads=0,aliases_followed=False,other_clone_writes=0,
      shared_ledger_writes=False,eye_plaintext_fit=False))
clock('stage0_complete',records=len(records),unique_blobs=len(blobs),reserved_ids=chosen)
checkpoint('pin prior work and reserve fresh sources before plants')
