import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common755 import *
def bf(x):return '∞' if x is None else f'{x:.3f}'
def rat(a,b):
 if a==b==0:return 'undefined'
 if a==0:return '−∞'
 if b==0:return '+∞'
 return f'{math.log2(a/b):.3f}'
if __name__=='__main__':
 get=lambda n:json.loads((D/n).read_text());p=ROOT/'notes/E8_KEY_REALITY_20261031.md';s=p.read_text();disp=get('DISPERSION.json')['groups']['all']['all'];cov=get('PAIR_COVARIANCE.json')['groups']['all'];g=get('STAGE6_GROUPS.json');bits=get('STAGE6_BITS.json');rect=get('RECTANGLE.json')
 extra=f'\nThe E8 variance itself is {disp["E8_variance_ratio"]:.4f} times its independent-return binomial reference; the all-cell mean run length is {disp["mean_run_length"]:.4f}, and E[L²]/E[L] is only {disp["run_length_factor"]:.4f}. The exact sample covariance decomposition attributes {100*cov["between_fraction"]:.2f}% of E8 variance to covariance between pair contributions, with {100*cov["within_fraction"]:.2f}% within pairs. Thus consecutive run length alone does not explain the “about five” dispersion. The largest low-minus-rest count change is the 5–8 bin (−12.63 returns), followed by 1–4 (−11.28); low E8 mainly reflects missing early returns across correlated pairs, rather than a single exceptional long run. This additional analysis is exposed, post hoc and LATE_DESCRIPTIVE; no classifier or cipher parameter was fitted. See DISPERSION.json and PAIR_COVARIANCE.json.\n'
 s=s.replace('## E8 in bits — Stage6 only, exposed and post hoc',extra+'\n## E8 in bits — Stage6 only, exposed and post hoc')
 start=s.index('|Window / J condition|');end=s.index('Tail:45≤S2',start)
 table=['|Window / J condition|K0 count; bits [95%]|K0_LOW count; bits [95%]|R_6_3 count; bits [95%]|R/K0 log2 rate ratio|','|---|---|---|---|---:|']
 for name in ['tail','window','narrow']:
  for join in ['none','J>=90','J111+-20']:
   key=name+'/'+join;rr=[bits['rates'][a]['all'][key] for a in ['K0','K0_LOW','R_6_3']];cells=[f'{r["count"]}/1024; {bf(r["bits"])} [{bf(r["bits95"][0])}, {bf(r["bits95"][1])}]' for r in rr];table.append('|'+key+'|'+'|'.join(cells)+'|'+rat(rr[2]['rate'],rr[0]['rate'])+'|')
 s=s[:start]+'\n'.join(table)+'\n\n'+s[end:]
 s=s.replace('These are joint rates, not a conditional independence factorization.','These are joint rates, not a conditional independence factorization. A null bits endpoint means positive infinity when no event was observed; this is finite-sample censoring, not impossibility. Language splits and exact rate intervals remain in STAGE6_BITS.json.')
 a=s.index('Eye receipt group recount:');b=s.index('## Validation, repairs, limits and delivery',a)
 tab=['Only the committed SITES.json receipt was read during Stage 6; no raw Eye input or linked source receipt was opened. Every lag per pair is retained in STAGE6_EYE_GROUPS.json.','', '|Pair group|Eye early/returns; E8|Saved K0 early/returns; E8|Saved R_6_3 early/returns; E8|','|---|---|---|---|']
 for name in ['all','E1_W1','E4_E5','without_E1_W1','without_both']:
  vals=[g['eye'][name],g['synthetic']['groups']['K0']['all'][name],g['synthetic']['groups']['R_6_3']['all'][name]];tab.append('|'+name+'|'+'|'.join(f'{v["early"]}/{v["returns32"]}; {v["E8"]:.4f}' for v in vals)+'|')
 tab+=['', 'All 2,048 saved751 K0/R_6_3 packets were replayed from their original trial IDs in namespace751000000, with every key/source hash and all64 lag counts matching, plus independent physical decode. No new draws were made. Excluding each arm’s own two highest-count pairs gives E8='+f'{g["synthetic"]["groups"]["K0"]["all"]["without_own_top2"]["E8"]:.4f} for K0 and {g["synthetic"]["groups"]["R_6_3"]["all"]["without_own_top2"]["E8"]:.4f} for R_6_3. Neither arm’s lateness is carried solely by its top pairs. The Eye background after both prominent pairs are removed is7/37=.1892, the latest group; removing E1/W1 alone leaves11/48=.2292. Thus its lateness is not the13-run’s doing. STAGE6_SYNTHETIC_GROUPS.json includes both language splits and top-pair shares; STAGE6_REBUILD.json verifies the canonical recount.','']
 s=s[:a]+'\n'.join(tab)+'\n'+s[b:]
 s=s.replace('The33–64 comparison to754’s .39–.43 is read from the displayed fractions above;', 'The 33–64 key share persists strongly: English35.8% is below754’s .39–.43 range, while Finnish41.1% is inside it. The English key variance remains comparable to754, with a larger source component diluting its fraction;')
 s=s.replace('Components agree with an independent projection', 'All floor rows denote pass indicators; raw counters remain in the stored rows. The primary E8 comparison and the descriptive metric table use separate pre-frozen resampling seeds, so their Monte Carlo intervals/p values differ slightly. Components agree with an independent projection')
 s=s.replace('Empty-directory canonical rebuilds cover rectangle/held/corner tables, intervals and tests;', 'Empty-directory canonical rebuilds cover rectangle/held/corner tables, intervals and tests; SUPPLEMENTAL_VALIDATION.json also rebuilds all6000 calibration-table intervals and all power/statistical products, and ROW_LABEL_AUDIT.json adds a post-main, report-only row-to-statistics rehearsal of every label;')
 s=s.replace('No752/753 notes/results', 'No752/753 notes/results')
 # Improve prose spacing while preserving cipher/model names and file paths.
 pairs={'Step755':'Step 755','step755':'step 755','Stage0':'Stage 0','Stage1':'Stage 1','Stage2':'Stage 2','Stage3':'Stage 3','Stage4':'Stage 4','Stage5':'Stage 5','Stage6':'Stage 6','saved751':'saved 751','before Stage 2;':'before Stage 2;','freshK0':'fresh K0','all64':'all 64','all6000':'all 6000','with8192':'with 8192','with every':'with every','SD.03':'SD .03','SD0':'SD 0','keySD':'key SD','16K0':'16 K0','16R_6_3':'16 R_6_3','512K0':'512 K0','8R_6_3':'8 R_6_3','2048-key':'2048-key','50032×128':'500 32×128','5002048':'500 2048','754K0':'754 K0','751K0':'751 K0','both32':'both 32','the13-run':'the 13-run','is7/37':'is 7/37','leaves11/48':'leaves 11/48','English35.8%':'English 35.8%','Finnish41.1%':'Finnish 41.1%','below754':'below 754','to754':'to 754','per language:8192':'per language: 8192',';32':' ; 32',';8':'; 8','against3.7%':'against 3.7%','source0':'source 0','counts32':'counts 32','keys×8':'keys × 8','before packet1':'before packet 1','J5,C5':'J5, C5','E8,S2':'E8, S2','Source32':'Source 32'}
 for a,b in pairs.items():s=s.replace(a,b)
 clocks=readrows(D/'CLOCK.jsonl');tm={r['stage']:r['awake_seconds'] for r in reversed(clocks)};timing=[('Stage 0',0,tm['stage0_complete_checkpoint']),('Stage 1',tm['stage1_before'],tm['stage1_checkpoint']),('Stage 2',tm['stage2_before'],tm['stage2_checkpoint']),('Stage 3',tm['stage3_before'],tm['stage3_checkpoint']),('Stage 4 including power',tm['stage4_before'],tm['power_checkpoint']),('Stage 5 including late covariance',tm['stage5_before'],tm['late_stage5_pair_covariance_checkpoint']),('Stage 6 including replay',tm['stage6_before'],tm['stage6_checkpoint'])]
 s+='\nStage clock checkpoints (UTC elapsed charged awake):\n\n|Stage|Minutes|Cap minutes|\n|---|---:|---:|\n'+'\n'.join(f'|{name}|{(b-a)/60:.3f}|{cap}|' for (name,a,b),cap in zip(timing,[20,25,40,60,30,15,15]))+'\n'
 s+='\nInput-scope note: the initial filename-only discovery was broader than the exact-path allowlist; no protected fixture, historical-answer or running752/753 note/result content was opened or hashed. Later content reads were confined to the named completed studies and owned task files.\n'
 p.write_text(s)
 pending=ROOT/'notes/pending/step755_IDEAS_ROWS.md';t=pending.read_text().replace('Step755','Step 755').replace('with8192','with 8192').replace('a2048-key','a 2048-key').replace('labelE8','label E8').replace('cornerCORNER','corner CORNER').replace('toStage6','to Stage 6');pending.write_text(t)
 save('REPORT_ADDENDUM.json',{'status':'LATE_DESCRIPTIVE','E8_pair_covariance_included':True,'synthetic_saved_seed_replay_groups_included':True,'bits_exact_intervals_included':True,'stage_minutes':{name:(b-a)/60 for name,a,b in timing},'report_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 print('REPORT_ADDENDUM_DONE')
