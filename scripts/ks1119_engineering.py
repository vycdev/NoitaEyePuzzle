"""Exposed-input engineering benchmark only; never supplies gate credit."""
from ks1119_controls import *
def main():
    clock('stage1_engineering_before');old=read(ROOT/'results/kshare_1116_20261106/PILOT_OUTPUT_SEAL1116.json');rows=[]
    for i,row in enumerate(r for r in old['rows']if r['result']['status']=='CAPPED'):
        inp=ROOT/row['result']['input']['path'];out=G/'engineering'/inp.with_suffix('.json').name;out.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run([str(G/'kshare2'),str(inp),str(out)],check=True,timeout=150);new=read(out);oldr=row['result'];ratio=(oldr['seconds']/oldr['nodes'])/(new['seconds']/new['nodes'])
        rows.append(dict(kind=row['kind'],case=row['case'],uid=row['uid'],old=oldr,new=compact(new),output=pin(out),speedup_per_visited_node=ratio))
        write(G/'engineering/progress.json',rows);print('ENGINEERING',i+1,row['kind'],row['case'],row['uid'],new['status'],new['nodes'],round(ratio,3),new['learned_nogoods'],new['nogood_hits'],flush=True)
    assert len(rows)==48
    ratios=sorted(r['speedup_per_visited_node']for r in rows)
    write(R/'ENGINEERING1119.json',dict(status='DIAGNOSTIC_ONLY_NO_GATE_CREDIT',calls=rows,formerly_capped=48,now_complete=sum(r['new']['status']!='CAPPED'for r in rows),speedup_per_node=dict(min=min(ratios),median=(ratios[23]+ratios[24])/2,max=max(ratios)),total_new_nodes=sum(r['new']['nodes']for r in rows),nogoods=sum(r['new']['learned_nogoods']for r in rows),nogood_hits=sum(r['new']['nogood_hits']for r in rows),same_seconds_cap=30,same_node_cap=1000000,Eye_reads=0))
    with (ROOT/'notes/KSHARE2_20261106.md').open('a')as f:f.write('\nStage 1 controls pass: 12 exhaustive key sets and learning-off node counts, 12 exact windows, 16 inherited completed key sets, four supplied-key plants and four independently proved faults. Engineering48 benchmark is exposed and earns no gate credit.\n')
    clock('stage1_complete',now_complete=sum(r['new']['status']!='CAPPED'for r in rows),median_speedup=(ratios[23]+ratios[24])/2)
    checkpoint('stage1 trailed propagation learned-conflict controls and48call engineering benchmark')
if __name__=='__main__':main()
