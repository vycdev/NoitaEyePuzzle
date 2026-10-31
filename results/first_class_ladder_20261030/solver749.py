"""Measured P2 execution. Inputs only. Every class is independently replayed."""
import sys,time
BOOT_W=time.monotonic();BOOT_C=time.process_time()
from runtime749 import *
from adapter749 import install,module

def main():
    tag,stem,cap,mode=sys.argv[1:];path="direct";tag=int(tag);cap=float(cap)
    meter=Meter();classes=[];complete=False;calls=0;refinements=[];deadline=cap;stop_reason="CAP"
    def snapshot(active=None):
        meter.tick()
        x=dict(tag=tag,classes=classes,complete=complete,seconds=time.monotonic()-BOOT_W,cpu=time.process_time()-BOOT_C,layers=meter.layers,active=active,active_started_wall=time.monotonic(),active_started_cpu=time.process_time(),peak_memory_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,calls=calls,refinements=refinements,final_status='INFEASIBLE' if complete else 'UNKNOWN')
        save(f'generated/solver/{stem}.progress.json',x);return x
    with meter.layer('interpreter_imports'):
        c=install();sat=module('sat749_production',ROOT/'generated/code/sat555.py')
        if path=='direct':
            import direct749;direct749.install(sat)
        from solver270 import legal
        from source_probability import probability
    # Add boot time preceding meter creation, exactly once.
    meter.layers['interpreter_imports']['wall']+=meter.last[0]-BOOT_W-sum(v['wall'] for v in meter.layers.values())
    meter.layers['interpreter_imports']['cpu']+=meter.last[1]-BOOT_C-sum(v['cpu'] for v in meter.layers.values())
    packet=read(f'generated/solver/packet{tag}.input.json');norm,labels,h=sat.normalized(packet)
    snapshot('ortools_construction' if path!='direct' else 'direct_model_construction')
    construction='ortools_construction' if path!='direct' else 'direct_model_construction'
    with meter.layer(construction):
        E=sat.Encoding(norm)
        for b,row in enumerate(norm['ciphertext']):
            for t in range(min(2*packet['params']['n']+1,len(row))):E.add_emission(b,t)
        M=E.model;a=packet['params']['a'];M.add(E.R[0]==norm['ciphertext'][0][0])
        last=next(i for i,v in enumerate(M.proto.variables) if v.name==f'max{len(E.flat)-1}')
        high=M.get_int_var_from_proto_index(last)
        for j in range(1,a-1):
            unused=M.new_bool_var(f'unused{j}');M.add(high<j).only_enforce_if(unused)
            M.add(high>=j).only_enforce_if(unused.Not());M.add(E.R[j]<E.R[j+1]).only_enforce_if(unused)
    C=sat.CNF(M)
    class Values:
        def __init__(self,truth):self.truth=truth
        def value(self,v):return C.value(self.truth,v)
    snapshot('cnf_translation')
    with meter.layer('cnf_translation'):C.sync()
    try:
        while time.monotonic()-BOOT_W<deadline:
            snapshot('solving');C.solver.conf_budget(1000)
            with meter.layer('solving'):status=C.solver.solve_limited()
            calls+=1
            if status is False:complete=True;stop_reason="UNSAT";break
            if status is None:continue
            snapshot('replay')
            with meter.layer('replay'):
                values=Values(set(x for x in C.solver.get_model() if x>0));flat=tuple(values.value(x) for x in E.flat);assert flat==canon(flat)
                key=E.witness(values);text=c.history().split(flat,packet['params']['lengths'])
                # Independent moving-card routine, separate from model and historical replay.
                observed=physical(key,text)
            if observed!=norm['ciphertext']:
                snapshot(construction)
                with meter.layer(construction):refinements.append(E.refine(text,observed))
                snapshot('cnf_translation')
                with meter.layer('cnf_translation'):C.sync()
                continue
            with meter.layer('replay'):
                key=sat.unnormalize(key,labels,h)
                assert legal_key(key,packet['params']) and physical(key,text)==packet['ciphertext']
                assert c.history().old.encode(key,text)==packet['ciphertext']
                assert c.history().old.decode(key,packet['ciphertext'])==text
                likelihood=probability(packet['params'],text);assert likelihood>0
            replay_done=time.monotonic()-BOOT_W
            classes.append(dict(plaintext=flat,key=key,source=str(likelihood),found_seconds=time.monotonic()-BOOT_W,found_cpu=time.process_time()-BOOT_C,replay_done=replay_done))
            snapshot('accepted')
            if len(classes)==1:
                if mode=='first':stop_reason='FIRST_CLASS';break
                if mode=='ladder':deadline=min(cap,classes[0]['found_seconds']+min(60,0.1*classes[0]['found_seconds']))
            snapshot('class_blocks')
            with meter.layer('class_blocks'):E.block_class(flat)
            snapshot('cnf_translation')
            with meter.layer('cnf_translation'):C.sync()
        out=snapshot();out.update(path=path,mode=mode,stop_reason=stop_reason,deadline=deadline,peak_memory_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,sat_variables=C.next,clauses=C.clauses,stats=C.solver.accum_stats())
        # Unmetered Python dispatch/serialization is explicit, not folded into replay.
        out['layers']['control_serialization']=dict(wall=max(0,out['seconds']-sum(v['wall'] for v in out['layers'].values())),cpu=max(0,out['cpu']-sum(v['cpu'] for v in out['layers'].values())))
        save(f'generated/solver/{stem}.output.json',out)
        print(json.dumps(dict(tag=tag,complete=complete,classes=len(classes),seconds=out['seconds'],cpu=out['cpu'])),flush=True)
    finally:C.solver.delete()
if __name__=='__main__':main()
