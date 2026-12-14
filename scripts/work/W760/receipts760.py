"""Compact W760 receipts from the logs in generated/ (no witness anywhere)."""
import hashlib
import json
from collections import Counter
from pathlib import Path

G=Path('generated');O=Path('results/work/W760');O.mkdir(parents=True,exist_ok=True)

def lf_hash(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b'\r\n',b'\n')).hexdigest()

def main():
    split=json.loads(Path('results/work/W745/split.json').read_text())
    orig=json.loads(Path('results/work/W745_orig/split.json').read_text())
    rebuild=json.loads(Path('results/work/W745/rebuild.json').read_text())
    check=dict(rebuild_totals=rebuild['totals'],rebuild_cpu_wall_s=rebuild['cpu'],
               split=split['split'],remaining_intervals=split['remaining_intervals'],max_width=split['max_width'],
               prior_wall_s=split['prior_cpu'],
               lf_normalised_hashes={n:lf_hash('generated/work_W745/'+n) for n in ['order','phases']},
               w745_hashes=orig['hashes'])
    assert check['lf_normalised_hashes']==orig['hashes']
    assert split['split']=={'G':51036,'?':43955,'S':391} and rebuild['totals']==[1192,2943537,198,95382,0,0]
    (O/'rebuild.json').write_text(json.dumps(check,indent=2)+'\n')

    ctrl={}
    for name in ['tiny_w745order','tiny_copyfirst','plants_w745order','plants_copyfirst']:
        lines=(G/('test760_'+name+'.log')).read_text().splitlines()
        head=[l.split() for l in lines if l.startswith('tiny cases') or l.startswith('plant i')]
        rows=[l.split() for l in lines if l.startswith('tiny ') and not l.startswith('tiny cases') or l.startswith('plant ') and not l.startswith('plant i')]
        cols=head[0][1:] if head else []
        ctrl[name]=[dict(zip(cols,r[1:])) for r in rows]
        if 'plants' in name:
            ctrl[name+'_short_pass']=[l for l in lines if l.startswith('short_pass')][0].split()[1]
    ctrl['status_codes']={'0':'impossible','1':'exists (verified by forward replay incl. copies)','2':'split cap 200,000','3':'time cap (30 s full / 120 s short)'}
    ctrl['python_copy_replay']='8 plants, 8,352 events replayed with copy equalities; 8/8 shifted (wrong) copy declarations refused'
    (O/'controls.json').write_text(json.dumps(ctrl,indent=1)+'\n')

    d=json.loads((G/'decide760_rows.json').read_text())
    log=(G/'decide760.log').read_text().splitlines()
    rows=d['rows']
    cols='tier,block,lo_tick,hi_tick,status,splits,node_splits,restarts,discarded_splits,peak_depth,projections,count_updates,copy_revisions,copy_shrinks,proof_leaves,physical_audits,copy_prunes,w745_propagation_alone_rejects,elapsed_s'
    with (O/'intervals.csv').open('w',newline='\n') as f:
        print(cols,file=f)
        for r in rows: print(*r,sep=',',file=f)
    starts=Counter();plain=Counter();leaves=0;audits=0
    for r in rows:
        n=int(r[3])-int(r[2])+1
        starts['tier%s_%s'%(r[0],r[4])]+=n
        if r[4]=='no': plain['tier%s_rejected_also_without_copies'%r[0]]+=n*(r[17]=='1')
        leaves+=int(r[14]);audits+=int(r[15])
    refusal=[l for l in log if l.startswith('refusal')][0].split()
    end=[l for l in log if l.startswith('end')][0].split()
    info=dict(order='W745 witness interval (block 24, phase 338790) first, then W745 order; Tier 2 then Tier 1 per interval',
              intervals_visited=int(end[1]),elapsed_wall_s=float(end[2]),starts=starts,
              rejected_starts_also_rejected_by_w745_propagation_without_copies=plain,
              proof_leaves=leaves,physical_interval_audits=audits,
              checker_refusal_tests=dict(tests=int(refusal[1]),refused_without_copies=int(refusal[2])),
              prior=dict(shared_history_starts=95382,prior_exclusions=51427,unresolved=43955,intervals=1062),
              verified=d['verified'])
    (O/'decision.json').write_text(json.dumps(info,indent=2)+'\n')

    diag={}
    for name in ['diag_a','diag_b','diag_c','diag_d','forced']:
        p=G/(name+'.log')
        if p.exists(): diag[name]=p.read_text().splitlines()
    diag['tiers']={'3':'E4/E5 all three runs, no E1/W1','4':'E4/E5 c25..27 only','5':'E4/E5 c29..31 only',
                   '6':'E4/E5 c38..40 only','7':'E1/W1 c29..32 only','8':'E1/W1 c37..49 only','9':'false copy E4/W4 c38..40','10':'false copy W4/E5 c38..40','11':'false copy E1/E2 c37..49','12':'false copy W1/E2 c37..49'}
    diag['note']='Post hoc, after the Eye decision; root propagation only (no search); rejections replayed by the physical checker. Not part of the fixed verdict.'
    (O/'diag.json').write_text(json.dumps(diag,indent=1)+'\n')

if __name__=='__main__':
    main()
