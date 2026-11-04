from fs1020_common import *

def main():
    checkpoint('stage0_before')
    paths=[ROOT/p for p in ['AGENTS.md','scripts/c1k1_eye_frame933.py','results/eye_framing_redteam_959_20261103/FRAMING_SPEC959.md','scripts/efrt959_nulls.py','scripts/efrt959_null_extensions.py','scripts/jb1008_engine.cpp','scripts/jb1008_models.py','scripts/tq1011_search.py','scripts/tq1011_certificate.py','scripts/tol1001_physical.py','results/tolerant_gate98_1011_20261104/BUILD1011.json','results/tolerant_windows_1015_20261104/MENU1015.json','results/joint_bound_1008_20261104/LEADING_EQUIVALENCE1008.md','results/a30_free_naming_993_20261104/A27_BUILD_CONTROLS993.json']]
    paths += [LANE3/p for p in ['scripts/lg1013_engine.cpp','scripts/lg1013_batch_engine.cpp','scripts/lg1013_models.py','scripts/lg1013_actions.py','results/language_naming_1013_20261104/MODELS1013.json','results/language_naming_1013_20261104/GATE1013.md','results/language_naming_1013_20261104/EYE_RUN1013.md']]
    model=read(LANE3/'results/language_naming_1013_20261104/MODELS1013.json')
    paths += [Path(m['path']) for m in model['models']]
    pins=[]
    for p in paths:
        pins.append(dict(path=str(p),exists=p.exists(),sha256=sha(p) if p.exists() else None,bytes=p.stat().st_size if p.exists() else None))
    for A in [27,30]:
        p=ROOT/f'results/joint_bound_1008_20261104/generated/tables/{A}_M61_A4.actions'
        pins.append(dict(path=str(p),exists=p.exists(),sha256=sha(p) if p.exists() else None))
    # Hash only; no Eye array is parsed or supplied to a puzzle solver.
    packet_candidates=[ROOT/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json',LANE3/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json',LANE2/'results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json',ROOT/'results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json']
    packets=[]
    for p in packet_candidates:
        if p.exists():
            s=sha(p);assert s=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
            packets.append(dict(path=str(p),sha256=s,hash_only=True))
    write(R/'PINS.json',dict(files=pins,packet_hash='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',available_packets=packets,eye_arrays_parsed=False,A27_v3='Pinned 993 production adapter and table; 1013 gate names its frozen feature assets.',missing=[p['path']for p in pins if not p['exists']]))
    old=LANE2/'notes/FRAMING_VARIANTS_20261103.md'
    lines=old.read_text().splitlines();table=[s for s in lines if s.startswith('|')][:10]
    (R/'COVERAGE1020.md').write_text('# Prior first-symbol coverage\n\nSource (read only lane 2): '+str(old)+'; SHA256 '+sha(old)+'.\n\n'+'\n'.join(table)+'\n\nThe six short-rule fixed-naming consumers supplied 19 Eye-empty cells and 16 incomplete cells among the 36 active cells (one remaining cell is accounted by the 950 table as incomplete: exact table is authoritative). NR/EW are mechanical equivalents, not extra Eye calls. No free-naming A4/188 e1, relation, LDS or ANNEAL c0 cell was run in 950. The current task will not repeat any fixed-naming short-rule cell.\n')
    # Enumerate committed metadata names, never generated outputs or scratch.
    inventory=[];reservations=[]
    for ref in ['HEAD','origin/main']:
        paths=subprocess.check_output(['git','ls-tree','-r','--name-only',ref],text=True).splitlines()
        for p in paths:
            base=Path(p).name
            if not p.startswith('results/') or '/generated/' in p or not base.endswith('.json'):continue
            steps=[s for s in [1004,*range(1006,1020)]if str(s) in p]
            if not steps or not any(k in base.upper() for k in ['RESERV','SOURCE','FRESHNESS','PINS','FREEZE']):continue
            # These are explicitly requested committed reservation/pin metadata, read only.
            raw=subprocess.check_output(['git','show',ref+':'+p])
            try:obj=json.loads(raw)
            except ValueError:continue
            entry=dict(ref=ref,path=p,steps=steps,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
            inventory.append(entry)
            def scan(x,where=''):
                if isinstance(x,dict):
                    for key,val in x.items():
                        if (any(k in key.lower() for k in ['book','pg_id','gutenberg']) or key.lower() in {'used_ids','reserved_ids','all_used_ids','all_reserved_ids'}) and isinstance(val,(int,str,list)):
                            reservations.append(dict(ref=ref,path=p,field=where+key,value=val))
                        scan(val,where+key+'.')
                elif isinstance(x,list):
                    for i,v in enumerate(x):scan(v,where+str(i)+'.')
            scan(obj)
    write(R/'FRESHNESS1020.json',dict(metadata=inventory,reservation_fields=reservations,scope='Committed source/reservation/freeze/pin metadata only; inherited inventories remain mentions, not independent source use.',new_sources_selected=False,requested_steps=[1004,*range(1006,1020)],available_steps=sorted(set(s for z in inventory for s in z['steps']))))
    write(R/'RESERVATIONS1020.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),seeds='1020xxxxxx',eye_null_seed='1020900000+4*j+i',new_book_ids=[],new_text_hashes=[],purpose='No plant source reserved before roles are classified; role-conditioned source reservations must be amended and pushed before any gate plants.',metadata_inventory_sha256=sha(R/'FRESHNESS1020.json'),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),origin_main=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()))
    write(R/'STAGE0.json',dict(pins_sha256=sha(R/'PINS.json'),coverage_sha256=sha(R/'COVERAGE1020.md'),freshness_sha256=sha(R/'FRESHNESS1020.json'),scope_correction='Initial filename-only discovery used broader notes/results/scripts/test globs than the exact-path rule. No private fixture, scratch content or historical Eye answer was opened or hashed. Subsequent content reads are explicit named files and requested committed metadata.',interpreter='/Users/vycdev/eyeloop/venv/bin/python; shell PATH did not expose python'))
    checkpoint('stage0_complete',pins=len(pins),packet_copies_hashed=len(packets),metadata_records=len(inventory))
if __name__=='__main__':main()
