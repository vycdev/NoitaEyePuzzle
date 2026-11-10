from ms1269_common import *
import csv, gzip, statistics

def ranges(rows):
    return {k:dict(min=min(r[k] for r in rows),median=statistics.median(r[k] for r in rows),max=max(r[k] for r in rows)) for k in rows[0]}
def save_csv(path,rows):
    with Path(path).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def run():
    clock('stage1_before');assert read(R/'STAGE0.json')['passed'];ct=eye();summaries=[]
    with gzip.open(G/'branch_censuses.jsonl.gz','wt') as bulk:
        for tag,c in contract().items():
            clock('stage1_layout_before',tag=tag);native=Native(c['original_windows'],c['background'])
            selected=census(c['full_closure_runs'],source_dsu(c['original_windows'],c['background'],c['best_edit_cells']))
            save_csv(R/f'SELECTED_{tag}.csv',selected)
            er=[]
            for r in c['unproven_literal_windows']:
                er.extend(census([dict(r,arrows=r['partial_map'])],source_dsu(c['original_windows'],c['background'],c['best_edit_cells'])))
            save_csv(R/f'EXPLICIT_{tag}.csv',er)
            indices=list(range(len(c['optimal_edit_sets']))) if tag=='S3' else sorted(random.Random(126900200).sample(range(len(c['optimal_edit_sets'])),200))
            rows=[];byrun=collections.defaultdict(list)
            for ii,index in enumerate(indices):
                edits=c['optimal_edit_sets'][index];maps=native.run(ct,edits);d=source_dsu(c['original_windows'],c['background'],edits)
                cr=census(maps,d);s=summary(cr);rows.append(s)
                bulk.write(json.dumps(dict(tag=tag,index=index,edits=edits,summary=s,runs=cr))+'\n')
                for r in cr:byrun[tuple(r[k] for k in ('i','s','j','t','n'))].append(r)
                if ii%100==99:clock('stage1_branch_checkpoint',tag=tag,completed=ii+1)
            compact=[]
            stats=('defined_arrows','fixed_points','nontrivial_closed_cycles','support_floor','rank_floor','cycle_length_floor','product_length','average_touch_floor')
            for geo,rr in sorted(byrun.items()):
                v=dict(zip(('i','s','j','t','n'),geo));v['present_branches']=len(rr)
                for k in stats:
                    x=[r[k] for r in rr];v[k+'_min']=min(x);v[k+'_median']=statistics.median(x);v[k+'_max']=max(x)
                compact.append(v)
            save_csv(G/f'PER_RUN_RANGES_{tag}.csv',compact)
            summaries.append(dict(tag=tag,selected_edits=c['best_edit_cells'],selected=summary(selected),branches=len(rows),indices=indices if tag=='U' else 'all940',enumeration=c['enumeration_status'],branch_statistic_ranges=ranges(rows),all_run_support_ranges=ranges([dict(support_floor=r['support_floor'],average_touch_floor=r['average_touch_floor']) for rr in byrun.values() for r in rr]),distinct_run_geometries=len(byrun)))
            dump('CENSUS',dict(layouts=summaries,complete=tag=='U'))
            clock('stage1_layout_complete',tag=tag,summary=summaries[-1]['branch_statistic_ranges'])
    clock('stage1_census_complete')
if __name__=='__main__':run()
