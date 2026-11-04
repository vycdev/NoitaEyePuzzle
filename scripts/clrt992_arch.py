"""True-keyword-only synthetic probe; no new Eye run is authorized here."""
from clrt992_common import *

def main():
    checkpoint('stage4_before_architecture_probe')
    freeze=read(R/'ARCH_FREEZE992.json');assert freeze['labels_frozen_before_1x_data']
    outputs=[]
    for cap in [60,300]:
        for i in range(4):
            checkpoint('stage4_before_case',plant=i,cap=cap)
            # Only the true four-symbol keyword is supplied. No q or plaintext
            # from the evaluator can reach this serialized solver input.
            answer=read(S981/f'answers/ladder2_{i}.json')
            packet=historical(S981/f'inputs/ladder2_{i}_plant.in')
            packet.update(domains=[[x] for x in answer['w']],cap=cap)
            name=f's4_p{i}_c{cap}'
            w,s=solve(name,**packet)
            outputs.append(dict(plant=i,cap=cap,witnesses=w,summary=s))
            print(name,s,flush=True)
    write(R/'ARCH_OUTPUT_SEAL992.json',dict(rows=[dict(name=x['summary']['name'],sha256=x['summary']['output_sha256']) for x in outputs]))
    grades=[]
    for x in outputs:
        i=x['plant'];answer=read(S981/f'answers/ladder2_{i}.json')
        truth=answer['source']['plaintext'];c=read(S981/f'inputs/ladder2_{i}.json')['ciphertext']
        matches=[]
        for w in x['witnesses']:
            text=decode(c,w['keyword'],w['q'])
            matches.append(text==truth and w['q']==answer['q'] and w['keyword']==answer['w'])
        if x['summary']['status'] in ['EXHAUSTIVE','EMPTY'] and not any(matches):
            write(R/'FAILED_CONTROL992.json',dict(stage=4,plant=i,cap=x['cap'],reason='Exhausted planted true-keyword subtree omitted the planted legal key'))
            raise AssertionError('FAILED_CONTROL: planted key omitted by exhaustive census')
        grades.append(dict(plant=i,cap=x['cap'],status=x['summary']['status'],exact_truth_found=any(matches),subtree_exhausted=x['summary']['status'] in ['EXHAUSTIVE','EMPTY'],keys=len(matches),seconds=x['summary']['wall_seconds'],nodes=x['summary']['nodes']))
    cuts=sum(any(x['plant']==i and x['subtree_exhausted'] and x['exact_truth_found'] for x in grades) for i in range(4))
    label='ARCH_CUTS_1X' if cuts>=3 else 'ARCH_PARTIAL' if cuts else 'ARCH_SAME_WALL'
    write(R/'ARCH_RESULT992.json',dict(label=label,cuts=cuts,grades=grades,conditional_next_required=label=='ARCH_CUTS_1X'))
    if label=='ARCH_CUTS_1X':
        # The requested conditional follow-up is synthetic only, no Eye access.
        negative=[]
        for i in range(4):
            for kind in ['wrong','null']:
                p=S981/f'inputs/ladder2_{i}_{kind}.in'
                w,s=replay_old(f's4_control{i}_{kind}',p,cap=60)
                negative.append(s)
                assert not w and s['status']=='EMPTY','FAILED_CONTROL 1x wrong/null'
        rate=max(x['wall_seconds'] for x in negative)
        true_rate=max(x['seconds'] for x in grades if x['cap']==300)
        # A draft is a conservative request for a future frozen fresh ladder,
        # not a new source draw, owner gate, or actual-input authorization.
        leading_menu=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json')
        write(R/'REQUEST_DRAFT_992.json',dict(status='UNSUBMITTED',architecture=label,
              proposed_order=['fresh synthetic1x ladder','980openings-only menu owner gate','944natural-menu owner gate'],
              source_freshness='New books/normalized hashes must be inventoried and frozen before any draws; none generated here',
              true_call_price_seconds=true_rate+rate,wrong_call_price_seconds=rate,
              fresh_ladder_price_seconds=4*(true_rate+rate)+12*rate,
              openings_only_gate_rule='Four fresh plants, true entry plus full proposed wrong menu and two certified nulls per plant; >=3of4 exact or98%with proved equivalence, all negative calls exhaustive empty; seal before answers',
              menu980_index_sha256=sha(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json'),
              price_formula='For K menu entries:4*(true_call_price+(K-1)*wrong_call_price)+8*K*wrong_call_price; price980 first,944 second after fresh inventory',
              no_eye_call=True,negative_calls=negative))
    checkpoint('stage4_complete',label=label,cuts=cuts)

if __name__=='__main__':main()
