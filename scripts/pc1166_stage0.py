from pc1166_common import *
def main():
    clock('stage0_before');(G/'.gitignore').write_text('*\n')
    used=set();hashes=set();inventory=[]
    def walk(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():walk(b,a.lower())
        elif isinstance(x,list):
            if any(s in k for s in ['ids','book','candidate','reserve','used']):used.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
            for v in x:walk(v,k)
        elif isinstance(x,int) and any(s in k for s in ['book','pg','gutenberg']):used.add(x)
        elif isinstance(x,str):
            used.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_)(\d{1,6})',x)))
            if re.fullmatch('[0-9a-f]{64}',x):hashes.add(x)
    # Metadata only in this clone's committed HEAD and fetched origin; no other
    # clone or long job is inspected. Exact administrative basename allowlist.
    for ref in ['HEAD','origin/main']:
        paths=subprocess.check_output(['git','ls-tree','-r','--name-only',ref,'--','results'],text=True).splitlines()
        for p in paths:
            name=Path(p).name
            if not (re.fullmatch(r'RESERVATIONS?[A-Za-z0-9_]*\.json',name) or re.fullmatch(r'(?:SOURCES|SOURCE_USAGE)[A-Za-z0-9_]*\.json',name)):continue
            if any(s in p for s in ['m69_queue_1082','queue_run_1082']):continue
            raw=subprocess.check_output(['git','show',ref+':'+p]);dig=hashlib.sha256(raw).hexdigest();inventory.append(dict(ref=ref,path=p,sha256=dig));walk(json.loads(raw))
    candidates=[b for b in range(62000,74000) if b not in used][:100]
    write(G/'reservation_inventory.json',inventory);write(G/'prior_hashes.json',sorted(hashes))
    write(R/'RESERVATIONS1166.json',dict(status='RESERVED_BEFORE_FETCH_OR_PLANTS',reserved_ids=candidates,used_ids=[],roles={},prior_id_count=len(used),inventory=pin(G/'reservation_inventory.json'),scope='All committed exact reservation/source administrative basenames in HEAD and fetched origin/main. Protected1082 long-job metadata skipped; no other clone read. Existing1160 reservations included.',plant_seeds=list(range(1166100000,1166100002)),null_seeds=list(range(1166150000,1166150002)),gate_seeds=list(range(1166400000,1166400004)),gate_null_seeds=list(range(1166450000,1166450004)),Eye_parent_null_seeds=list(range(1166300000,1166300004))))
    files=['scripts/pb1160_model.py','scripts/pb1160_legacy.py','scripts/pb1160_source.py','scripts/pb1160_cp.py','scripts/pb1160_solver.cpp','scripts/pb1160_nulls.py','scripts/pb1160_detector.cpp','scripts/pb1160_readability.py','results/pbank2_1160_20261107/ALGEBRA1160.json','results/pbank2_1160_20261107/READABILITY1160.json','results/pbank2_1160_20261107/CRIB_MENU_DRAFT_1160_READY.json']
    write(R/'PINS1166.json',dict(start_utc=START.isoformat(),hard_awake_seconds=12600,files=[pin(ROOT/p) for p in files],framed933_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',packet_pin='Metadata only; actual packet not read or hashed beforeFREEZE1166',owner_rule_sha256=hashlib.sha256((ROOT/'AGENTS.md').read_text().split('# Superseded:')[0].encode()).hexdigest(),Eye_imports=0))
    # Task-owned copies retain pure equations; imports write only1166 paths.
    for src in ['legacy.py','model.py','source.py','nulls.py','readability.py','native.py','cp.py','detector.cpp','solver.cpp']:
        s=(ROOT/'scripts'/('pb1160_'+src)).read_text().replace('pb1160_','pc1166_');(ROOT/'scripts'/('pc1166_'+src)).write_text(s)
    (ROOT/'notes/PCHRON_20261107.md').write_text('# PCHRON1166 — chronological matching banks\n\nStart2026-11-07T05:16:39Z;12600second conservative awake cap. Synthetic stages in progress; Eye sealed.\n')
    (ROOT/'notes/pending/step1166_IDEAS_ROWS.md').write_text('# Step1166\n\nChronological bank controls are in progress. Eye input remains sealed.\n')
    dummy=G/'tmp/dummy.py';dummy.write_text('import resource,time,sys\na=bytearray(16*1024**2)\nprint(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)\ntime.sleep(float(sys.argv[1]))\n')
    a=child([sys.executable,'-B',str(dummy),'0.1'],3,G/'outputs/monitor_fast.log');b=child([sys.executable,'-B',str(dummy),'5'],.3,G/'outputs/monitor_kill.log');assert a['returncode']==0 and b['outer_capped'] and a['reaped'] and b['reaped'];write(R/'MONITOR_PREFLIGHT1166.json',dict(status='PASS',calls=[a,b],no_ps_top_setrlimit=True))
    clock('stage0_pins_complete');checkpoint('stage0 pins reservations and own-child monitor preflight')
if __name__=='__main__':main()
