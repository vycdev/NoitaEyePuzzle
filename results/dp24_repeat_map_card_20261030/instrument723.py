from common723 import *
import audit723 as A
import reducers723 as P
import report723 as R
def run():
    clock('H_instrument_before');t=time.monotonic();spent=list(rows(G/'spent_rows.jsonl'));historical=load(G/'historical_instrument.json')
    selected=[x for x in spent if x['id'] in ('R_6_3','K0') and x['group_corner']];by={(x['id'],x['trial']):x for x in selected};assert len(by)==108
    auth=load(D/'AUTHENTICATION.json');src=next(x['path'] for x in auth['external'] if x['path'].endswith('/confirmation/packets.jsonl'))
    checked=0
    for p in rows(src):
        if (p['id'],p['trial']) not in by:continue
        old=by[p['id'],p['trial']];a=P.heldout(p['S'],p['H'],P.raw(p['S']));b=A.card(p['S'],p['H']);A.compare(a,b,H_ORDER);A.compare(a,old,H_ORDER);checked+=1
    assert checked==108
    r=[x for x in selected if x['id']=='R_6_3'];k=[x for x in selected if x['id']=='K0'];assert len(r)==90 and len(k)==18
    tests={}
    for label,targets,ref in [('R_size',r,r),('K_power',k,r),('K_size',k,k),('R_power',r,k)]:
        vals=[R.depth(x,ref) for x in targets];hits=sum(v['p']<.05 for v in vals)
        assert hits==historical['tests'][label]['below05'],(label,hits)
        for got,old in zip(vals,historical['tests'][label]['rows']):
            for field in ('count','n_reference','p','reference_count_distribution'):assert got[field]==old[field],(label,field,got[field],old[field])
        tests[label]=dict(n=len(vals),below05=hits,depths=vals)
    assert tests['R_size']['below05']==5 and tests['K_power']['below05']==11 and tests['K_size']['below05']==0 and tests['R_power']['below05']==63
    save(D/'H_INSTRUMENT.json',dict(status='PASS',source='spent completed632 confirmation /644 instrument',own_H_recomputed_packets=checked,tests=tests,seconds=time.monotonic()-t))
    clock('H_instrument_checkpoint')
if __name__=='__main__':
    try:run()
    except Exception as e:
        save(D/'H_INSTRUMENT_FAILED.json',dict(status='H_INSTRUMENT_FAILED',error=repr(e)));raise
