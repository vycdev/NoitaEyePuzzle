"""Committed reservation metadata only, pins, and lane-one ledger folding."""
from m97_1149_common import *
def setup():
    clock('stage0_before')
    steps={1004,*range(1006,1150)};ids=set();used=set();hashes=set();coverage=set();rows=[];blobs=set()
    def walk(x,key=''):
        if isinstance(x,dict):
            for k,v in x.items():walk(v,k.lower())
        elif isinstance(x,list):
            if key=='used_ids':used.update(int(v) for v in x if str(v).isdigit())
            if any(s in key for s in ('book','used_ids','reserved_ids','source_ids','candidate_ids','retired_used')):ids.update(int(v) for v in x if str(v).isdigit())
            for v in x:walk(v,key)
        elif isinstance(x,int) and key in ('book','bid','book_id','gutenberg_id','pg_id','ebook_id'):used.add(x)
        elif isinstance(x,str):
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_|A30_)(\d{3,6})',x)))
            hashes.update(re.findall(r'\b[a-f0-9]{64}\b',x))
    for lane in (1,2,3):
        root=ROOT if lane==1 else ROOT.with_name(f'NoitaEyePuzzle-lane{lane}')
        head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
        paths=subprocess.check_output(['git','ls-files','--','results/*/RESERV*.json','results/*/SOURCES*.json','results/*/FRESHNESS*.json'],cwd=root,text=True).splitlines()
        paths=[p for p in paths if len(Path(p).parts)==3 and not any(v in p.lower() for v in ('longjob','long_job','long-job','m69_queue_1082','/generated/','answer','truth','input','eye_')) and any(int(v) in steps for v in re.findall(r'(?<!\d)(1\d{3})(?!\d)',p))]
        for p in paths:
            raw=subprocess.check_output(['git','show',head+':'+p],cwd=root);sha=hashlib.sha256(raw).hexdigest()
            rows.append(dict(lane=lane,head=head,path=p,sha256=sha,read_only=True))
            coverage.update(int(v) for v in re.findall(r'(?<!\d)(1\d{3})(?!\d)',p) if int(v) in steps)
            if sha not in blobs:walk(json.loads(raw));blobs.add(sha)
    ids|=used;reserve=[x for x in range(79000,81000) if x not in ids][:100]
    write(G/'reservation_inventory.json',dict(records=rows,prior_hashes=sorted(hashes)))
    write(R/'RESERVATIONS1149.json',dict(required_steps=sorted(steps),covered_steps=sorted(coverage|{1149}),missing_or_protected_steps=sorted(steps-coverage-{1149}),records=len(rows),unique_blobs=len(blobs),prior_used_ids=sorted(used),prior_used_or_reserved_ids=sorted(ids),reserved_ids=reserve,used_ids=[],running_steps=[1147,1148],running_reservations=[x for x in rows if x['path'].endswith(('RESERVATIONS1147.json','RESERVATIONS1148.json'))],inventory=pin(G/'reservation_inventory.json'),qualification='Exact committed administrative paths only; no promise about missing or uncommitted reservations.',seeds=dict(pilot='1149100000+',pilot_null='1149150000+',random='1149200000+',eye_null='1149300000-3',gate='1149400000-3',gate_null='1149450000-3')))
    files=['AGENTS.md','notes/MARATHON96_20261106.md','notes/REDGATE_20261106.md','notes/FAMDIV_20261106.md','scripts/m96_1141_countgate.py','scripts/ud1100_screen.py','scripts/cy1135_measure.py','scripts/ct1085_stage1.py','scripts/em1133_masksat.py','results/marathon96_1141_20261106/KILL_TABLE1141.json','results/phasedrive_1143_20261106/KILL_TABLE1143.json','results/chainkey_1144_20261106/KILL_TABLE1144.json','results/famdiv_1145_20261106/KILL_TABLE1145.json','results/famdiv2_1148_20261106/CLASSDEF1148.json','results/chainkey_1144_20261106/OPENINGTREE1144.json']
    write(R/'PINS1149.json',dict(start_utc=START.isoformat(),hard_cap_seconds=12600,stage_deadlines_seconds=[1200,3300,5700,8100,10200,11700,12600],files=[pin(p) for p in files],owned=['scripts/m97_1149_*','results/marathon97_1149_20261106/','generated/m97_1149/','notes/MARATHON97_20261106.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html'],forbidden_writes=['pb1147','fv1148','notes/pending/step1147_IDEAS_ROWS.md','notes/pending/step1148_IDEAS_ROWS.md','results/m69_queue_1082/generated/','other clones'],Eye_imports=0))
    ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();folds=[]
    for step in (1143,1145):
        p=ROOT/f'notes/pending/step{step}_IDEAS_ROWS.md'
        if p.exists():
            t=p.read_text();t=t.replace('(../','(').replace('(../../results/','(../results/')
            if f'<!-- BEGIN_STEP{step} -->' not in text:text+=f'\n<!-- BEGIN_STEP{step} -->\n'+t+f'\n<!-- END_STEP{step} -->\n'
            folds.append(pin(p));p.unlink()
    if '<!-- BEGIN_STEP1146 -->' not in text:
        text+='\n<!-- BEGIN_STEP1146 -->\n## Step 1146 — independent paid-wheel audit\n\n|Tier / ID|Hypothesis and test|Result|\n|---|---|---|\n|1 / 1146-REDGATE|Rebuild counting, encryption and paid-wheel legality, then test fresh recovery gates.|Zero numerical disagreements; 17/17 frozen Eye routes UNSAT; original four designs each fail fresh gates 2/4; no readable text. Untouched clean-room claim unavailable after source overrun. [Report](REDGATE_20261106.md).|\n<!-- END_STEP1146 -->\n'
    summary='''<!-- BEGIN_DAILY_STEP1149 -->
## Daily summary — November 6, 2026, step 1149

We are testing cipher families that have received little attention in earlier runs.
The earlier text driven and classic cipher surveys are now included in the shared record.
An independent audit found the earlier numerical results agreed, but all four original recovery designs failed its fresh test.
No readable Eye text has appeared in this run, and the real messages remain unopened.
The next step is to check new proposals against the source, structure and counting requirements.
<!-- END_DAILY_STEP1149 -->

'''
    ledger.write_text(summary+text)
    (ROOT/'notes/MARATHON97_20261106.md').write_text('# Marathon 97 — barely touched puzzle families, step 1149\n\nStart **2026-11-06T22:11:52Z**; hard cap **12,600 seconds**, conservatively measured as all elapsed time on the owner-declared nonsleeping Mac. One numerical worker and one thread. Stage 0 has pinned prior rules and folded the specified 1143/1145 pending ledgers. No Eye payload access.\n')
    (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**Step 1149: new-family admission is in progress; no readable Eye text.**\n\nThe shared ledger now includes the text-driven survey and classic-family survey. The independent audit agrees numerically on 17 Eye exclusions but all four original recovery designs fail its fresh gate at two of four. This run is testing barely explored families on synthetic data before any frozen Eye permission.\n\n[Current report](notes/MARATHON97_20261106.md) · [Text-driven survey](notes/PHASEDRIVE_20261106.md) · [Classic-family survey](notes/FAMDIV_20261106.md) · [Audit](notes/REDGATE_20261106.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)\n')
    data=read(ROOT/'data/research-map.json');n=data['nodes'][0]
    n['observed']+=' Step1149 folds the 1143 text-driven and 1145 classic-family surveys; 1146 independently agrees on17 scoped Eye exclusions but its four original recovery designs each fail fresh gates2/4.'
    for p in ('notes/PHASEDRIVE_20261106.md','notes/FAMDIV_20261106.md','notes/REDGATE_20261106.md','notes/MARATHON97_20261106.md'):
        if not any(e['path']==p for e in n.get('evidence',[])):n.setdefault('evidence',[]).append(dict(path=p,label=Path(p).stem))
    write(ROOT/'data/research-map.json',data)
    write(R/'LEDGER_FOLDS1149.json',dict(folded=folds,step1146_added=True,running_pending_untouched=[1147,1148]))
    clock('stage0_complete',metadata_records=len(rows),covered=len(coverage|{1149}))
    checkpoint('stage0 pins reservations and fold1143 1145 ledgers',ledger=True)
if __name__=='__main__':setup()
