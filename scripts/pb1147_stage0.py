from pb1147_common import *
def main():
    clock('stage0_before');steps={1004,*range(1006,1148)};used=set();reserved=set();hashes=set();rows=[];coverage=set();heads=[];seen=set()
    def walk(x,key=''):
        if isinstance(x,dict):
            for k,v in x.items():walk(v,k.lower())
        elif isinstance(x,list):
            if key=='used_ids':used.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
            if any(s in key for s in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','candidate_ids','retired_used']):reserved.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
            for v in x:walk(v,key)
        elif isinstance(x,int) and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:used.add(x)
        elif isinstance(x,str):
            reserved.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_)(\d{3,6})',x)))
            if re.fullmatch('[0-9a-f]{64}',x):hashes.add(x)
    patterns=[f'results/*/*{tag}*.json' for term in ['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS'] for tag in [term,term.lower()]]
    for lane in range(1,16):
        root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
        if not (root/'.git').exists():continue
        head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();heads.append(dict(lane=lane,head=head))
        paths=subprocess.check_output(['git','ls-files','--',*patterns],cwd=root,text=True).splitlines()
        paths=sorted(p for p in paths if len(Path(p).parts)==3 and '/generated/' not in p and not any(s in p.lower() for s in ['longjob','long_job','long-job','m69_queue_1082']) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in steps) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I))
        raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in paths).encode());at=0
        for p in paths:
            end=raw.index(b'\n',at);hdr=raw[at:end];at=end+1
            if hdr.endswith(b' missing'):continue
            size=int(hdr.split()[-1]);data=raw[at:at+size];at+=size+1;digest=hashlib.sha256(data).hexdigest();rows.append(dict(lane=lane,path=p,sha256=digest));coverage.update(n for n in steps if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
            if digest in seen:continue
            seen.add(digest)
            try:walk(json.loads(data))
            except ValueError:pass
    write(G/'reservation_inventory.json',dict(rows=rows,heads=heads));write(G/'prior_metadata_hashes.json',sorted(hashes))
    candidates=[n for n in range(81000,84000) if n not in used|reserved][:160]
    write(R/'RESERVATIONS1147.json',dict(required_steps=sorted(steps),covered_steps=sorted(coverage),missing_steps=sorted(steps-coverage),records=len(rows),unique_blobs=len(seen),explicit_prior_used_ids=sorted(used),prior_used_or_reserved_ids=sorted(used|reserved),reserved_ids=candidates,used_ids=[],inventory=pin(G/'reservation_inventory.json'),heads=heads,qualification='Read-only committed exact administrative files across available lanes. Explicit used_ids parsed. Missing namespaces unassured; no scientific packets/answers or protected bulk read. Active1145/1146reservationmetadataincludedifcommitted.'))
    files=['AGENTS.md','scripts/m96_1141_countgate.py','scripts/pd1143_drive_models.py','scripts/pd1143_models.py','scripts/pd1143_power_solver.py','scripts/pd1143_drive_source.py','scripts/pd1143_drive_nulls.py','scripts/m86_1084_nulls.py','scripts/pd1143_nulls.py','scripts/pd1143_readability.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/phasedrive_1143_20261106/FREEZE1143.json','results/phasedrive_1143_20261106/PROPOSALS_DRIVE1143.json','results/phasedrive_1143_20261106/GATE_INPUT_SEAL_DRIVE1143.json','results/phasedrive_1143_20261106/OWNER_GATE_DRIVE1143.json','results/phasedrive_1143_20261106/SOURCES1143.json']
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
    write(R/'PINS1147.json',dict(start_utc=START.isoformat(),hard_awake_seconds=12600,stage_deadlines_seconds=[900,3000,5700,8100,9900,11700,12600],files=[pin(ROOT/p) for p in files],owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),Eye_reads=0,owned_paths=['scripts/pb1147_*','results/pbank_1147_20261106/','generated/pb1147/','notes/PBANK_20261106.md','notes/pending/step1147_IDEAS_ROWS.md'],input_allowlist='Exact pinned1143publicmodel/source/gate synthetic inputs; new public Gutenberg sources; committed administrative reservations. data/derived/messages.json only once in Stage5 after pushedFREEZE1147. No oldEye payload or private/historical puzzle answer.'))
    (ROOT/'notes/PBANK_20261106.md').write_text('# PBANK — paid letter banks for plaintext-driven dial clocks, step1147\n\nStart2026-11-06T21:28:32Z; hard cap12600conservative elapsed seconds. Synthetic stages in progress; no Eye payload read.\n')
    (ROOT/'notes/pending/step1147_IDEAS_ROWS.md').write_text('# Step1147 PBANK\n\nPaid letter-bank controls and counting are in progress. Eye inputs remain closed.\n')
    clock('stage0_complete',records=len(rows),unique_blobs=len(seen),covered_steps=len(coverage));checkpoint('stage0 pins and cross-lane committed reservation audit')
if __name__=='__main__':main()
