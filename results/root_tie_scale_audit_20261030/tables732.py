from run732 import *

def tables():
 saved={}
 for n in (9,7):
  rows=[r for r in read('SAVED_ROWS.json')['rows'] if r['N']==n]
  saved[str(n)]=dict(categories=dict(collections.Counter(r['category'] for r in rows)),truth_top=sum(r['truth_top'] is True for r in rows),forecast=forecast(sum(r['gate_safe'] for r in rows),len(rows)),widths=dict(collections.Counter(str(r['tie_width']) for r in rows)))
 assert canonical(saved)==canonical(read('STAGE1.json')['summary'])
 prose=[]
 if (ROOT/'PROSE_ROWS.json').exists():
  raw=read('PROSE_ROWS.json')['rows']
  for lang in ('en','fi'):
   for k in (1,2,3):
    rs=[r for r in raw if r['language']==lang and r['k']==k and r['n']]
    prose.append(dict(language=lang,k=k,books=len(rs),**{field:statistics.mean(r[field] for r in rs) if rs else None for field in ('one_clock_max_mean','two_clocks_joint_max_mean','two_clocks_first_token_marginal_max_mean')}))
  assert canonical(prose)==canonical(read('STAGE5_PROSE.json')['pooled'])
 out=dict(saved=saved,pilot={},main={},wide={},prose=prose,policy_forecasts=read('SAVED_POLICY_FORECASTS.json')['rows'],N83=read('THEORY.json')['N83'],wide_details={})
 for key,file in [('pilot','PILOT_ROWS.json'),('main','MAIN_ROWS.json'),('wide','WIDE_ROWS.json')]:
  if not (ROOT/file).exists():continue
  rows=read(file)['rows'];cells=sorted({(r['N'],r['A'],r['k'],r['arm']) for r in rows})
  for n,a,k,arm in cells:
   rs=[r for r in rows if (r['N'],r['A'],r['k'],r['arm'])==(n,a,k,arm)];cell=f'N{n}_A{a}_k{k}_{arm}'
   out[key][cell]=summarize(rs)
   if key=='wide':
    sizes=[r['catalogue_classes'] for r in rs if r['complete']]
    total_blocks=math.comb(n-1,a-1)*math.factorial(n)
    out['wide_details'][cell]=dict(catalogue_sizes=sizes,tied_packets=sum((r['tie_width'] or 0)>1 for r in rs),max_source_attempts=max(r['source_attempts'] for r in rs),full_reader_shuffle_blocks=total_blocks,block_completion=[r['stats']['blocks']/total_blocks for r in rs],partial_checks=sum(r['stats']['partial_checks'] for r in rs),native_seconds=sum(r['stats']['seconds'] for r in rs))
 out['rivals']=[]
 for file in ['PILOT_ROWS.json','MAIN_ROWS.json','WIDE_ROWS.json']:
  if (ROOT/file).exists():
   for r in read(file)['rows']:
    for v in r['rivals']:
     p=parameters(r['N'],r['A'],r['k'],r['arm']);op=openings(p)
     out['rivals'].append(dict(id=r['id'],N=r['N'],A=r['A'],k=r['k'],arm=r['arm'],stage=r['stage'],**v,shared_group=sum(t<op[b] for b,t in v['cells']),unshared_group=sum(t>=op[b] for b,t in v['cells']),all_nine_shared=sum(t<min(p['prefix']) for b,t in v['cells']),witness=f'generated/packets/{r["id"]}.catalogue.json class{v["index"]}'))
 return out

def md(v):
 lines=['| stage | cell | attempted | complete | gate-safe | CP95% | truth top | widths | rivals | beyond-root packets | seconds |','| --- | --- | ---: | ---: | ---: | --- | ---: | --- | ---: | ---: | ---: |']
 for stage in ('pilot','main','wide'):
  for cell,r in v[stage].items():
   ci=r['interval95'];lines.append(f'| {stage} | {cell} | {r["attempted"]} | {r["complete"]} | {r["safe"]} | {ci["lower"]:.8%}–{ci["upper"]:.8%} | {r["truth_top"]} | {canonical(r["widths"])} | {r["rivals"]} | {r["beyond_root_packets"]} | {r["runtime"]:.3f} |')
 lines+=['','Every A-top rival follows. Coordinates are zero-based. A shared-group cell is strictly before the body’s maximum pairwise LCP; the fork clock itself is unshared. Common-to-all-nine uses the minimum pairwise LCP. These exact labels are derived from serialized cells and supersede the more loosely named diagnostic fields in raw metric rows.','', '| packet | stage | N/A/k/arm | differences | messages | clocks | shared group / unshared / all-nine | witness |','| --- | --- | --- | ---: | --- | --- | --- | --- |']
 for r in v['rivals']:lines.append(f'| {r["id"]} | {r["stage"]} | {r["N"]}/{r["A"]}/{r["k"]}/{r["arm"]} | {r["differing_characters"]} | {r["messages"]} | {r["clocks"]} | {r["shared_group"]}/{r["unshared_group"]}/{r["all_nine_shared"]} | {r["witness"]} |')
 lines+=['','| language | order | books | one-clock max posterior | two-clock joint max posterior | two-clock first-token marginal max |','| --- | ---: | ---: | ---: | ---: | ---: |']
 for r in v['prose']:
  vals=[r[k] for k in ('one_clock_max_mean','two_clocks_joint_max_mean','two_clocks_first_token_marginal_max_mean')];formatted=['unmeasured' if x is None else f'{x:.10f}' for x in vals];lines.append(f'| {r["language"]} | {r["k"]} | {r["books"]} | '+' | '.join(formatted)+' |')
 return '\n'.join(lines)+'\n'

def build():
 clock('table_build_before');v=tables();save('TABLES.json',v);(ROOT/'TABLES.md').write_text(md(v));empty=ROOT/'generated/table_rebuild_empty';assert not empty.exists();empty.mkdir()
 # A second fresh subprocess reads only serialized receipt rows.
 result=subprocess.run([sys.executable,'-B',str(ROOT/'tables732.py'),'rebuild',str(empty)],capture_output=True,text=True,check=True)
 assert canonical(json.loads((empty/'TABLES.json').read_text()))==canonical(v);assert (empty/'TABLES.md').read_bytes()==(ROOT/'TABLES.md').read_bytes()
 save('TABLE_REBUILD.json',dict(status='PASS',empty_directory=str(empty.relative_to(ROOT)),canonical_json_equal=True,markdown_bytes_equal=True,table_sha256=digest(ROOT/'TABLES.json'),markdown_sha256=digest(ROOT/'TABLES.md'),checkpoint=clock('table_rebuild_complete')))

if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='rebuild':
  v=tables();p=Path(sys.argv[2]);(p/'TABLES.json').write_text(json.dumps(v,sort_keys=True,indent=2)+'\n');(p/'TABLES.md').write_text(md(v))
 else:build()
