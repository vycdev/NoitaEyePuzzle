from runtime903 import *
from observe901 import observe,cm

def run():
 clock('STAGE1A_BEFORE');t=time.monotonic();count=collections.Counter();n=collections.Counter();saved=collections.Counter();dif=[];total=0
 with(G/'cm_cross_rows.jsonl').open('w')as out:
  for stage in ['study','untouched']:
   p=ROOT/f'results/record_window_20261102/generated/{stage}_packets.jsonl'
   for line in p.open():
    q=json.loads(line);r=q['row'];cell=r['cell']
    if '_NULL'in cell or cell.startswith('REAL'):continue
    o=observe(q['S']);yes=cm(q['S'],o);name=stage+'/'+cell;n[name]+=1;count[name]+=yes;saved[name]+=r['CMm5'];total+=1
    if yes!=r['CMm5']:dif.append(dict(stage=stage,cell=cell,index=r['index'],new=yes,saved=r['CMm5']))
    out.write(canonical(dict(stage=stage,cell=cell,index=r['index'],CMm5=yes,saved=r['CMm5']))+'\n')
    if total%1024==0:clock('STAGE1A_PROGRESS',packets=total,differences=len(dif),seconds=time.monotonic()-t)
 old=json.loads((ROOT/'results/record_window_20261102/CONFIRM.json').read_text());cells={}
 for name in n:
  st,c=name.split('/');e=old[st]['groups'][c];cells[name]=dict(n=n[name],CMm5=count[name],saved_row_count=saved[name],CONFIRM=e['events']['CMm5'],exact=count[name]==saved[name]==e['events']['CMm5'])
 assert len(cells)==8
 inherited=json.loads((ROOT/'results/record_window_redteam_20261102/CROSS_OBSERVER.json').read_text())
 result=dict(scope_line=SCOPE,status='PASS'if all(v['exact']for v in cells.values())and not dif else'OBSERVER_BUG_REPORT_ONLY_CMm5',CMm5_report_only=True,earliest_counter='vendor/common770.py gates + core751 native map algebra + walk770 merged closures',new_packets=total,cells=cells,flag_differences=dif,inherited899=dict(packets=inherited['packets'],fields=inherited['fields_checked'],disagreements=inherited['disagreements'],source='results/record_window_redteam_20261102/CROSS_OBSERVER.json',sha256=sha(ROOT/'results/record_window_redteam_20261102/CROSS_OBSERVER.json'),stands_unchanged=True),machine_seconds=charge('stage1a',t))
 save('CROSS_OBSERVER.json',result);clock('STAGE1A_CHECKPOINT',status=result['status'],cells=len(cells),packets=total);print(canonical(cells),flush=True)
if __name__=='__main__':run()
