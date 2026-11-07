from pb1160_common import *
def main():
    clock('stage0_before');processes('stage0')
    # Only committed, exact reservation/usage/source administrative metadata.
    wanted={1147,1151,*range(1153,1159)};seen=set();used=set();hashes=set();rows=[];coverage=set()
    def walk(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():walk(b,a.lower())
        elif isinstance(x,list):
            if any(s in k for s in ['ids','book','candidate','reserve','used']):
                used.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
            for v in x:walk(v,k)
        elif isinstance(x,int) and any(s in k for s in ['book','pg','gutenberg']):used.add(x)
        elif isinstance(x,str):
            used.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_)(\d{3,6})',x)))
            if re.fullmatch('[0-9a-f]{64}',x):hashes.add(x)
    for lane in range(1,16):
        root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
        if not (root/'.git').exists():continue
        head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
        paths=subprocess.check_output(['git','ls-files','--','results/*/*RESERV*.json','results/*/*SOURCES*.json'],cwd=root,text=True).splitlines()
        for p in paths:
            if not (re.search(r'(^|_)RESERVATION',Path(p).name) or Path(p).name.startswith('SOURCES')):continue
            if len(Path(p).parts)!=3 or not any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in wanted):continue
            if any(v in p for v in ['tc1159','tcdec3_1159','m69_queue_1082']):continue
            raw=subprocess.check_output(['git','show',head+':'+p],cwd=root);dig=hashlib.sha256(raw).hexdigest();rows.append(dict(lane=lane,path=p,sha256=dig,head=head));coverage.update(n for n in wanted if str(n) in p)
            if dig in seen:continue
            seen.add(dig);walk(json.loads(raw))
    reserved=[b for b in range(58000,74000) if b not in used][:120]
    write(G/'reservation_inventory.json',rows);write(G/'prior_hashes.json',sorted(hashes))
    write(R/'RESERVATIONS1160.json',dict(required_steps=sorted(wanted),covered_steps=sorted(coverage),missing_steps=sorted(wanted-coverage),reserved_ids=reserved,used_ids=[],prior_used_or_reserved_count=len(used),prior_hashes=len(hashes),inventory=pin(G/'reservation_inventory.json'),plant_seeds=list(range(1160100000,1160100004)),null_seeds=list(range(1160150000,1160150004)),gate_seeds=list(range(1160400000,1160400004)),gate_null_seeds=list(range(1160450000,1160450004)),Eye_parent_null_seeds=list(range(1160300000,1160300004)),qualification='Read-only committed reservations including UNUSED reserves across available clones; no protected scientific paths or bulk accessed. First two eligible books calibration, next two pilot, last four gate. No outcome redraw.'))
    files=['scripts/pb1147_model.py','scripts/pb1147_r0.py','scripts/pb1147_source.py','scripts/pb1147_nulls.py','scripts/pb1147_count.py','scripts/pb1147_stage1.py','results/pbank_1147_20261106/BANKMODEL1147.json','results/pbank_1147_20261106/COUNT1147.json','scripts/pd1143_models.py','scripts/pd1143_drive_models.py','scripts/pd1143_power_solver.py','scripts/m96_1141_countgate.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','scripts/m86_1084_nulls.py','scripts/rt1065_screen.py']
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
    write(R/'PINS1160.json',dict(start_utc=START.isoformat(),hard_awake_seconds=12600,stage_deadlines_seconds=[900,3000,7500,8700,11400,12600],files=[pin(ROOT/p) for p in files],owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),eye_imports=0,protected='No scratch, tc1159/tcdec3_1159, m98_1158/marathon98 scripts, long-job clone or m69_queue_1082 bulk. 1158 administrative reservation only explicitly authorized.',input_allowlist='Pinned pure model/source/null/count functions, committed reservation metadata, fresh public books. data/derived/messages.json exactly once in Stage4 after pushed FREEZE1160.'))
    for old,new in [('pb1147_r0.py','pb1160_legacy.py'),('pb1147_model.py','pb1160_model.py'),('pb1147_source.py','pb1160_source.py'),('pb1147_nulls.py','pb1160_nulls.py'),('pb1147_readability.py','pb1160_readability.py')]:
        s=(ROOT/'scripts'/old).read_text().replace('pb1147_common','pb1160_common').replace('pb1147_r0','pb1160_legacy').replace('pb1147_model','pb1160_model').replace('pb1147_detector','pb1160_detector')
        (ROOT/'scripts'/new).write_text(s)
    # Preserve the exact public metrics prefix used by the unchanged null builder.
    s=(ROOT/'scripts/pb1147_detector.cpp').read_text();(ROOT/'scripts/pb1160_detector.cpp').write_text(s)
    (ROOT/'notes/PBANK2_20261107.md').write_text('# PBANK2 — equal-letter bank elimination, step 1160\n\nUTC start 2026-11-07T02:20:23Z; hard cap 12,600 conservative elapsed seconds. Synthetic stages in progress; Eye input sealed.\n')
    (ROOT/'notes/pending/step1160_IDEAS_ROWS.md').write_text('# Step 1160 PBANK2\n\nSynthetic bank-elimination controls are in progress. Eye input remains sealed.\n')
    clock('stage0_complete',reserved_first=reserved[:12],records=len(rows),missing=sorted(wanted-coverage));checkpoint('stage0 pins and cross-lane book reservations')
if __name__=='__main__':main()
