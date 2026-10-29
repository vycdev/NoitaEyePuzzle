from pathlib import Path
import datetime as dt,hashlib,json
O=Path(__file__).resolve().parent
start='2026-10-29T21:01:24+00:00'
def save(n,x): (O/n).write_text(json.dumps(x,indent=2)+'\n')
save('START.json',dict(start_utc=start,cap_seconds=14400,clock='UTC elapsed conservatively charged as awake on never-sleep Mac',step=312,lane=2,workers=1))
names=['AC6','SHORT_RUN','GAP_CV2','HAZARD_3_MINUS_1','EW_CONTRAST','AC4_EXCESS','PATTERN3','CONTEXT3']
defs=[
 'For each lag l=1..6 pool paired Bernoulli cells (R_t,R_(t+l)) over eligible pair strings. A_l=(n11+.5)/(n11+n10+1)-(n01+.5)/(n01+n00+1). AC6=mean A_l.',
 'Enumerate maximal 1-runs separately in every eligible pair string, including observed boundary runs. SHORT_RUN=number of runs of length2..12 / number of runs of length1..12; zero denominator maps to0. Runs>=13 are excluded from both counts.',
 'Within each eligible pair string take gaps g between consecutive 1 positions. Pool n,sum g,sum g^2. GAP_CV2=n*sum(g^2)/(sum g)^2-1; no gaps maps to0.',
 'For z in{1,3}, count occurrences of history 1 followed by exactly z zeros with a following bit observed (D_z); count those with next bit1 (N_z). H_z=(N_z+.5)/(D_z+1). Statistic H_3-H_1. Histories may overlap.',
 'Pool return counts C and opportunities O for cross E/W and same E/W pairs, using fixed E/W identities, not reindexed message parity. Statistic (C_cross+.5)/(O_cross+1)-(C_within+.5)/(O_within+1).',
 'Using the same pooled A_l as AC6, A_4-(A_2+A_3+A_5+A_6)/4.',
 'At eligible pair positions t>=d+4, x=1 if the previous3 ciphertext letters in the two messages have identical canonical equality patterns, else0; y=R_t. Statistic (n11+.5)/(n11+n10+1)-(n01+.5)/(n01+n00+1). Pattern uses within-window equality only.',
 'Within each individual body, enumerate pairs u<v of start positions with u>=fixed opening length, v+3<body length, and identical literal ciphertext triples at u:u+3 and v:v+3. Let D count all such pairs and N count those also equal at u+3,v+3. CONTEXT3=(N+.5)/(D+1). Overlaps allowed.'
]
preds=[
 ['moderate','lower than K0','low/moderate','high','high','TB3-like or higher'],
 ['moderate','lower than K0','low/moderate','high','high','TB3-like or higher'],
 ['moderate','moderate','moderate','high','high','TB3-like or higher'],
 ['near0','possible positive proxy','near0','possible positive','possible positive','near0'],
 ['no signed shift','no signed shift','no signed shift','no signed shift','no signed shift','no signed shift'],
 ['near0','possible positive proxy','near0','near0','near0','near0'],
 ['weak positive','weak/uncertain','weak positive','positive after alignment','positive after alignment','positive'],
 ['low','low: deck remains','low','possibly higher on repeated source','possibly higher on repeated source','possibly higher']]
save('CANDIDATES.json',dict(stage=1,candidates=[dict(id=n,definition=d,prediction=dict(zip(['K0','LF4','TB3','FA16','SR12','TB3-S90'],p))) for n,d,p in zip(names,defs,preds)],inputs='Only nine ciphertext c1 bodies, fixed identities and opening lengths; no source/key or fitted map',missing='Frozen conventions in definitions; no candidate dropped for a finite zero denominator',pilot=dict(namespace=312000000,groups=16,languages=dict(en=8,fi=8),AUC='max(P(X>Y)+.5P(X=Y),1-that); all 256 cross-packet comparisons, not a paired-difference AUC',qualifies='Absolute pooled Spearman <=.7 with each of E8,S2,b AND orientation-free AUC>=.80 for a pair involving LF4 or K0',correlation='All 96 pilot packets pooled, midranks, abs; undefined constant correlation=0 with explicit flag; per-arm correlations descriptive',new_candidates='Forbidden for Eye; no posthoc list planned'),reference=dict(namespace=312100000,groups=64,languages=dict(en=32,fi=32),statistics='qualifying candidates only; 384 packets physically inverse-location decoded and re-encrypted; exact independent sufficient-count equality')))
files=['CANDIDATES.json','theory.md']
save('THEORY_SEAL.json',dict(sealed_utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_any_simulation=True,files=[dict(path=f,sha256=hashlib.sha256((O/f).read_bytes()).hexdigest()) for f in files]))
with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage='Stage1 theory sealed',utc=dt.datetime.now(dt.timezone.utc).isoformat(),charged_seconds=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(start)).total_seconds()))+'\n')
