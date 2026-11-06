"""Unchanged COUNTGATE1141 AST functions with honest capped framed callbacks."""
from pb1147_model import *
from pb1147_native import death_native
defs(ROOT/'scripts/m96_1141_countgate.py',{'summary','expectation','admission_report'},globals())
def main(host):
    clock('stage1_count_before',host=host);assert read(R/'KNOWN_BANK1147.json')['status']=='PASS';d=next(x for x in DESIGNS if x['id']==host);model=read(R/'BANKMODEL1147.json');rows=[]
    for rungnum,rung in enumerate(['R0','R1','R2']):
        rule=next(r for r in model['rows'] if r['host']==host and r['rung']==rung);cache={};measurements=[];base=1147200000+1000*d['index']+100*rungnum
        def callback(flat):
            signature=tuple(flat)
            if signature in cache:return cache[signature]['first_death']
            ct=[];at=0
            for size in L:ct.append(flat[at:at+size]);at+=size
            cap,total=(20,24) if rung=='R0' else (2,4);result=death_native(d,ct,call_cap=cap,total_cap=total) if rung=='R0' else death(d,rung,ct,call_cap=cap,total_cap=total);result.update(input_sha256=hashlib.sha256(json.dumps(ct,separators=(',',':')).encode()).hexdigest());cache[signature]=result;measurements.append(result)
            i=len(measurements)-1;print('COUNT',host,rung,i,result['status'],result['first_death'],round(result['seconds'],2),flush=True);write(G/f'outputs/count_{host}_{rung}_progress.json',measurements);return result['first_death']
        report=admission_report(label=host+'_'+rung,mechanical_count=rule['mechanical_count'],naming_count=rule['naming_count'],alias_classes=rule['alias_classes'],reach=[27],first_death=callback,seed_base=base,proof=dict(bank_model=pin(R/'BANKMODEL1147.json'),paid='49independent83positiondialsplusrungbankchoices',reach='Exactly27everyfixedlegalhistory',alias_classes=rule['aliases_per_class'],framing=L,callback='1141flatuniformdrawispartitionedintothefixed933ninebodyframing;pairedemptyconditioncachedexactly. ExactdeathsorNone;Noneisdisaggregatedbelow.'))
        report.update(measured=measurements,status_counts=dict(collections.Counter(x['status'] for x in measurements)),call_cap_seconds=20 if rung=='R0' else 2,total_cap_seconds=24 if rung=='R0' else 4,WALL_is_not_survival=True,source_countgate_pin=pin(ROOT/'scripts/m96_1141_countgate.py'))
        rows.append(report);write(R/f'COUNT_{host}_1147.json',dict(rows=rows,synthetic_only=True))
    clock('stage1_count_complete',host=host)
if __name__=='__main__':main(sys.argv[1])
