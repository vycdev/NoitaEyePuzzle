from pd1143_common import *
def main():
    clock('stage0_before')
    steps={1004,*range(1006,1144)};used=set();reserved=set();seen=set();rows=[];coverage=set();heads=[]
    forbidden=['namefree2_1138','nf1138','cribname2_1139','cn1139','cribfree_1142','cx1142','longjob','long_job','long-job','m69_queue_1082','/generated/']
    def walk(x,key=''):
        if isinstance(x,dict):
            for k,v in x.items():walk(v,k.lower())
        elif isinstance(x,list):
            if key=='used_ids':used.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
            if any(s in key for s in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','candidate_ids','retired_used']):reserved.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
            for v in x:walk(v,key)
        elif isinstance(x,int) and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:used.add(x)
        elif isinstance(x,str):reserved.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_)(\d{3,6})',x)))
    patterns=[f'results/*/*{tag}*.json' for term in ['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','PINS','SELECTOR','SCORER'] for tag in [term,term.lower()]]
    for lane in [2]:
        root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
        if not (root/'.git').exists():continue
        head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();heads.append(dict(lane=lane,head=head))
        paths=subprocess.check_output(['git','ls-files','--',*patterns],cwd=root,text=True).splitlines()
        paths=sorted(p for p in paths if len(Path(p).parts)==3 and not any(s in p.lower() for s in forbidden) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in steps) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I))
        raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in paths).encode());at=0
        for p in paths:
            end=raw.index(b'\n',at);hdr=raw[at:end];at=end+1
            if hdr.endswith(b' missing'):continue
            size=int(hdr.split()[-1]);data=raw[at:at+size];at+=size+1;digest=hashlib.sha256(data).hexdigest()
            rows.append(dict(lane=lane,path=p,sha256=digest));coverage.update(n for n in steps if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
            if digest not in seen:
                seen.add(digest)
                try:walk(json.loads(data))
                except ValueError:pass
    write(G/'reservation_inventory.json',dict(rows=rows,heads=heads))
    candidates=[n for n in range(74000,79000) if n not in used|reserved][:320]
    write(R/'RESERVATIONS1143.json',dict(required_steps=sorted(steps),covered_steps=sorted(coverage),missing_or_protected_steps=sorted(steps-coverage),records=len(rows),unique_blobs=len(seen),explicit_prior_used_ids=sorted(used),prior_used_or_reserved_ids=sorted(used|reserved),reserved_ids=candidates,used_ids=[],inventory=pin(G/'reservation_inventory.json'),forbidden=forbidden,qualification='Committed exact administrative paths only; protected/missing namespaces give no freshness assurance. Explicit used_ids parsed. Scientific outputs in1138/1139 never accessed.'))
    paths=[ROOT/p for p in [
      'scripts/cy1135_screen.py','scripts/cy1135_native.cpp','scripts/cy1135_ordered.py',
      'scripts/em1133_masksat.py','scripts/rc1140_count.py','scripts/rc1140_native.cpp',
      'scripts/rc1140_engine.py','scripts/rc1140_common.py',
      'results/redcount_1140_20261106/COUNT1140.json','results/redcount_1140_20261106/ADMISSION_BRIEF1140.json',
      'scripts/ud1100_screen.py','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json',
      'scripts/m81_1054_model.py','scripts/m81_1054_screen.py','scripts/cy1135_measure.py',
      'scripts/c1k1_eye_frame933.py','results/c1k1_eye_run_20261102/INPUT_RECEIPT.json',
      'results/coresynth_1135_20261106/CORESCREEN2_1135.json',
      'results/edgemask_1133_20261106/MASKSAT1133.json',
      'scripts/fs1076_selector.py','scripts/fs1076_readability.py',
      'results/free_select_1076_20261105/SELECTOR1076.json',
      'results/free_select_1076_20261105/SCORER1076.json',
      'scripts/m74g_1014_v3.py','scripts/m86_1084_nulls.py',
      'notes/REDCOUNT_20261106.md','notes/MARATHON96_20261106.md',
      'scripts/m96_1141_models.py','scripts/m96_1141_source.py','scripts/m96_1141_campaign.py','scripts/m96_1141_countgate.py',
      'results/marathon96_1141_20261106/KILL_TABLE1141.json']]
    missing=[str(p.relative_to(ROOT)) for p in paths if not p.exists()]
    # Resolve renamed implementation through its exact allowlisted basename.
    if missing:
        assert missing==['scripts/em1133_masksat.py'],missing
        paths=[p for p in paths if p.exists()]+[ROOT/'scripts/em1133_mask.py']
    assert all(p.exists() for p in paths),[str(p) for p in paths if not p.exists()]
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert '98%' in owner and 'exactly' in owner
    write(R/'PINS1143.json',dict(start_utc=START.isoformat(),hard_awake_seconds=12600,stage_deadlines_seconds=[900,2700,5700,8400,9900,11400,12600],files=[pin(p) for p in paths],owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),packet_metadata_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',raw_Eye_reads=0,access_policy='Synthetic only until pushed FREEZE1143; Eye payload only in Stage5. Pins of933 are metadata, never its packet.'))
    (ROOT/'notes/PHASEDRIVE_20261106.md').write_text('# PHASEDRIVE — counting-cleared phase mechanisms, step1143\n\nStart2026-11-06T19:46:37Z; cap12600conservative elapsed/awake seconds. Stage0pins and administrative reservation audit complete. No Eye payload read.\n')
    (ROOT/'notes/pending/step1143_IDEAS_ROWS.md').write_text('# Step1143 PHASEDRIVE\n\nA counting-cleared marathon and reusable COUNTGATE are in progress. No Eye payload has been accessed.\n')
    clock('stage0_complete',records=len(rows),unique_blobs=len(seen),covered=len(coverage))
    checkpoint('stage0 pins and explicit used_ids reservation audit')
if __name__=='__main__':main()
