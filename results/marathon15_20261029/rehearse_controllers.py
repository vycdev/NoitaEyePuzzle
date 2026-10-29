"""Execute production pilot/screen/validate/finalize on saved-packet test doubles.

Only the fresh generation and seed replay boundaries are replaced. The two
forced selector outcomes are deliberate control-flow fixtures, never evidence.
"""
from common import *
import common,stats,run,delivery,copy
def main():
    clock('Stage2 before production-controller receipt branch rehearsal')
    packets=rows(GEN/'saved_mechanisms_packets.jsonl');original_analysis=run.analysis;original_paired=stats.paired
    actual_save=save;passed=[]
    # This is a marked renderer input only, not a protocol freeze.
    (OUT/'protocol.sha256').write_text('REHEARSAL-ONLY\n')
    attempt=1+len(list(GEN.glob('controller_rehearsal_*')))
    for positive,powered in [(False,True),(True,True),(False,False)]:
        dry=GEN/('controller_rehearsal_'+str(attempt)+'_'+str(positive)+'_'+str(powered));dry.mkdir();drygen=dry/'generated';drygen.mkdir();mockroot=dry/'root';(mockroot/'notes/pending').mkdir(parents=True)
        def ds(name,z): (dry/name).write_text(json.dumps(clean(z),indent=2,allow_nan=False)+'\n')
        def dr(name): return json.loads((dry/name).read_text())
        def dg(stage,base,arms,n):
            qs=[]
            for j,t in enumerate(balanced(base,n)):
                language='en' if t%9<3 else 'fi'
                for a in arms+['TB3']:
                    for c in [False,True]:
                        q=copy.deepcopy(next(x for x in packets if x['language']==language and x['id']==a and x['control']==c));q.update(trial=t,stage=stage);qs.append(q)
            dst=drygen/(stage+'_packets.jsonl');dst.write_text(''.join(json.dumps(q)+'\n' for q in qs));Path(str(dst)+'.IO.json').write_text('[]\n');return qs
        def da(ss,arms):
            cells,nulls=original_analysis(ss,arms)
            for z in cells.values():z['structure_pass']=positive;z['card']['doubles']=0
            return cells,nulls
        def dp(ss,arms=ARMS,control=False):
            z=original_paired(ss,arms,control)
            for t in z.values():t.update(p=.000001 if positive else 1.,Holm_p=.000003 if positive else 1.,mean_difference=2 if positive else 0)
            return z
        def dn(mode,jobs,name,seconds):
            assert mode=='draw';allq=[]
            for stage in ['pilot','screen']:
                if (drygen/(stage+'_packets.jsonl')).exists():allq+=rows(drygen/(stage+'_packets.jsonl'))
            return [next(q for q in allq if all(q[k]==v for k,v in job.items())) for job in jobs]
        run.OUT=dry;run.GEN=drygen;run.save=ds;run.read=dr;run.verify=lambda:dr('protocol.json');run.generation=dg;run.analysis=da;run.node=dn;run.read_io=lambda name:[];run.clock=lambda stage:common.clock('REHEARSAL '+str(positive)+': '+stage);stats.paired=dp
        ds('POWER.json',{a:{**z,'pass':powered} for a,z in read('POWER.json').items()});ds('protocol.json',{'pins':[],'frozen_utc':'REHEARSAL ONLY'});ds('PRECHECK.json',read('PRECHECK.json'));ds('CATALOG.json',read('CATALOG.json'))
        run.pilot();run.screen();run.validate()
        assert dr('PILOT.json')['selected']==(ARMS if positive else [])
        assert dr('SCREEN.json')['status'].startswith('COMPLETE' if positive else 'NOT_RUN')
        assert dr('VALIDATION.json')['status']=='PASS'
        F=load('finalize_rehearsal199_'+str(positive),OUT/'finalize.py');F.OUT=dry;F.GEN=drygen;F.ROOT=mockroot;F.save=ds;F.read=dr;F.verify=run.verify;F.clock=run.clock;F.main()
        assert (mockroot/'notes/MARATHON15_20261029.md').exists() and (mockroot/'notes/pending/step199_IDEAS_ROWS.md').exists();assert dr('CHECKS.json')['status']=='PASS'
        passed.append(dict(positive=positive,powered=powered,production_functions=['pilot','screen','validate','finalize'],saved_packet_boundary_double=True,forced_selector=True,scientific_credit=0,packets=dr('VALIDATION.json')['packets']))
    (OUT/'protocol.sha256').unlink()
    actual_save('CONTROLLER_REHEARSAL.json',dict(status='PASS',cases=passed,scope='Production controller/receipt branches executed; generation and replay boundary use saved fixtures, selector intentionally forced. These are unit/rehearsal fixtures, not new samples or scientific outcomes.'))
    clock('Stage2 production-controller full branch rehearsal PASS checkpoint')
if __name__=='__main__':main()
