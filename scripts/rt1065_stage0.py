from rt1065_common import *
clock('stage0_start')
subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
# Filter paths before any blob is read. Protected jobs contribute reservations only.
denied=['joint_long','jl964','tt1015','tolerant_windows_1015','longjob','long_job','1045','1047','1050','/raw/','/truth/','/answers/']
spec=[':(glob)results/*/*.json']+[':(exclude,icase)results/*'+s+'*' for s in denied]
steps={1004,*range(1006,1065)}
step_re=re.compile(r'(?<!\d)(?:'+'|'.join(map(str,sorted(steps)))+r')(?!\d)')
meta_re=re.compile('RESERV|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE|REPAIR',re.I)
deny_re=re.compile('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',re.I)
ids=set();hashes=set();blobs={};records=[];heads=[];coverage=set()
def scan(x,trail=''):
    if isinstance(x,dict):
        for k,v in x.items():
            low=k.lower()
            if low in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'} and str(v).isdigit():ids.add(int(v))
            if low=='id' and 'book' in trail.lower() and str(v).isdigit():ids.add(int(v))
            if any(s in low for s in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','forbidden_union']):
                if isinstance(v,(list,dict)):
                    ids.update(int(z) for z in v if isinstance(z,(str,int)) and str(z).isdigit())
            scan(v,trail+'/'+k)
    elif isinstance(x,list):
        for v in x:scan(v,trail)
    elif isinstance(x,str):
        hashes.update(re.findall(r'\b[0-9a-fA-F]{64}\b',x))
        ids.update(map(int,re.findall(r'(?:gutenberg\.org/(?:ebooks|cache/epub)/|\bPG|\bpg|A27_|A30_)(\d{2,6})',x)))
for lane in range(1,16):
    clone=ROOT.with_name('NoitaEyePuzzle'+('' if lane==1 else '-lane'+str(lane)))
    if not(clone/'.git').exists():continue
    for ref in (['HEAD','origin/main'] if lane in [1,2] else ['HEAD']):
        head=subprocess.check_output(['git','rev-parse',ref],cwd=clone,text=True).strip();heads.append(dict(lane=lane,ref=ref,head=head))
        paths=subprocess.check_output(['git','ls-files','--',*spec],cwd=clone,text=True).splitlines()
        if ref!='HEAD':paths+=subprocess.check_output(['git','diff','--name-only','--diff-filter=AM','HEAD',head,'--',*spec],cwd=clone,text=True).splitlines()
        allow=[p for p in paths if p.count('/')==2 and p.endswith('.json') and not any(s in p.lower() for s in denied) and step_re.search(p) and meta_re.search(pathlib.Path(p).name) and not deny_re.search(pathlib.Path(p).name) and (not re.search(r'1057|1059|1063|1064',p) or re.search('RESERV',pathlib.Path(p).name,re.I)) and not p.startswith('results/cl_census_anneal_1035_')]
        selected={}
        if allow:
            tree=subprocess.check_output(['git','ls-tree','-r',head,'--',*allow],cwd=clone,text=True)
            for line in tree.splitlines():
                info,p=line.split('\t',1);selected[p]=info.split()[2]
        missing=sorted(set(selected.values())-blobs.keys())
        if missing:
            raw=subprocess.run(['git','cat-file','--batch'],input=('\n'.join(missing)+'\n').encode(),cwd=clone,capture_output=True,check=True).stdout;pos=0
            for oid in missing:
                end=raw.index(b'\n',pos);header=raw[pos:end].decode().split();size=int(header[2]);pos=end+1;b=raw[pos:pos+size];pos+=size+1
                assert header[0]==oid and header[1]=='blob';blobs[oid]=dict(bytes=size,sha256=hashlib.sha256(b).hexdigest());scan(json.loads(b))
        for p,oid in selected.items():
            coverage.update(int(m.group()) for m in step_re.finditer(p));records.append(dict(lane=lane,ref=ref,path=p,blob=oid,**blobs[oid]))
        print('metadata',lane,ref,len(selected),flush=True)
write(G/'reservation_inventory.json',dict(heads=heads,records=records,used_or_reserved_ids=sorted(ids),hashes=sorted(hashes)))
chosen=[n for n in range(63000,63999) if n not in ids][:16]
write(R/'RESERVATIONS1065.json',dict(status='RESERVED_BEFORE_ANY_PLANT',start_utc=START.isoformat(),audit_records=len(records),unique_blobs=len(blobs),coverage=sorted(coverage),missing_step_metadata=sorted(steps-coverage),reserved_ids=chosen,used_ids=[],books=[],inherited_used_or_reserved_ids=sorted(ids),inventory=pin(G/'reservation_inventory.json'),seeds='1065xxxxxx',eye_parent_null_seeds='1065900000+4j+i',protected_policy='No protected aliases read; 1063/1064 reservation metadata only; no scientific containers.',plants_generated=0))
paths=['notes/NONABELIAN_20261105.md','notes/MARATHON82_20261105.md','notes/TIED_FAITHFUL_20261105.md','scripts/m61_core751.cpp','scripts/efrt959_frame.py','scripts/c1k1_eye_frame933.py','results/nonabelian_1058_20261105/MAPS1058.json','results/nonabelian_1058_20261105/INVARIANTS1058.json','results/nonabelian_1058_20261105/INVARIANT_CONTROLS1058.json','results/nonabelian_1058_20261105/MACHINES1058.json','results/marathon82_1061_20261105/INVARIANTS1061.json','results/marathon82_1061_20261105/GROUP_HINT1061.json','results/marathon82_1061_20261105/MACHINES1061.json','results/marathon82_1061_20261105/WORD_CERT1061.json','results/marathon82_1061_20261105/SELECTION1061.json','results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json']
paths += [str(p.relative_to(ROOT)) for pat in ['na1058_*','m82_1061_*'] for p in (ROOT/'scripts').glob(pat) if p.is_file()]
write(R/'PINS1065.json',dict(files=[pin(p) for p in paths],packet_sha256=PACKET_SHA,start_utc=START.isoformat(),machine_minutes=200,reserved_closeout_minutes=20,worker_limit=2,threads=1,prior_structure_exposure='Task and historical notes disclose all18 coordinates and selected obstructions; prospective robustness/control freeze, not unseen-structure validation.'))
write(R/'FREEZE1065.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),stage1='Independent source framing and detector implementation; no imports of1057/1058/1061 code. Compare original751 frozen detector. Rebuild raw maps, coordinate merges/conflicts, components, fixed points, cycles and noncommutation. Recheck12 exclusions independently.',predicates=dict(affine='Exact finite short-word/commutator and two-map agreement obstruction, arbitrary conjugacy. Failure to find certificate is NOT proof of group realisability.',dihedral='An active fixed point and a length-two nonreturn path, or forbidden cycles. Global singleton candidates cannot be assumed active.',fixed_point='Affine81+2 and projective82+1 allow inactive points. Count fixed active points only when forced active, or exceed total fixed-point bound.',block='Independent reduced pair-equivalence constraints, exact common partition into triples/nines; CP-SAT one worker,30s/case; UNKNOWN if capped. Enumerate all legal inactive-label choices if nonunique.',orbit='Largest connected arrow component exceeds the model maximum orbit.'),robustness='Each12 machine: all18 single removals and153 pairs; also shift each window synchronously by-1/+1 (same length), and independently shift each of its two interval endpoints-1/+1 (four trim/extend variants). Invalid bijections reported, never overwritten. ROBUST if all singles/pairs still refuted;PAIR_FRAGILE if only pairs lose certificates;SINGLE_FRAGILE if any single loses. No-certificate distinct from a realisability witness.',controls='At least6 detector-read synthetic packets: affine83,dihedral83,block-preserving81+2,and3 explicit S83-generating systems. Test true-group membership using known conjugacy and wrong-group refutation. Record accidental detector windows and distinguish known-copy maps from accidental ones. All-output screen false refutation makes SCREEN_UNSOUND.',detector_rate='8 fresh Eye-geometry plants,4 each RAIL3/SD_SWAP, and8 matched label-permuted no-double random nulls preserving opening geometry. Independent local plaintext generator enforces1054 opening/copied-span geometry; frozen1061 actions read-only plant generators only. A detected window is true iff plaintext substrings agree over its whole length (and entering context when required); scalar output-relative map membership is checked separately. Report windows and packet rate; no tuning/redraw.',decode='Only SINGLE_FRAGILE, smallest frozen full domain first. Reuse machine code after fresh exhaustive key+text controls including wrong order/reset/truncation, sealed4+4 pilot, fresh4+4 owner gate>=3/4at98%+certified equivalence/exact re-encryption; unique plaintext exact. One Eye run only after gate; four Eye-parent nulls sealed+pushed first. Price PAIR_FRAGILE only; unsubmitted REQUEST_DRAFT_1065 if needed. Screen failure never removes owner gate.',caps='Stage1 by55min,Stage2 by95min,decode by185min,close by200min. Wall time charged conservatively; <=2 workers total,library pools1. Check clock at stages/checkpoints.',success='SCREEN_SOUND only if12AGREES and all controls pass;SCREEN_FRAGILE if any single fragile;SCREEN_UNSOUND takes precedence if any disagreement or true-machine detector control is refuted.',owned=['scripts/rt1065_*','results/redteam_invariant_1065_20261105/','notes/REDTEAM_INVARIANT_20261105.md','notes/pending/step1065_IDEAS_ROWS.md'],preservation='No shared ledger/map/readme/AGENTS edits; no protected fixture/scratch search or running1063/64 outputs; repository-local writes only.'))
clock('stage0_complete',records=len(records),blobs=len(blobs),reserved=chosen)
