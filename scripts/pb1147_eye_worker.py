"""One frozen known-bank Eye first-death worker, used only inside Stage5."""
from pb1147_native import *
def run(host,inp,out,total_seconds=1500,call_seconds=180):
    ct=read(inp)['ciphertext'];d=next(d for d in DESIGNS if d['id']==host);EG=Path(out).parent;tick=time.monotonic();deadline=tick+total_seconds;lo=0;hi=1028;H=1027;calls=[];sat_endpoint=None;unsat_endpoint=None;blocked=set();requests=[]
    def receipt(final=False):
        first=hi if hi-lo==1 and hi<=1027 else None
        o=dict(host=host,rung='R0',route='FIRST_DEATH_ONLY',status='EXACT_FIRST_DEATH' if first is not None else 'LEGAL_FULL_KEY' if lo==1027 else 'WALL' if final else 'RUNNING',first_death=first,lower_SAT=lo,upper_UNSAT=hi if hi<=1027 else None,sat_endpoint=sat_endpoint,unsat_endpoint=unsat_endpoint,calls=calls,had_capped_calls=bool(blocked),blocked_prefixes=sorted(blocked),seconds=time.monotonic()-tick,null_calls=[],requests=requests,worker_pid=os.getpid())
        write(out,o);return o
    while True:
        remain=deadline-time.monotonic()
        if remain<=.1:break
        o=native(d,prefix(ct,H),seconds=min(call_seconds,max(.01,remain-.1)));op=EG/f'{host}_R0_prefix{H}.json';write(op,o);rec=dict(H=H,status=o['status'],output=pin(op),seconds=o['seconds'],nodes=o.get('nodes'));calls.append(rec);print('EYE_R0_PREFIX',host,H,o['status'],round(o['seconds'],3),o.get('nodes'),flush=True)
        if o['status']=='SAT':
            assert literal(d,o['key'],o['plaintext'])==prefix(ct,H);lo=max(lo,H);sat_endpoint=rec
        elif o['status']=='UNSAT':hi=min(hi,H);unsat_endpoint=rec
        else:
            blocked.add(H);requests.append(dict(reason='R0prefixcallWALL',host=host,H=H,priced_call_seconds=600,no_credit_for_this_call=True))
        receipt()
        if hi-lo==1 or lo==1027:break
        candidates=[h for h in range(lo+1,min(hi,1028)) if h not in blocked]
        if not candidates:break
        mid=(lo+hi)//2;H=min(candidates,key=lambda h:(abs(h-mid),-h))
    result=receipt(final=True)
    if result['status']=='WALL':requests.append(dict(reason='R0firstdeathWALL',host=host,lower_SAT=lo,upper_UNSAT=hi if hi<=1027 else None,priced_call_seconds=600,priced_total_seconds=1800));result=receipt(final=True)
    return result
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--host',required=True);p.add_argument('--input',required=True);p.add_argument('--output',required=True);p.add_argument('--total-seconds',type=float,default=1500);p.add_argument('--call-seconds',type=float,default=180);a=p.parse_args();run(a.host,a.input,a.output,a.total_seconds,a.call_seconds)
