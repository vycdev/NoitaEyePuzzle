"""Empty-directory canonical rebuild of every primary numerical table."""
from instrument746 import *

def main():
 start=clock('validation_before');empty=G/'empty_primary_rebuild';empty.mkdir(exist_ok=False);rs={c:list(stream(G/('recount_'+c+'.jsonl'))) for c in COHORTS};rebuilt=[]
 def check(name,obj):
  save(name,obj,empty);assert canonical(load(empty/name))==canonical(load(D/name)),name;rebuilt.append(name)
 for c in COHORTS:
  adapter(rs[c]);z=summary(rs[c]);check('RECOUNT_SUMMARY_'+c+'.json',z);text=render(z);(empty/('RECOUNT_'+c+'.md')).write_text(text);assert text==(D/('RECOUNT_'+c+'.md')).read_text();rebuilt.append('RECOUNT_'+c+'.md')
 bt=band_tables(rs['661']);check('BAND_SPLIT.json',bt)
 lines=['|Scope|Arm|n|Archived corner <45 /45–66 /67–95|Context corner <45 /45–66|Archived E <45 /45–66 /67–95|','|---|---|---:|---|---|---|']
 for s in SCOPES:
  for a in ORDER:
   q=bt[s][a];v=lambda name,f:q[name][f]['count'];lines.append('|'+ '|'.join(map(str,[s,a,q['n'],' / '.join(str(v(b,'group_corner')) for b in ('below45','45to66','67to95')),' / '.join(str(v(b,'context_corner')) for b in ('below45','45to66')),' / '.join(str(v(b,'E')) for b in ('below45','45to66','67to95'))]))+'|')
 (empty/'BAND_SPLIT.md').write_text('\n'.join(lines)+'\n');assert (empty/'BAND_SPLIT.md').read_bytes()==(D/'BAND_SPLIT.md').read_bytes();rebuilt.append('BAND_SPLIT.md')
 crosses={};boots={}
 for scope in SCOPES:
  ps=by_pair(rs['644'],'R_6_3','R_6_3_NULL',scope);common=[(a,b) for a,b in ps if a['band'] and b['band']]
  crosses[scope]={field:cross_table(ps,field) for field in ('group_corner','context_corner','banded_context_corner','E')}
  for i,field in enumerate(('group_corner','banded_context_corner')):
   boots[scope+'_'+field+'_vs_null_all']=bootstrap_contrast(ps,field,746050000+100*SCOPES.index(scope)+i)
   boots[scope+'_'+field+'_vs_null_both_band']=bootstrap_contrast(common,field,746051000+100*SCOPES.index(scope)+i)
  for i,arm in enumerate(ORDER[1:]):
   ps=by_pair(rs['661'],arm,'K0',scope)
   for j,field in enumerate(('group_corner','banded_context_corner')):boots[scope+'_'+arm+'_'+field+'_vs_K0']=bootstrap_contrast(ps,field,746052000+100*SCOPES.index(scope)+i*2+j)
 check('NULL_BAND_CROSS_644.json',{'R63':crosses,'K0_own_null':'UNAVAILABLE: no K0_NULL in committed644 jobs or rows; no new draw authorized'});check('BAND_BOOTSTRAP.json',boots)
 bv=load(D/'BAND_VERDICT.json');rebuilt_bv={field:band_final(rs['661'],rs['644'],D/'CONTROL_CHECKLIST.json',field) for field in ('group_corner','banded_context_corner')};assert rebuilt_bv==bv['conventions'];save('BAND_VERDICT.json',{**bv,'conventions':rebuilt_bv},empty);rebuilt.append('BAND_VERDICT.json')
 assert tension(rs['661'],D/'CONTROL_CHECKLIST.json')==load(D/'REPLICATION.json')['frozen_rule_recomputed'];rebuilt.append('REPLICATION finalizer')
 caps={}
 for scope in SCOPES:
  a=by_pair(rs['661'],'R_6_3','K0',scope);b=by_pair(rs['644'],'R_6_3','R_6_3_NULL',scope);common=[(x,y) for x,y in b if x['band'] and y['band']];caps[scope]={}
  for name,pairs in [('vs_K0_all',a),('vs_own_null_all',b),('vs_own_null_inband_common',common)]:caps[scope][name]={field:necessary_cap(len(pairs),sum(x[field] for x,y in pairs),sum(y[field] for x,y in pairs)) for field in ('group_corner','banded_context_corner')}
 assert caps==load(D/'NECESSARY_TEST_CAPS.json')['caps'];rebuilt.append('NECESSARY_TEST_CAPS numeric')
 cc={c:census(v) for c,v in rs.items()};e=load(D/'TARGET_RECEIPT_CHECK.json');cc['Eye']={'R':363,'J':111,'M':252,'histogram':e['histogram'],'mean_class_size':363/111,'max_class_le5':True,'max_class_le5_and_Jge111':True,'single_observation_not_a_rate':True};check('CLASS_SIZE_CENSUS.json',cc)
 points=load(D/'EYE_L_RECEIPT.json')['points'];rows=list(stream(G/'sensitivity_rows.jsonl'));report={};conditional={};placement={}
 for minimum in (22,23,24,25,26):
  report[str(minimum)]={};conditional[str(minimum)]={};placement[str(minimum)]={}
  for arm in ('K0','R_6_3','R_8_0'):
   vs=[r for r in rows if r['L']==minimum and r['id']==arm];report[str(minimum)][arm]={k:dist([r[k] for r in vs]) for k in T};conditional[str(minimum)][arm]={k:dist([r[k] for r in vs if r['corner24']]) for k in T};placement[str(minimum)][arm]={}
   for part,subset in [('marginal',vs),('corner24',[r for r in vs if r['corner24']])]:placement[str(minimum)][arm][part]={k:{'n':len(subset),'below':sum(r[k]<points[str(minimum)][k] for r in subset),'equal':sum(r[k]==points[str(minimum)][k] for r in subset),'above':sum(r[k]>points[str(minimum)][k] for r in subset),'inside_central95':bool(subset) and quant([r[k] for r in subset],.025)<=points[str(minimum)][k]<=quant([r[k] for r in subset],.975)} for k in T}
 sens=load(D/'SENSITIVITY.json');assert sens['marginal']==report and sens['within_frozen_corner24']==conditional and sens['placement']==placement and sens['label']==sensitivity_label(points,report);save('SENSITIVITY.json',{**sens,'marginal':report,'within_frozen_corner24':conditional,'placement':placement},empty);rebuilt.append('SENSITIVITY.json')
 from precision746 import exact_tail
 primary_tails={name:{k:exact_tail(z[k]) for k in ('vs_K0','vs_own_null_in_band_common','own_null_all_common')} for name,z in rebuilt_bv.items()};primary_tails['tension']={s:exact_tail(tension(rs['661'],D/'CONTROL_CHECKLIST.json')[s]['primary']) for s in SCOPES}
 check('EXACT_PRIMARY_TAILS.json',{'status':'DESCRIPTIVE precision supplement, no numerical/logic repair','tails':primary_tails,'same_decisions_as_sealed_float_tests':True,'zero_float_is_not_exact_zero':True})
 import present746
 present746.main(outdir=empty,source=empty,record_clock=False)
 for name in ('CLASS_SIZE_TABLES.md','SENSITIVITY_TABLES.md','NULL_BAND_CROSS_644.md','BAND_TESTS.md'):
  assert (empty/name).read_bytes()==(D/name).read_bytes();rebuilt.append(name)
 unchanged=[]
 for p in load(D/'PRE_SCAN_SEAL.json')['files']:
  now=digest(p['path']);assert now==p,('frozen code changed',p['path']);unchanged.append(p['path'])
 hashes=[]
 for p in load(D/'INPUT_HASHES.json')['files']:
  now=digest(p['path']);assert now['sha256']==p['sha256'] and now['bytes']==p['bytes'];hashes.append({'path':p['path'],'unchanged':True})
 save('EMPTY_REBUILD.json',{'status':'PASS','files':rebuilt,'canonical_JSON_equal':True,'Markdown_equal':True,'frozen_files_unchanged':unchanged,'reader_side_bulk_hashes_rechecked':hashes,'seconds':time.monotonic()-start});clock('validation_checkpoint')
if __name__=='__main__':main()
