from core738 import *
import statistics
from fractions import Fraction
from audit732 import interval
def exact_rank_growth(short,long):
    if not short or not long:return dict(status='NOT_ESTIMABLE',reason='Need rival-bearing complete packets at both125 and500')
    vals=short+long;n=len(vals);ranks=[]
    for v in vals:ranks.append(2*sum(w<v for w in vals)+sum(w==v for w in vals)+1)
    count=len(long);observed=sum(ranks[len(short):]);dp=[{} for _ in range(count+1)];dp[0][0]=1
    for rank in ranks:
        for k in range(count,0,-1):
            for total,num in list(dp[k-1].items()):dp[k][total+rank]=dp[k].get(total+rank,0)+num
    denominator=math.comb(n,count);numerator=sum(v for s,v in dp[count].items() if s>=observed)
    assert sum(dp[count].values())==denominator
    return dict(status='EXACT',short_n=len(short),long_n=len(long),doubled_rank_sum=observed,p=str(Fraction(numerator,denominator)),p_float=numerator/denominator,alternative='500-character maximum legal rival distance stochastically larger than125; conditional on complete rival-bearing packets; tied midranks exact')
def exact_binary_trend(groups):
    ns=[len(g) for g in groups];ss=[sum(v>20 for v in g) for g in groups];total=sum(ss);n=sum(ns)
    if not n:return dict(status='NOT_ESTIMABLE')
    obs=sum(j*s for j,s in enumerate(ss));num=0;den=math.comb(n,total)
    for x in range(max(0,total-ns[1]-ns[2]),min(ns[0],total)+1):
        for y in range(max(0,total-x-ns[2]),min(ns[1],total-x)+1):
            z=total-x-y
            if y+2*z>=obs:num+=math.comb(ns[0],x)*math.comb(ns[1],y)*math.comb(ns[2],z)
    return dict(status='EXACT',n=ns,above20=ss,p=str(Fraction(num,den)),p_float=num/den,alternative='increasing probability that maximum A-top rival distance exceeds20')
def build(toy,n83,main,n9):
    cells=[];groups={}
    for arm in ('SHARED','TAIL'):
        groups[arm]=[]
        for k in (1,2,4):
            rs=[r for r in toy if r['arm']==arm and r['k']==k];complete=[r for r in rs if r['complete']]
            sizes=[x['differing_characters'] for r in complete for x in r['rivals'] if x['beyond_root']]
            packets=[max(x['differing_characters'] for x in r['rivals'] if x['beyond_root']) for r in complete if any(x['beyond_root'] for x in r['rivals'])]
            legal_packets=[r['all_legal']['max_beyond_size'] for r in complete if r.get('all_legal',{}).get('beyond_root',0)>0]
            groups[arm].append(legal_packets)
            legal_hist={}
            for r in complete:
                for d,c in r.get('all_legal',{}).get('beyond_size_histogram',{}).items():legal_hist[d]=legal_hist.get(d,0)+c
            cells.append(dict(arm=arm,length=125*k,attempted=len(rs),complete=len(complete),beyond_root_packets=len(packets),
                rate=len(packets)/len(rs) if rs else None,interval95=interval(len(packets),len(rs)) if rs else None,
                sizes=sorted(sizes),size_min=min(sizes,default=None),size_max=max(sizes,default=None),
                shares=[s/(125*k) for s in sorted(sizes)],clock_histogram={str(t):sum(t in x['clocks'] for r in complete for x in r['rivals'] if x['beyond_root']) for t in sorted({t for r in complete for x in r['rivals'] if x['beyond_root'] for t in x['clocks']})},
                legal_beyond_root_packets=len(legal_packets),legal_rate=len(legal_packets)/len(rs) if rs else None,
                legal_interval95=interval(len(legal_packets),len(rs)) if rs else None,legal_size_histogram=legal_hist,
                positive_beyond_root_packets=sum(r.get('all_positive',{}).get('beyond_root',0)>0 for r in complete),
                period_two_packets=sum(any(x['kind']=='PERIOD_TWO' for x in r.get('mechanism_rivals',[])) for r in complete),
                period_two_sizes=[x['changed'] for r in complete for x in r.get('mechanism_rivals',[]) if x['kind']=='PERIOD_TWO'],
                seconds=sum(r['inclusive']['seconds'] for r in rs)))
    laws=[]
    for law in ('K0_661','EXT_613'):
        for scope in ('all','en','fi'):
            rs=[r for r in n83 if r['law']==law and (scope=='all' or r['language']==scope)]
            beyond=[x for r in rs for x in r['rivals'] if x['beyond_root']]
            laws.append(dict(law=law,scope=scope,packets=len(rs),root_expected=sum(r['expected_root_count'] for r in rs),
                root_found=sum(r['found_root_count'] for r in rs),beyond_root=len(beyond),
                beyond_root_packets=sum(any(x['beyond_root'] for x in r['rivals']) for r in rs),
                over20=sum(x['changed']>20 for x in beyond),zero_upper95=1-.05**(1/len(rs)) if rs and not beyond else None))
    complete=[r for r in n9 if r['complete']]
    def median(key):
        vals=[r[key] for r in complete if r.get(key) is not None];return statistics.median(vals) if vals else None
    return dict(toy_cells=cells,toy_trends={a:dict(endpoint_rank=exact_rank_growth(g[0],g[2]),binary=exact_binary_trend(g)) for a,g in groups.items()},
        N83=laws,N83_verdict=finalize(dict(controls=True,finder_power=True,rows=n83)) if n83 else 'NOT_RUN',
        stage4_label=stage4_label(main,n9),N11_rows=main,
        offline=dict(saved_complete_catalogues=len(n9),P2_complete=len(complete),
            saved_classes=sum(r['saved_positive_classes'] for r in n9),saved_useful_classes=sum(r['saved_useful_classes'] for r in n9),
            saved_useful_share=sum(r['saved_useful_classes'] for r in n9)/sum(r['saved_positive_classes'] for r in n9) if n9 else None,
            median_after_first_share=median('after_first_share'),median_after_useful_share=median('after_useful_share'),
            median_first_class=median('first_class_seconds'),median_exhaustion=median('exhaustion_seconds'),
            median_costs={k:statistics.median(r['costs'].get(k,0) for r in complete) for k in ('encoding','solving','class_blocks','replay')} if complete else {}))
def markdown(data,n83):
    s='|Arm|Characters|Complete / attempted|Legal beyond root|A-top beyond root|A-top size range|\n|---|---:|---:|---:|---:|---|\n'
    for r in data['toy_cells']:s+=f"|{r['arm']}|{r['length']}|{r['complete']}/{r['attempted']}|{r['legal_beyond_root_packets']}|{r['beyond_root_packets']}|{r['size_min']}–{r['size_max']}|\n"
    s+='\n|Law|Scope|Packets|Expected / found roots|Beyond root|Zero upper95%|\n|---|---|---:|---:|---:|---:|\n'
    for r in data['N83']:s+=f"|{r['law']}|{r['scope']}|{r['packets']}|{r['root_expected']}/{r['root_found']}|{r['beyond_root']}|{r['zero_upper95']}|\n"
    s+='\n|N83 packet|Law|Rivals|Changed characters|G|Shared all-body cells|\n|---|---|---:|---|---|---|\n'
    for r in n83:s+=f"|{r['tag']}|{r['law']}|{len(r['rivals'])}|{[x['changed'] for x in r['rivals']]}|{[x['G'] for x in r['rivals']]}|{[x['shared_all'] for x in r['rivals']]}|\n"
    s+='\n|N11 packet|First class s|Plant class s|Classes|Best G|Exhaustion s|Status|\n|---|---:|---:|---:|---:|---:|---|\n'
    for r in data['N11_rows']:s+=f"|{r['tag']}|{r['first_class_seconds']}|{r['plant_class_seconds']}|{r['classes']}|{r['best_G']}|{r['exhaustion_seconds']}|{r['status']}|\n"
    return s
def main():
    import sys
    dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True)
    toy=read('TOY_ROWS.json')['rows'] if (ROOT/'TOY_ROWS.json').exists() else []
    n83=read('N83_ROWS.json')['rows'] if (ROOT/'N83_ROWS.json').exists() else []
    main=read('N11_ROWS.json')['rows'] if (ROOT/'N11_ROWS.json').exists() else []
    n9=read('OFFLINE_N9_ROWS.json')['rows'] if (ROOT/'OFFLINE_N9_ROWS.json').exists() else []
    data=build(toy,n83,main,n9)
    (dest/'TABLES.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    (dest/'TABLES.md').write_text(markdown(data,n83))
if __name__=='__main__':main()
