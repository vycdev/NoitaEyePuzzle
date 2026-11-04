"""Historical positive certificates and three distinct injected puzzle faults."""
import sys
sys.dont_write_bytecode = True
import copy
from tq1011_certificate import *
from tq1011_packet import parse_input,witnesses

OLD = ROOT/'results/joint_bound_1008_20261104'

def main():
    clock('stage1_certificate_controls_before')
    rows,full = [],[]
    cases = [(27,'PILOT_e2',1,''),(27,'LAD_A27_L188_e1',0,''),
             (27,'LAD_A27_L188_e1',0,'_report300'),
             (27,'LAD_A27_L188_e1',2,'_report300'),
             (30,'LAD_A30_L188_e1',0,''),(30,'LAD_A30_L188_e1',0,'_report300')]
    for A,tag,i,suffix in cases:
        name = f'{tag}_p{i}{suffix}'
        d = parse_input(OLD/'generated/inputs'/(name+'.in'))
        ans = read(OLD/f'generated/answers/{tag}_{i}.json')
        hs = witnesses(OLD/'generated/outputs'/(name+'.jsonl'))
        selected = certificate(hs[0],ans,d['ct'],A)
        assert selected['status'] == 'CERTIFIED_LEADING' and passes(selected)
        n = 0
        for h in hs:
            c = certificate(h,ans,d['ct'],A)
            assert c['certified'] and passes(c),(name,c)
            full.append(dict(call=name,certificate=c));n += 1
        rows.append(dict(call=name,selected=selected,all_witnesses_certified=n))
    # Replay all constructive first-letter variants in the three original
    # physical-control cases, with no language or solver assumptions.
    variants = []
    for A,tag,i,suffix in [cases[0],cases[1],cases[3]]:
        ans = read(OLD/f'generated/answers/{tag}_{i}.json')
        ct = encrypt(MODEL,ans['w'],ans['q'],ans['text'],A)
        rs,_,moves = physical_key(MODEL,ans['w'],ans['q'],A)
        a = ans['text'][0][0]
        for beta in range(A):
            if moves[beta][rs[beta]] != moves[a][rs[a]]:continue
            built,_ = construct(ans,beta,A)
            c = certificate(built,ans,ct,A)
            assert c['certified'] and passes(c)
            variants.append(dict(call=tag+str(i),beta=beta,status=c['status']))
    A,tag,i,_ = cases[1]
    ans = read(OLD/f'generated/answers/{tag}_{i}.json')
    ct = encrypt(MODEL,ans['w'],ans['q'],ans['text'],A)
    good = witnesses(OLD/'generated/outputs'/f'{tag}_p{i}.jsonl')[0]
    fault1 = copy.deepcopy(good)
    fault1['text'][0][1] = (fault1['text'][0][1]+1)%A
    c1 = certificate(fault1,ans,ct,A)
    assert not c1['certified'] and any(r[1] != 0 for r in c1['residual'])
    # A legal initial-deck permutation with a later ciphertext change.
    fault2 = copy.deepcopy(ans)
    y = ct[0][1]
    z = next(t for t in range(83) if t != y and t != ct[0][0])
    fault2['q'][y],fault2['q'][z] = fault2['q'][z],fault2['q'][y]
    changed = encrypt(MODEL,fault2['w'],fault2['q'],fault2['text'],A)
    assert changed[0][0] == ct[0][0] and changed[0][1] != ct[0][1]
    c2 = certificate(fault2,ans,ct,A)
    assert not c2['certified'] and not c2['selected_reencrypts']
    # Strong negative: two legal keys really do re-encrypt nine reset bodies,
    # but only one body changes at a non-leading letter. This is outside the
    # declared leading class and must remain UNCERTIFIED.
    planted = dict(w=[1,0,0,0],q=list(range(83)),text=[[1] for _ in range(8)]+[[1,2]])
    rs,h,moves = physical_key(MODEL,planted['w'],planted['q'],A)
    after = [moves[1][p] for p in h]
    sigma = list(range(83));sigma[rs[2]],sigma[rs[3]] = rs[3],rs[2]
    inverse_move = [moves[1].index(p) for p in range(83)]
    _,chart,_ = physical_key(MODEL,planted['w'],list(range(83)),A)
    q = [chart.index(inverse_move[sigma[p]]) for p in after]
    fault3 = dict(w=planted['w'][:],q=q,text=[[1] for _ in range(8)]+[[1,3]])
    ct3 = encrypt(MODEL,planted['w'],planted['q'],planted['text'],A)
    c3 = certificate(fault3,planted,ct3,A)
    assert c3['selected_reencrypts'] and c3['planted_reencrypts'] and len(c3['residual']) == 1 and not c3['certified']
    faults = [dict(name=n,certificate=c) for n,c in zip(
        ['NONLEADING_TEXT_FAULT','LATER_CIPHERTEXT_DECK_FAULT','LEGAL_ONE_BODY_ALTERNATIVE'],[c1,c2,c3])]
    write(G/'HISTORICAL_CERTIFICATES1011.json',full)
    write(G/'CERTIFICATE_FAULT_PACKETS1011.json',[
        dict(selected=fault1,planted=ans,ct=ct,A=A,certificate=c1),
        dict(selected=fault2,planted=ans,ct=ct,A=A,certificate=c2),
        dict(selected=fault3,planted=planted,ct=ct3,A=A,certificate=c3)])
    write(R/'CERTIFICATE_CONTROLS1011.json',dict(status='PASS',
          historical_selected_alternatives=len(rows),historical_witnesses=len(full),
          historical=rows,constructed_variants=len(variants),variants=variants,
          injected_faults_rejected=3,faults=faults,quotient_adopted=False,
          checker_sha256=sha(ROOT/'scripts/tq1011_certificate.py'),
          bulk_sha256=sha(G/'HISTORICAL_CERTIFICATES1011.json'),historical_grades_unchanged=True))
    clock('stage1_certificate_controls_checkpoint',alternatives=len(rows),witnesses=len(full),
          variants=len(variants),faults_rejected=3)

if __name__ == '__main__':main()
