import collections,json,pathlib,statistics,time
import count514 as c
p=c.P;g=c.G
inv=list(c.readlines(g/'inventory.jsonl'));nums=json.loads((g/'numerical.json').read_text());bs={(r['cohort'],r['trial'],r['id']):r for r in nums};projcount=0
by=collections.Counter()
for cohort in ('main','main_v2'):
 for q in c.readlines(c.SRC/'generated'/f'{cohort}_projection.jsonl'):
  c.edges(q['S'],q['H']);projcount+=1
for q in inv:by[(q['cohort'],q['id'],q['status'])]+=1
assert projcount==768 and len(bs)==319 and sum(r['certificate_witnesses'] for r in nums)==319*69
capped=[r for r in nums if not r['exact']];assert all(r['L']>=69 and r['L']<=r['U'] for r in nums)
def rng(v):return [min(v),statistics.median(v),max(v)]
receipt={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'all_projection_arrow_interval_offset_checks':projcount,'inventory_by_cohort_arm_status':{'/'.join(k):v for k,v in sorted(by.items())},'transition':dict(collections.Counter(r['cohort']+('/AT_LEAST_to_EXACT' if r['exact'] else '/AT_LEAST_to_BOUNDED') for r in nums)),'verified_historical_witnesses':sum(r['certificate_witnesses'] for r in nums),'invalid_certificates':0,'contradictory_bounds':0,'new_exact':sum(r['exact'] for r in nums),'new_finite_upper_bounds':len(nums),'physical_cap_count':len(capped),'upper_methods':dict(collections.Counter(r['upper'] for r in nums)),'L_min_median_max':rng([r['L'] for r in nums]),'U_min_median_max':rng([r['U'] for r in nums]),'width_min_median_max_all':rng([r['U']-r['L'] for r in nums]),'ratio_min_median_max_all':rng([r['U']/r['L'] for r in nums]),'capped_rows':capped,'closure_decisions':{'PASS':319,'FAIL':0,'UNKNOWN':0},'seal':json.loads((g/'BOUND_SEAL.json').read_text())}
c.write(p/'CENSUS.json',receipt)
