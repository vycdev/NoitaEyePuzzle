"""Frozen serial calls, sealed outputs, then exposed truth grading."""
from gp1040_common import *
import numpy as np
def run(name,d,arm,variant,case,cap=240,kind=0,queries=None,depth=32):
    clock('before_call',name=name,arm=arm,variant=variant,case=case)
    inp=G/f'inputs/{name}.in';out=G/f'outputs/{name}.jsonl';assert not out.exists(),name
    data=encode(d,cap,kind,depth)
    if queries is not None:data+=str(len(queries))+'\n'+'\n'.join(q or '-'for q in queries)+'\n'
    inp.write_text(data)
    if arm=='order5':binary=Path(read(OLD/'ENGINE1029.json')['binary']['path']);flags=[]
    else:
        binary=G/'grow_prior';choice=next(r['selected']for r in read(R/'PRIORS1040.json')['heldout']if r['A']==d['a'])
        modelpath=next(z['model']['path']for z in read(R/'PRIORS1040.json')['models']if z['A']==d['a'])
        flags=['--prior',modelpath]+(['--word']if choice=='P_WORD'else[])
    cmd=[str(binary),str(H13/f'generated/models/A{d["a"]}_order5.bin'),*flags]
    began=time.monotonic()
    with inp.open()as f,out.open('w')as o:p=subprocess.run(cmd,stdin=f,stdout=o,stderr=subprocess.PIPE,timeout=cap+45,env=os.environ)
    assert p.returncode==0,(name,p.returncode,p.stderr.decode())
    summary=json.loads(out.read_text().splitlines()[-1])
    rec=dict(name=name,arm=arm,variant=variant,case=case,input=pin(inp),output=pin(out),binary=pin(binary),flags=flags,model=pin(H13/f'generated/models/A{d["a"]}_order5.bin'),wall_seconds=time.monotonic()-began,summary=summary,kind=kind)
    with(G/'CALLS1040.jsonl').open('a')as f:f.write(json.dumps(rec)+'\n')
    return rec
def freeze(pilot=False):
    clock('stage3_protocol_start'if not pilot else'stage4_protocol_start')
    priors=read(R/'PRIORS1040.json');assert priors['stage3_admitted']
    seal=read(R/('PILOT_INPUT_SEAL1040.json'if pilot else'PLANTS1040.json'))
    calls=[]
    if pilot:
        for i in range(4):calls.append(dict(name=f'pilot_prior_{i}',arm='prior',variant='pilot_plant',case=i,path=str(G/f'inputs/pilot_{i}_plant.json')))
    else:
        for i in range(4):calls.append(dict(name=f'new_order5_{i}',arm='order5',variant='new_plant',case=i,path=str(G/f'inputs/new_{i}_plant.json')))
        for variant,base,template in [('new_plant',G,'new_{i}_plant.json'),('old_plant',P25/'generated','pilot_{i}_plant.json'),('new_null',G,'new_{i}_null.json')]:
            for i in range(4):calls.append(dict(name=f'{variant}_prior_{i}',arm='prior',variant=variant,case=i,path=str(base/'inputs'/template.format(i=i))))
    for c in calls:c['packet']=pin(c['path'])
    write(R/('PILOT_PROTOCOL1040.json'if pilot else'REPLAY_PROTOCOL1040.json'),dict(status='FROZEN_BEFORE_CALLS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),calls=calls,width=8192,depth=32,cap_seconds=240,one_serial_worker=True,engine=pin(G/'grow_prior'),priors=pin(R/'PRIORS1040.json'),input_seal=pin(R/('PILOT_INPUT_SEAL1040.json'if pilot else'PLANTS1040.json')),selection='Per-alphabet heldout loss only; no width/rank/search changes.',success='New prior retains truth through >=12letters in all9bodies in >=3/4newplants; all4newnulls EMPTY bydepth20 (largest historical1029nullend). Paired case comparisons also reported; no threshold selected from newnulls.',pilot_success='Truth retained through32letters/body in>=3/4pilotplants.',gate_rule='Atleast98%correct with every residual certified by exact ciphertext equivalence under legal key, exact whole-message reencryption; matched nulls no readable text. Passing pilot only admits a newly frozen owner gate; no Eye call in1040.',separation='All outputs sealed before truth ranking. One-executor exposed replay, not OS-isolated blindness.',no_eye_read=True))
    clock('stage3_protocol_frozen'if not pilot else'stage4_protocol_frozen')
def execute(pilot=False):
    protocol=R/('PILOT_PROTOCOL1040.json'if pilot else'REPLAY_PROTOCOL1040.json');f=read(protocol);assert (R/('PILOT_PUSHED1040.json'if pilot else'PROTOCOL_PUSHED1040.json')).exists()
    calls=[]
    for c in f['calls']:
        assert sha(c['path'])==c['packet']['sha256']
        rec=run(c['name'],read(c['path']),c['arm'],c['variant'],c['case']);calls.append(rec);write(G/('PILOT_PROGRESS1040.json'if pilot else'REPLAY_PROGRESS1040.json'),calls)
    write(R/('PILOT_OUTPUT_SEAL1040.json'if pilot else'REPLAY_OUTPUT_SEAL1040.json'),dict(status='SEALED_BEFORE_GRADING',utc=dt.datetime.now(dt.timezone.utc).isoformat(),protocol=pin(protocol),calls=calls))
    clock('stage3_outputs_sealed'if not pilot else'stage4_outputs_sealed')
def decode_code(code,ev):
    out=[[]for _ in range(9)]
    for c,e in zip(code,ev):
        for j in e['bodies']:out[j].append(ord(c)-97)
    return out
def answer_for(c):
    i=c['case'];v=c['variant']
    p=(P25/f'generated/answers/pilot_{i}.json')if v=='old_plant'else(G/f'answers/{"pilot"if v.startswith("pilot")else"new"}_{i}.json')
    return read(p)
def grade(pilot=False):
    clock('grading_start');seal=read(R/('PILOT_OUTPUT_SEAL1040.json'if pilot else'REPLAY_OUTPUT_SEAL1040.json'));grades=[];anatomy=[]
    for c in seal['calls']:
        assert sha(c['output']['path'])==c['output']['sha256'];d=read(c['input']['path'])if c['input']['path'].endswith('.json')else read(next(q['path']for q in read(R/('PILOT_PROTOCOL1040.json'if pilot else'REPLAY_PROTOCOL1040.json'))['calls']if q['name']==c['name']))
        ev=events(d['ct']);lengths=[[0]*9]
        for e in ev:
            ll=lengths[-1][:]
            for j in e['bodies']:ll[j]+=1
            lengths.append(ll)
        front=[r for r in map(json.loads,Path(c['output']['path']).read_text().splitlines())if r['type']=='frontier'];ranks=[];last=0;firstloss=None;ans=None
        if 'null'not in c['variant']:
            ans=answer_for(c);truth=''.join(chr(97+ans['text'][e['bodies'][0]][e['position']])for e in ev)
            for row in front:
                k=row['step']+1;rank=next((j+1 for j,p in enumerate(row['prefixes'])if p[0]==truth[:k]),None)
                if rank is not None:last=k
                elif firstloss is None:firstloss=k
                ranks.append(dict(events=k,position=row['position'],bodies=row['bodies'],body_depths=lengths[k],uniform_depth=min(lengths[k]),true_rank=rank,retained=row['retained']))
        g=dict(name=c['name'],arm=c['arm'],variant=c['variant'],case=c['case'],A=d['a'],summary=c['summary'],true_events=last if ans else None,true_body_depths=lengths[last]if ans else None,true_uniform_depth=min(lengths[last])if ans else None,last_true_rank=next((r['true_rank']for r in ranks if r['events']==last),None),first_loss_event=firstloss,at_depths={str(n):next((r for r in reversed(ranks)if r['uniform_depth']==n),dict(not_reached=True,true_rank=None))for n in[8,12,16,20,24,32]})
        write(G/f'{c["name"]}_ranks.json',ranks);g['all_ranks']=pin(G/f'{c["name"]}_ranks.json');grades.append(g)
        if ans and firstloss:
            step=firstloss-1;e=ev[step];parents=[['',0.,d['a']**2,0]]if not step else front[step-1]['prefixes']
            from gp1040_scores import increments
            inc=increments(d['a'],c['arm'],parents,ev,step)
            trueparent=next(p for p in parents if p[0]==truth[:step]);target=trueparent[1]+inc[trueparent[0]][ord(truth[step])-97]
            rank=1;letter=ord(truth[step])-97
            for p in parents:
                for a in range(d['a']):
                    sc=p[1]+inc[p[0]][a];code=p[0]+chr(97+a)
                    if sc>target+1e-9 or abs(sc-target)<=1e-9 and code<truth[:step+1]:rank+=1
            local=sorted(range(d['a']),key=lambda a:(-inc[trueparent[0]][a],a)).index(letter)+1
            competitors=[]
            for p in front[step]['prefixes'][:5]:
                txt=decode_code(p[0],ev);competitors.append(dict(code=p[0],score=p[1],body_prefixes=[''.join(ABC[d['a']][a]for a in v)for v in txt]))
            joins=ans.get('source',{}).get('joins',[]);atjoins=[z for z in joins if z['body']in e['bodies']and z['position']==e['position']]
            anatomy.append(dict(name=c['name'],case=c['case'],variant=c['variant'],arm=c['arm'],position=e['position'],body_group=e['bodies'],true_letter=ABC[d['a']][letter],true_letter_local_rank=local,true_child_language_rank_before_legality=rank,retained=front[step]['retained'],last_true_rank=g['last_true_rank'],true_prefixes=[''.join(ABC[d['a']][a]for a in row[:e['position']+1])for row in ans['text']],loss_at_disclosed_join=atjoins,competing_prefixes=competitors,reason='True branch falls below fixed-width language-ranked legal frontier; independent true-key checks distinguish pruning from illegal prefixes. Rank before legality is descriptive, not an exhaustive legal rank.'))
    new=[g for g in grades if g['variant']=='new_plant'and g['arm']=='prior'];null=[g for g in grades if g['variant']=='new_null'];passes=sum(g['true_uniform_depth']>=12 for g in new)
    success=passes>=3 and len(null)==4 and all(g['summary']['status']=='EMPTY'and g['summary']['complete_depth']<=20 for g in null)
    if pilot:success=sum(g['true_uniform_depth']>=32 for g in grades)>=3
    write(R/('PILOT1040.json'if pilot else'GRADES1040.json'),dict(status='DEPTH_PASS'if success else'SAME_WALL',success=success,passes_first12=passes,grades=grades,anatomy=anatomy,source='Sealed completed frontiers only; absence at unvisiteddepths is censored, not a measured rank.',readable_complete_messages=0,eye_calls=0))
    clock('stage3_complete'if not pilot else'stage4_pilot_complete',success=success)
if __name__=='__main__':
    mode=sys.argv[1];pilot='pilot'in sys.argv
    if mode=='freeze':freeze(pilot)
    elif mode=='run':execute(pilot)
    elif mode=='grade':grade(pilot)
