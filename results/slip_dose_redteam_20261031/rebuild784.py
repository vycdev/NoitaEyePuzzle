print('784_REBUILD_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import importlib,independent784
importlib.reload(independent784)
from independent784 import *
def main():
    if not (D/'INDEPENDENT_BEFORE_780_CODE.json').exists():write(D/'INDEPENDENT_BEFORE_780_CODE.json',{'utc':utc(),'files':{n:filehash(D/n) for n in ['independent784.py','independent784.cpp']},'restriction':'No 780 machine/counter/finalizer code opened at authoring freeze. 759 codec/source and 770 reducer read for external interface contracts; independently authored algorithms and explicit ambiguity guesses for detector length/richness.'})
    rows={};counts=defaultdict(Counter);enc=defaultdict(Counter)
    with (OLD/'main/rows.jsonl').open() as f:
        for line in f:
            r=json.loads(line);a=r['id'];lang=r['language']
            if a not in ['TWS_SB3L','R63_SB3L','K0_F1L']:continue
            take=counts[a][lang]<128
            if take:counts[a][lang]+=1
            if take or (a=='TWS_SB3L' and r['CMm5']):rows[r['trial'],a]=r
    discrepancies=[];encoded=[];counter=Counter();first=True
    with (OLD/'main/packets.jsonl').open() as f:
        for line in f:
            p=json.loads(line);key=(p['trial'],p['id'])
            if key not in rows:continue
            r=rows[key];a=p['id'];lang=p['language'];lim=32 if a=='TWS_SB3L' else 8
            if enc[a][lang]<lim:
                S=[encode(s,p['key']) for s in p['pt']];pt=[decode(s,p['key']) for s in p['S']]
                assert S==p['S'] and pt==p['pt'],('codec',key)
                enc[a][lang]+=1;encoded.append([*key,lang,p['packet_hash']])
            new={**returns(p['S']),**graph(p['S'])};counter[a]+=1
            fields=['S2','bins','E8','Omega','gap_counts','gaps64','R','J','M','largest','n5','passages','component_sizes']
            ds={k:{'new':new[k],'saved':r[k]} for k in fields if new[k]!=r[k]}
            if ds:
                discrepancies.append({'trial':p['trial'],'id':a,'fields':ds,'new_windows':new['windows']})
                if first:write(G/'first_difference_packet.json',p);first=False
    name='INDEPENDENT_RESOLVED_COMPARISON' if (D/'INDEPENDENT_INITIAL_COMPARISON.json').exists() else 'INDEPENDENT_INITIAL_COMPARISON'
    write(D/(name+'.json'),{'utc':utc(),'encoded':encoded,'encoded_by_language':{a:dict(c) for a,c in enc.items()},'counter_rows':dict(counter),'discrepancy_count':len(discrepancies),'discrepancies':discrepancies[:8],'all_discrepancies_locator':'generated/'+name+'_discrepancies.json'})
    write(G/(name+'_discrepancies.json'),discrepancies)
    plan=sb3l_plan();write(D/'INDEPENDENT_SB3L_PLAN.json',plan)
    checkpoint('independent_initial',checked=dict(counter),discrepancies=len(discrepancies))
if __name__=='__main__':main()
