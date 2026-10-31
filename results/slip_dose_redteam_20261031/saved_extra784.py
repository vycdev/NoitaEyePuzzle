print('784_SAVED_EXTRA_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter784 import *
from decision784 import *
from scipy.stats import fisher_exact
gs=defaultdict(dict)
for r in map(json.loads,(OLD/'main/rows.jsonl').open()):gs[r['id']][r['trial']]=r
tw=gs['TW_SB3L'];slip=gs['TWS_SB3L'];hist=read(D/'PROJECTIONS_FROZEN.json');p={}
def oddshare(q,A):
    h=geometry(q,A)['bank'];counts=[0,0]
    for a in h:
        for b in h:
            if a//41==b//41 and 2<=b-a<=12:counts[(b-a)%2]+=1
    return counts[1]/sum(counts)
for q in [6,5,4,3,2]:
    vals=[];late=[];cm=[]
    for t,r in slip.items():
        a=oddshare(q,30)/oddshare(6,30)
        lag=[max(0,round(tw[t]['lag'][j]+a*(r['lag'][j]-tw[t]['lag'][j]))) for j in range(64)]
        b=[sum(lag[s:e]) for s,e in [(0,4),(4,8),(8,16),(16,32),(32,64)]];S2=sum(lag[:32])
        vals.append(b);late.append(45<=S2<=95 and b[0]<=6 and b[1]>=8 and b[2]<=24 and b[3]>=28 and b[4]<=24)
        cm.append(r['MF'] and r['largest']<=5 and 45<=S2<=95 and b[0]<=6 and b[1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122)
    p[q]={'raw_bin_means':np.mean(vals,axis=0).tolist(),'raw_bin_medians':np.median(vals,axis=0).tolist(),'LATE5':event(late),'CMm5':event(cm),'oddshare27':oddshare(q,27),'oddshare30':oddshare(q,30)}
write(D/'KERNEL_PROJECTIONS_FROZEN.json',{'utc':utc(),'before_fresh_draws':True,'method':'Paired 780 TW/q6 per-lag empirical return kernel: affine interpolation/extrapolation indexed by public 30-reader bank odd-difference share; round nonnegative per lag. CMm5 projects only the return gates, holding q6 class/floor gates fixed. This approximation is explicitly not an identified machine law.','predictions':p,'n':4096})
splits={};book={}
for lang in ['en','fi']:
    rs=list(slip.values())+list(gs['R63_SB3L'].values());splits[lang]=paired(rs,'TWS_SB3L','R63_SB3L','CMm5',lang)
for b in sorted({r['book'] for r in slip.values()}):
    rr=[r for a in ['TWS_SB3L','R63_SB3L'] for r in gs[a].values() if r['book']==b];book[b]=paired(rr,'TWS_SB3L','R63_SB3L','CMm5')
ft=fisher_exact([[splits['en']['wins'],splits['en']['losses']],[splits['fi']['wins'],splits['fi']['losses']]])
forms={}
for slot in [0,1]:
    path=ROOT/'results/marathon42_20261031/generated/main'/f'part{slot}'/'rows.jsonl'
    for line in path.open():
        r=json.loads(line)
        if not r['id'].startswith('RECORD_LEMMA_FIELDS'):continue
        forms.setdefault(r['id'],[]).append(r)
fo={}
for a,rs in forms.items():
    means=np.mean([r['gap_counts'] for r in rs],axis=0).tolist() if 'gap_counts' in rs[0] else None
    fo[a]={'n':len(rs),'mean_gaps':means,'available_fields':list(rs[0])}
forced=T.FA.skeleton(3);guaranteed=[]
for i,j,d,s,e in T.FA.WINDOWS:
    s+=3 if (i,j,d,s,e)==T.FA.EXCEPT else 0
    guaranteed.append((i,j,d,s,e))
nodes={T.OFF[i]+t for i,j,d,s,e in guaranteed for t in range(s,e)}|{T.OFF[j]+t+d for i,j,d,s,e in guaranteed for t in range(s,e)}
ends=Counter();records=[];n=0
for line in (OLD/'main/packets.jsonl').open():
    q=json.loads(line)
    if q['id']!='TWS_SB3L':continue
    _,hh,nn=T.R.detect(q['S']);extra=set();missing=set(nodes)
    for h in hh[:nn]:
        for t in range(h.s,h.t):
            pts=[T.OFF[h.i]+t,T.OFF[h.j]+t+h.d];missing.difference_update(pts)
            for pp in pts:
                if pp in nodes or pp in extra:continue
                extra.add(pp);matches=[z for z in guaranteed if z[:3]==(h.i,h.j,h.d)]
                why='other_alignment'
                if matches:
                    why='left_extension' if t<min(z[3] for z in matches) else 'right_extension' if t>=max(z[4] for z in matches) else 'between_windows'
                ends[why]+=1
    records.append({'trial':q['trial'],'text_R':len(nodes),'detected_R':slip[q['trial']]['R'],'extra_nodes':len(extra),'missing_nodes':len(missing)})
    n+=1
    if n==256:break
write(D/'SAVED_LANGUAGE_AND_R.json',{'utc':utc(),'language_discordances':splits,'book_discordances':book,'Fisher_EN_FI_discordance_p_two_sided':float(ft.pvalue),'interpretation':'Alphabet size, language and book are confounded in saved arms. Heterogeneity can be tested; its cause cannot be identified from these rows. No alphabet-recoding run is authorized.','forced_R':forced,'nodes_R':len(nodes),'extra_detector_nodes_by_end':dict(ends),'blocks':records,'forms_saved':fo})
checkpoint('stage1_extra',saved_blocks=256,forms_rows=sum(len(v) for v in forms.values()))
