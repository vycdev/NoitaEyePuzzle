import sys,json,time,datetime,hashlib
from pathlib import Path
from census import compute
from sealcheck import check
P=Path(__file__).resolve().parent
START=1793298750 # 18:32:30 UTC

def clock(stage):
    now=time.time(); assert now-START<10800
    record={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'awake_seconds':round(now-START,3)}
    with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
    print(json.dumps(record),flush=True)

def main():
    mode=sys.argv[1];clock('before_'+mode)
    if mode!='pilot':check()
    data=json.loads((P/'generated/packets.json').read_text()); auth=json.loads((P/'AUTHENTICATION.json').read_text())
    assert data['reads']==auth['dependency_reads'] and len(data['rows'])==16
    assert all(row['authentication']['match'] for row in data['rows'])
    assert sum(len(x['packet']['known'])==3 for x in data['rows'])==4 and sum(len(x['packet']['known'])==9 for x in data['rows'])==12
    rows=[]
    for index,item in enumerate(data['rows']):
        if mode=='pilot' and item['packet']['id'] not in ('pilot_0','main_2_3'):continue
        clock('before_'+item['packet']['id']);rows.append(compute(item,index));clock('after_'+item['packet']['id'])
    (P/'generated'/('PILOT.json' if mode=='pilot' else 'CENSUS.json')).write_text(json.dumps(rows,separators=(',',':'))+'\n')
    clock('after_'+mode)
if __name__=='__main__':main()
