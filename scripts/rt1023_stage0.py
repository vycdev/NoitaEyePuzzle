from rt1023_common import *
import re
phase=os.environ.get('RT1023_AUDIT_PHASE','')
checkpoint('stage0_'+(phase or 'initial')+'_start')
clones=[ROOT,ROOT.with_name(ROOT.name+'-lane2'),ROOT.with_name(ROOT.name+'-lane3')]
inventory=[]; ids=set(); hashes=set(); used_fields=[]
def scan(x,path,key=''):
    if isinstance(x,dict):
        for k,v in x.items():
            if k.lower() in ['book','book_id','gutenberg_id','pg_id','pg','ebook_id'] and str(v).isdigit():ids.add(int(v))
            if k.lower().endswith('ids') and any(word in k.lower() for word in ['used','reserved','book','source','gutenberg']):
                vals=v if isinstance(v,list) else ([*v] if isinstance(v,dict) else [v])
                for z in vals:
                    if str(z).isdigit():ids.add(int(z))
                used_fields.append({'path':str(path),'field':k,'count':len(vals)})
            scan(v,path,k)
    elif isinstance(x,list):
        for v in x:scan(v,path,key)
    elif isinstance(x,str):
        if re.fullmatch('[0-9a-f]{64}',x):hashes.add(x)
        for pat in [r'(?:gutenberg\.org/(?:ebooks|cache/epub)/)(\d+)',r'\bpg(\d+)(?:[.\-/]|\b)']:
            ids.update(int(v) for v in re.findall(pat,x))
for clone in clones:
    tracked=subprocess.check_output(['git','ls-files','-z'],cwd=clone).decode().split('\0')
    allow=[]
    for rel in tracked:
        if rel.startswith('results/') and rel.endswith('.json') and '/generated/' not in rel and re.search(r'RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS',Path(rel).name,re.I):allow.append(rel)
    # Exact committed source allowlists already declared by 1019, augmented with every current reservation.
    old=HIST/'generated'/('reservation_allowlist_'+clone.name+'_pre_gate.json')
    if old.exists():allow+=read(old)['paths']
    for rel in sorted(set(allow)):
        if rel.startswith('results/redteam_hybrid_1023_20261104/'):continue
        if not rel.startswith('results/') or '/generated/' in rel or any(s in rel.lower() for s in ['jl964','longjob','long_job']):continue
        p=clone/rel
        if not p.exists():continue
        try:d=read(p)
        except (ValueError,UnicodeError):continue
        scan(d,p);inventory.append(pin(p))
inventory_path=GEN/f'reservation_inventory{phase}.json'
write(inventory_path,{'files':inventory,'ids':sorted(ids),'hashes':sorted(hashes),'explicit_used_fields':used_fields})
assets=[ROOT/'notes/HYBRID_NAMING_20261104.md', ROOT/'notes/LANGUAGE_GUIDED_NAMING_20261104.md',
 ROOT/'results/natural_redteam_1010_20261104/SPEC1010.md',LMROOT/'MODELS1013.json',
 HIST/'GATE1019.md',HIST/'RECOUNT1019.json', HIST/'generated/CALLS1019.jsonl',HIST/'generated/RECOUNT_CALLS1019.json']
for a in [27,30]:
    assets += [LMROOT/f'generated/models/A{a}_order5.bin',LMROOT/f'generated/A{a}_N83.actions',
               LMROOT/f'generated/EYE_MENU_A{a}.json',HIST/f'GATE_A{a}.json',HIST/f'EYE_A{a}.json']
pins=[pin(p) for p in assets]
commits={note:subprocess.check_output(['git','log','-1','--format=%H','--',note],cwd=ROOT).decode().strip() for note in ['notes/HYBRID_NAMING_20261104.md','notes/LANGUAGE_GUIDED_NAMING_20261104.md']}
write(OUT/f'PINS{phase}1023.json',{'start_utc':START,'commits':commits,'files':pins,'reservation_files':len(inventory),'explicit_used_id_fields':len(used_fields),'clone_heads':{c.name:subprocess.check_output(['git','rev-parse','HEAD'],cwd=c).decode().strip() for c in clones},'inventory':pin(inventory_path),'forbidden_code_read':False})
if not phase:write(OUT/'RESERVATIONS1023.json',{'status':'AUDIT_COMPLETE_SELECTION_PENDING','manifests':len(inventory),'used_ids':sorted(ids),'explicit_fields':len(used_fields),'new_books':[],'inventory':pin(inventory_path)})
else:
    selected=read(OUT/'RESERVATIONS1023.json')['new_books']
    collision_ids=[b['book'] for b in selected if b['book'] in ids]
    collision_hashes=[b['book'] for b in selected if any(b[k] in hashes for k in ['raw_sha256','normalized_sha256','collapsed_sha256'])]
    write(OUT/f'FRESHNESS{phase}1023.json',{'status':'PASS' if not collision_ids and not collision_hashes else 'COLLISION','manifests':len(inventory),'explicit_fields':len(used_fields),'collision_ids':collision_ids,'collision_hashes':collision_hashes,'exclusion':'only this task own reservation/freezes; foreign reflection fields conservatively retained','inventory':pin(inventory_path)})
checkpoint('stage0_complete',manifests=len(inventory),ids=len(ids),explicit_fields=len(used_fields),missing=[p for p in pins if p.get('missing')])
