"""Independent 800k-character synthetic benchmark for the packed matcher."""
import json,random,time
from pathlib import Path
from screen import index_tape,SourceIndex,find_offsets

SEED=2026100612
LENS=(98,102,117,101,136,123,118,119)
N=800_000
LIMIT=60.0

def run():
    begin=time.monotonic(); deadline=begin+LIMIT; rng=random.Random(SEED); alpha='ABCDEFGHIJKLMNOPQRSTUVWXY'; plants=[]
    for body,width in enumerate(LENS):
        values=[rng.randrange(83) for _ in range(width)]; initial=tuple(rng.sample(alpha,25))
        for phase in range(3):
            labels=index_tape(values,phase); window=''.join(initial[x] for x in labels)
            plants.append({'body':body,'phase':phase,'labels':labels,'window':window,'key':{x:initial[x] for x in set(labels)}})
    prefix=N-sum(len(x['window']) for x in plants); source=''.join(rng.choices(alpha,k=prefix))+''.join(x['window'] for x in plants)
    if len(source)!=N: raise AssertionError('wrong source size')
    ix=SourceIndex(source,deadline); records=[]; offset=prefix
    for p in plants:
        res=find_offsets(p['labels'],ix,deadline=deadline); matches=[x for x in res['matches'] if x['offset']==offset]
        if res['status']!='COMPLETE' or len(matches)!=1 or matches[0]['mapping']!=p['key']: raise AssertionError(f'plant mismatch at body {p["body"]} phase {p["phase"]}')
        records.append({'body':p['body'],'phase':p['phase'],'offset':offset,'offsets_total':res['offsets_total'],'offsets_scanned':res['offsets_checked'],'match_count':res['match_count'],'constraints_applied':res['constraints_applied']})
        offset+=len(p['window'])
    if records[-1]['offset']!=N-LENS[-1] or offset!=N or time.monotonic()>deadline: raise AssertionError('final legal offset or time cap')
    return {'status':'PASS_INDEPENDENT_800K_SYNTHETIC_BENCHMARK','seed':SEED,'source_length':N,'body_lengths':list(LENS),'body_events':sum(LENS),'plant_count':len(plants),'all_planted_matches_recovered':True,'last_plant_at_final_legal_offset':True,'elapsed_seconds':time.monotonic()-begin,'records':records,'actual_or_corpus_access':False}

if __name__=='__main__':
    r=run();print(json.dumps({'status':r['status'],'elapsed_seconds':r['elapsed_seconds'],'source_length':r['source_length'],'plant_count':r['plant_count']}))
    (Path(__file__).parent/'benchmark_result.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
