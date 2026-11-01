import os,sys,signal,faulthandler,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
faulthandler.enable()
print('ENTRY '+sys.argv[1],flush=True)
signal.signal(signal.SIGTERM,lambda signum,frame:sys.exit(130))
from spec import specs,dumps

def main():
    mode=sys.argv[1]
    if mode=='probe':
        print('READY_INTERRUPT',flush=True)
        signal.pause()
        return
    from pipeline import route
    import engine_a as A
    import engine_b as B
    base=ROOT/'generated'
    if mode=='controls':
        outcomes=[]
        legal=[('baseline',{}),('uniform',{'kind':'uniform'}),('tied',{'kind':'tied'}),
               ('whole_naming',{'name':1}),('epsilon',{'epsilon':True}),('unchanged',{'unchanged':True}),
               ('capped',{'cap':0})]
        for label,args in legal:
            config={k:v for k,v in args.items() if k!='cap'}
            s=specs(small=True,**config)
            result=route(A,s,base/'controls'/label,cap=args.get('cap'))
            outcomes.append(dict(label=label,expected_accept=True,**result))
        faults=['calibration_membership','uniform_function','wrong_weight','normalization','reset','inverse',
                'zero','row','epsilon','verdict','report','omit_verdict','omit_report','false_complete','truncation','trailing']
        for fault in faults:
            s=specs(small=True,kind='uniform' if fault=='uniform_function' else 'distinct')
            result=route(A,s,base/'controls'/('fault_'+fault),fault=fault,cap=0 if fault=='false_complete' else None)
            outcomes.append(dict(label=fault,expected_accept=False,**result))
        ok=all(x['consumer']['accepted']==x['expected_accept'] for x in outcomes)
        (ROOT/'CONTROLS.json').write_text(dumps(dict(pass_all=ok,routes=outcomes)))
        if not ok: raise RuntimeError('required control failed; dependent science stops')
        return
    engine=B if mode.endswith('_b') else A
    mutant={'mutant1':'suppress','mutant2':'global'}.get(mode,'none')
    result=route(engine,specs(),base/mode,mutant)
    (ROOT/(mode.upper()+'.json')).write_text(dumps(result))
    verdict=result['consumer']
    if mutant=='none' and (not verdict['accepted'] or not verdict['complete'] or verdict['rows']!=624):
        raise RuntimeError('required full physical route failed; no repair or retry')
    if mutant!='none':
        e=verdict['errors']
        if verdict['rows']!=624 or not verdict['complete'] or not all(e.get(k,0)>0 for k in ('PHYSICAL_WIRE','ACTUAL_SOURCE_INVERSE','ATOM_MASS_OR_SUPPORT','KERNEL_MASS_ROW')):
            raise RuntimeError('required full physical sensitivity failed; no repair or retry')

if __name__=='__main__': main()
