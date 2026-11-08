"""Serial long-cap ciphertext-only R puzzle calls; never opens Eye bytes."""
import json,sys
from cr1197_common import *
from cr1197_solver import ENGINE,call,configs,preflight
from cr1197_cipher import grade
from cr1197_fresh import generator,plant

def main():
    clock('stage3_start')
    cfg=configs();preflight()
    calls=[dict(tag='FI1189_R3_1800',language='FI',cap=1800,r=3,
                input='generated/mg1189/inputs/packet_ladder_1.json',answer='generated/mg1189/answers/ladder_1.json'),
           dict(tag='FI1189_R3_3600',language='FI',cap=3600,r=3,
                input='generated/mg1189/inputs/packet_ladder_1.json',answer='generated/mg1189/answers/ladder_1.json'),
           dict(tag='EN1189_R6_1800',language='EN',cap=1800,r=6,
                input='generated/mg1189/inputs/packet_ladder_0.json',answer='generated/mg1189/answers/ladder_0.json')]
    dump('R_FREEZE1197',dict(utc=utc(),engine=pin(ENGINE),configs=cfg,required_calls=calls,
         call_mode='R; no crib, AF key, sigma or tau supplied; same cached fd1 full-first engine',
         fresh_source_functions=pin(ROOT/'scripts/cd1186_sources.py'),fresh_key_draw=pin(ROOT/'scripts/cd1186_model.py'),
         tail='After3required calls: fresh1186generator plants on RESERVATIONS1197 books, alternatingEN/FI, seeds1197600000+. Each gets min(1800, remaining to3h15minus30) seconds, admit only>=300s. Exposed development, no gate credit.',
         tail_stop_elapsed=11700,closeout_reserve=900,owner_rule='>=98% of1027 characters plus legal recovered-key full reencryption and planted witness; every residual certified by both legal witnesses',
         no_Eye_access=True,code=[pin(ROOT/'scripts'/n) for n in ['cr1197_stage3.py','cr1197_solver.py','cr1197_cipher.py','cr1197_fresh.py']]))
    checkpoint('stage3 freeze long-cap serial R settings and supplied-key physical preflight')
    rows=[];fresh_ns=None;index=0
    while True:
        if index<len(calls):c=calls[index]
        else:
            elapsed=clock('stage3_fresh_admission')
            remaining=int(11700-elapsed-45)
            if remaining<300:break
            cap=min(1800,remaining);j=index-len(calls);lang='EN' if j%2==0 else 'FI'
            if fresh_ns is None:fresh_ns=generator()
            tag=f'fresh_{j:02d}_{lang}_R3_{cap}'
            p=plant(fresh_ns,1197600000+j,cfg[3],lang,tag)
            c=dict(tag=tag,language=lang,cap=cap,r=3,input=p['packet']['path'],answer=p['answer']['path'],fresh=p)
            dump('PLANT_'+tag,dict(utc=utc(),plant=p,before_decode=True))
        elapsed=clock('stage3_admit_'+c['tag'])
        if elapsed+c['cap']+45>11700:
            rows.append(c|dict(status='UNRUN_TIME_LIMIT',external_blocker='Cannot fit declared full cap before3h15 closeout reserve'))
            break
        ct=json.loads((ROOT/c['input']).read_text())['ct']
        o,monitor=call(dict(config=cfg[c['r']],ct=ct,first_death=True),c['cap'],c['tag'])
        # Answer file opened only after call() wrote the output seal.
        answer=json.loads((ROOT/c['answer']).read_text());g=grade(o,answer,cfg[c['r']])
        assert o['status']!='UNSAT','Legal supplied plant reported UNSAT'
        fields=['status','seconds','nodes','branches','memo_hits','global_settings','relaxation_survivors','solved_horizon','complete','external_reason']
        compact={k:o[k] for k in fields if k in o}
        row=c|dict(result=compact,grade=g,resource=pin(OUT/f'RESOURCE_{c["tag"]}.json'),
                   monitor_seconds=monitor['seconds'],peak_rss_bytes=monitor['peak_rss_bytes'],no_gate_credit=True)
        rows.append(row)
        qualifying=[x['tag'] for x in rows if x.get('language')=='FI' and x.get('grade',{}).get('gate_success')]
        dump('R_CALLS1197',dict(utc=utc(),rows=rows,Finnish_qualifying=qualifying,complete=False,
                              readable_Eye_text=False,no_Eye_decode=True))
        print('RETURN',c['tag'],json.dumps(compact),json.dumps(g),flush=True)
        checkpoint('stage3 sealed '+c['tag']+' return and independent equivalence grade')
        index+=1
    dump('R_CALLS1197',dict(utc=utc(),rows=rows,Finnish_qualifying=[x['tag'] for x in rows if x.get('language')=='FI' and x.get('grade',{}).get('gate_success')],
                          complete=True,readable_Eye_text=False,no_Eye_decode=True))
    clock('stage3_complete')
    checkpoint('stage3 complete long-cap R calls')
if __name__=='__main__':main()
