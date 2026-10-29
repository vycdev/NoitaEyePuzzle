"""Actual stage controllers and finalizer on saved-score routing fixtures."""
from common import *
import run,analysis,delivery,copy
from prepare import bracket

def main():
    clock('Stage1 before actual controller branch rehearsal')
    qq=rows(GEN/'saved214_packets.jsonl');saved=[analysis.score(q) for q in qq];base=bracket(saved[0],128)
    branches=[]
    for branch in ['pilot-stop','power-stop','positive-main','shift-main','none-main']:
        dry=GEN/('controller_'+branch);g=dry/'results/generated';g.mkdir(parents=True);(dry/'notes').mkdir();o=g.parent
        overrides={k:getattr(run,k) for k in ['ROOT','OUT','GEN','verify','clock','generate','scoring','read','save']}
        origpilot=analysis.pilot
        run.ROOT=dry;run.OUT=o;run.GEN=g;run.verify=lambda:{};run.clock=lambda s:None;run.generate=lambda *args,**kw:qq
        def fixture_scores(stage,packets):
            if stage=='pilot':
                # Real saved214 scores; source labels retained. Routing changes
                # affect only the declared paired onset fixture below.
                ss=copy.deepcopy(saved)
            else:
                ss=[]
                for t in range(128):
                    for a in ['TB3-S0','DP2-S0']:
                        for ctrl in [False,True]:
                            s=copy.deepcopy(base[t]);s.update(id=a,mechanism=a.split('-')[0],source_level='S0',trial=t,control=ctrl,stage='main')
                            s['onset_corner']=(a=='DP2-S0' and t<32) if branch!='none-main' else False
                            if branch=='shift-main' and a=='DP2-S0':s['b']=500
                            ss.append(s)
            (g/(stage+'_scores.jsonl')).write_text(''.join(json.dumps(clean(s))+'\n' for s in ss));return ss
        run.scoring=fixture_scores;run.read=lambda n:json.loads((o/n).read_text());run.save=lambda n,z:(o/n).write_text(json.dumps(clean(z),indent=2)+'\n')
        def pilot_fixture(ss):
            p=origpilot(ss)
            p['selected']=None if branch=='pilot-stop' else ('TB3-S0' if branch=='power-stop' else 'DP2-S0')
            return p
        analysis.pilot=pilot_fixture
        try:
            run.pilot()
            if branch not in ['pilot-stop','power-stop']:
                ss=[]
                for t in range(32):
                    for a in ['TB3-S0','DP2-S0']:
                        s=copy.deepcopy(saved[0]);s.update(id=a,trial=t,control=False,onset_corner=a=='DP2-S0');ss.append(s)
                (g/'pilot_scores.jsonl').write_text(''.join(json.dumps(clean(s))+'\n' for s in ss))
            run.capability();run.main()
            run.save('VALIDATION.json',dict(status='REHEARSAL',packets=0))
            (o/'protocol.sha256').write_text('REHEARSAL ONLY\n');run.finalize()
            c=run.read('CAPABILITY.json');m=run.read('MAIN.json');d=run.read('DECISION.json')
            if branch=='pilot-stop':assert d['stop']=='PILOT ELIGIBILITY STOP'
            elif branch=='power-stop':assert d['stop']=='CAPABILITY STOP' and c['needed_n']['n'] is None
            elif branch=='positive-main':assert d['verdict']=='JOINT-CORNER ENCODER'
            elif branch=='shift-main':assert d['verdict']=='SHIFT ONLY'
            else:assert d['verdict']=='NONE'
            assert (dry/'notes/JOINT_CORNER_ENCODER_20261029.md').exists()
            branches.append(dict(branch=branch,stage_controllers=['pilot','capability','main','finalize'],actual_McNemar_and_capability=True,routing_payload_injected=True,scientific_credit=0))
        finally:
            analysis.pilot=origpilot
            for k,v in overrides.items():setattr(run,k,v)
    r=read('REHEARSAL.json');r['actual_controller_branches']=branches;save('REHEARSAL.json',r)
    # The owner-named lane2 generator is byte-identical to the local runtime.
    local=pin(ROOT/'results/tc_late_onset_20261029/worker.cjs');remote=pin(Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/worker.cjs'));assert local['sha256']==remote['sha256'] and local['bytes']==remote['bytes']
    pre=read('PRECHECK.json');pre['lane2_generator_identical']=[local,remote];save('PRECHECK.json',pre)
    clock('Stage1 actual controller branch rehearsal checkpoint PASS')
if __name__=='__main__':
    try:os.nice(5)
    except OSError:pass
    main()
