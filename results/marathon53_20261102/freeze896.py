from runtime896 import *
clock('freeze_before');assert read(D/'CONTROLS.json')['passed']and read(D/'NULLS.json')['passed']
pins={p.name:sha(p)for p in sorted(D.iterdir())if p.suffix in ['.py','.cpp','.cjs']or p.name in ['PROTOCOL.md','PROPOSALS.md','SELECTION.json','KEY_BITS.json']}
write(D/'FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),pins=pins,native={str(p.relative_to(D)):sha(p)for p in G.glob('*.dylib')},controls_sha=sha(D/'CONTROLS.json'),nulls_sha=sha(D/'NULLS.json'),null_definition='NONE with verbatim opening class values; native759 with exact detected geometry admission',selected=read(D/'SELECTION.json')['selected'],sources='881 REAL/NONE saved128 plan banks; public books',pilot_base=896400000,screen_base=896500000,pilot_n=128,screen_n=1024,null_n=512,labels_fixed=True,all_Eye_choices_exposed=True,machine_seconds_before=machine_used()))
checkpoint('freeze_complete',pins=len(pins),machine_seconds=machine_used())
