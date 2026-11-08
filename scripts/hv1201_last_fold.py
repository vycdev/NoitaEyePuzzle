"""Drain a late origin handoff and refresh required ledger checks/receipts."""
from hv1201_harness import *
if __name__=='__main__':
 clock('stage6_late_origin_handoff');ledger=ROOT/'notes/IDEAS.md';rows=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_bytes();old=pin(p);present=raw in ledger.read_bytes()
  if not present:
   with ledger.open('ab')as f:f.write(b'\n\n'+raw)
  rows.append(dict(source=old,already_present=present,byte_exact=True));p.unlink()
 write(R/'LEDGER_LATE_FOLD1201.json',dict(rows=rows,origin_revision=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()))
 rp=ROOT/'README.md';s=rp.read_text();s=s.replace('at1800seconds','at 1,800 seconds').replace('a fresh4/4exact recovery gate with4UNSATnulls','a fresh 4/4 exact recovery gate with four UNSAT nulls').replace('in315.31seconds','in 315.31 seconds').replace('CARRY(1/2)and A30(0/2)pilots','CARRY (1/2) and A30 (0/2) pilots').replace('at1–5','at 1–5').replace('The1199baseline','The 1199 baseline').replace('orderE1,W1,E2,W2,E3,W3,E4,W4,E5','order E1,W1,E2,W2,E3,W3,E4,W4,E5');rp.write_text(s)
 for cmd,cap,tag,native in [(['scripts/build_research_map.py'],60,'late_fold_map_build',False),([shutil.which('node'),'tests/test_research_map.cjs'],120,'late_fold_map_test',True)]:
  m=child(cmd,cap,tag,native=native);assert m['reason']=='EXIT',m
 previous=read(R/'RESOURCES1201.json');children=[json.loads(l)for l in(R/'CHILDREN1201.jsonl').read_text().splitlines()];assert all(v['reaped']for v in children);res=previous|dict(children=len(children),reasons=dict(collections.Counter(v['reason']for v in children)),peak_RSS_bytes=max(v['peak_rss_bytes']for v in children),awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),unused_seconds=remaining());write(R/'RESOURCES1201.json',res)
 np=ROOT/'notes/HOSTVAR_20261108.md';note=np.read_text().replace(f"**{previous['children']} monitored children**",f"**{res['children']} monitored children**").replace(str(previous['reasons']),str(res['reasons']));note=re.sub(r'Final evidence checkpoint used \*\*[0-9.]+ seconds\*\*, leaving \*\*[0-9.]+ seconds\*\*',f"Final evidence checkpoint used **{res['awake_seconds']:.3f} seconds**, leaving **{res['unused_seconds']:.3f} seconds**",note);np.write_text(note)
 review=read(R/'FINAL_REVIEW1201.json');review['resources']=pin(R/'RESOURCES1201.json');review['late_handoff_fold']=pin(R/'LEDGER_LATE_FOLD1201.json');write(R/'FINAL_REVIEW1201.json',review)
 manifest=read(R/'GENERATED_MANIFEST1201.json');manifest['files']=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.gitignore'];write(R/'GENERATED_MANIFEST1201.json',manifest)
 subprocess.run(['git','add','data/research-map.json','research-map.html'],check=True);clock('stage6_late_fold_complete');checkpoint('fold late origin handoff byte-exact and revalidate ledger map artifact budget')
 print('HEAD',subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip());print('UNUSED',remaining())
