"""Receipt-only target points, timing summary and final packaging metadata."""
from common748 import *
import ast,re,subprocess

def numeric(n):
    if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)):return n.value
    if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Div):return numeric(n.left)/numeric(n.right)
    raise ValueError('unexpected target expression')

def run():
    clock('final_checks_before',True)
    path=G/'closure/study599.py';tree=ast.parse(path.read_text());node=next(x.value for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='EYE' for t in x.targets));bins=[numeric(x) for x in node.elts]
    assert bins==[4/144,11/144,17/288,34/576,17/1152]
    save('EYE_CARD_TARGETS.json',dict(source='unchanged full-card closure pinned by661 and the requested745 pipeline; study599.EYE',source_pin=pin(path),occupancy_bins=bins,S2=66,E8=15/66,point=I.T,mean_nontrivial_class=363/111,classes_above5=0,raw_Eye_reads=0,meaning='One previously exposed target packet, not estimated population rates. No new target access.'))
    note=ROOT/'notes/STICKY_CLASS_DOSE_20261030.md';s=note.read_text();paragraph='The exposed Eye occupancy vector for bins1–4,5–8,9–16,17–32,33–64 is '+', '.join(format(x,'.7g') for x in bins)+'. Eye S2=66, E8=15/66=.22727, mean nontrivial class363/111=3.27027, and classes above5=0. The frozen661 full-card closure supplies these existing reference points; [receipt](../results/sticky_class_dose_20261030/EYE_CARD_TARGETS.json). Thus the flat arms retain the coarse card without repairing every marginal Eye feature.\n\n'
    s=s.replace('## Screen and price at the flat dose','## Screen and price at the flat dose\n\n'+paragraph,1)
    s=s.replace('## Controls, repair and validation','The pilot gain-power forecast is conditional on its small plug-in rates and proved optimistic for main: neither carried arm meets both superiority tests. Main nevertheless satisfies the separately frozen hold branch. In main, SWAP_CROSS has S2=75 versus K0=78.5, while SHUFFLE_LEAK has79; this is some arm-specific S2 movement, while E8 remains higher rather than falling.\n\n## Controls, repair and validation',1);note.write_text(s)
    facts=load(P/'REPORT_FACTS.json');facts['report']=pin(note);save('REPORT_FACTS.json',facts)
    events=list(stream(P/'CLOCK.jsonl'))
    def first(name):return next(x for x in events if x['stage']==name)
    def last(name):return next(x for x in reversed(events) if x['stage']==name)
    spans=[('stage0',first('stage0_before'),last('stage0_checkpoint'),1500,'Each individual saved-only pass; cumulative also below25min'),('stage1',first('stage1_before'),last('preflight_checkpoint'),3300,'Conservative span includes first attempt, correction, redraw and preflight'),('stage2',first('stage2_before'),last('stage2_checkpoint'),2700,'Conservative span includes excluded attempt and fresh screen'),('stage3',first('stage3_before'),last('stage3_checkpoint'),1500,'Fresh pilot, power and rebuild'),('stage4',first('stage4_before'),last('stage4_checkpoint'),2700,'Fresh main, slow audit and rebuild')]
    out=[]
    # Stage0 consists of separately recorded passes rather than its long cross-stage span.
    starts=[x for x in events if x['stage']=='stage0_before'];ends=[x for x in events if x['stage']=='stage0_checkpoint'];s0=sum(b['awake_seconds']-a['awake_seconds'] for a,b in zip(starts,ends))
    for stage,a,b,cap,scope in spans:
        seconds=s0 if stage=='stage0' else b['awake_seconds']-a['awake_seconds'];assert seconds<cap;(out.append(dict(stage=stage,seconds=seconds,cap_seconds=cap,scope=scope,start=a['utc'],end=b['utc'])))
    save('STAGE_BUDGETS.json',dict(status='PASS',stages=out,overall_limit_seconds=14400,reserved_delivery_seconds=1500,research_stop='2026-10-31T01:11:33Z',UTC_elapsed_charged_awake=True))
    late=load(P/'LATE_DESCRIPTIVE.json');late['items']+=['explicit pinned661 Eye occupancy/reference points','conservative stage timing receipt'];save('LATE_DESCRIPTIVE.json',late)
    forbidden=['notes/IDEAS.md','README.md','AGENTS.md','data/research-map.json','research-map.html'];diff=subprocess.check_output(['git','diff','--name-only','--',*forbidden],cwd=ROOT,text=True);assert not diff
    save('DELIVERY_CHECKS.json',dict(status='PASS',research_complete=True,shared_tracked_files_diff_empty=True,artifact_budget='run on staged changes next',no_research_map_build=True,report=pin(note),pending=pin(ROOT/'notes/pending/step748_IDEAS_ROWS.md'),smoke=pin(P/'REPRODUCTION_SMOKE.json'),repair_counts={k:len(v) for k,v in load(P/'REPAIRS.json').items()},helpers='All research/validation/reproduction processes completed; no persistent helper started.'))
    clock('final_checks_checkpoint',True)
if __name__=='__main__':run()
