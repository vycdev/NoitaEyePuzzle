"""Price a complete hidden-map puzzle-text census before any recovery gate."""
from kt1110_synthetic import *
from ortools.sat.python import cp_model

def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def exact_solver():
    ns=dict(globals());ns['literal_encode']=encrypt;ns['inverse']=decode
    defs(ROOT/'scripts/kc1106_solver.py',{'solve'},ns)
    return ns['solve']
def main():
    clock('stage4_before');sweep=read(R/'SWEEP1110.json');opens=read(G/'sweep/OPEN_checks.json');eligible=[r for r in opens if r['powered']]
    # Result-independent within the already permitted eligible set: catalogue order.
    eligible=sorted(eligible,key=lambda r:r['uid'])[:2]
    write(R/'DECODER_PRICE_FREEZE1110.json',dict(before_any_decoder_plant=True,eligible_members=[dict(uid=r['uid'],model=r['model']) for r in eligible],selection='Ascending frozen catalogue uid among EyeOPENmembers with>=3/4strictEye-parent-nulldeaths; atmost2. No text or language score selection.',price_source='Fresh synthetic1110400000+ plants with naming and all27hentries hidden; source is exposed development data, not owner-gate evidence.',seeds=[1110400000+i for i in range(len(eligible))],cap_seconds=60,complete_census_required=True,census_implementation=pin(ROOT/'scripts/kc1106_solver.py'),adapter=pin(Path(__file__)),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),rule='Only a COMPLETE nonempty legal plaintext census may reach frozenSELECTOR1076. UNKNOWN/STORAGE_CAP are price walls and never ranked. Fresh4caseowner gate must still pass before any Eye decoding.',Eye_decode_permission=False))
    checkpoint('stage4 freeze hidden-map census price before fresh development plants')
    if not eligible:
        write(R/'GATE1110.json',dict(status='NOT_APPLICABLE_NO_EYE_OPEN_POWERED_MEMBER',eligible=0,gates=0,Eye_decode_sweeps=0,readable_text=False,owner_gate_credit=0))
        clock('stage4_complete',eligible=0,gates=0,sweeps=0);checkpoint('stage4 conditional gate and decode branch closed with no eligible member');return
    solver=exact_solver();prices=[]
    for i,r in enumerate(eligible):
        M=copy.deepcopy(r['model']);x=synthetic(M,1110400000+i);p=G/f'decoder_price/plant{i}.json';write(p,x)
        M['actions']=actions(M)
        fixed=[a%2 for a in range(27)] if M['arm']=='P' else None
        # P is public parity by definition; U has every map entry hidden.
        out,call=solver(M,x['ciphertext'],f'decoder_price_{i}',cap=60,fixed_h=fixed,enumerate_text=True,limit=65536)
        price=dict(member_uid=r['uid'],arm=M['arm'],input=pin(p),call=call,complete=out['status']=='COMPLETE',classes=len(out['witnesses']),selector_invoked=False)
        if price['complete']:assert price['classes']>0,'A legal physical synthetic plant must have a nonempty exact census'
        prices.append(price);clock('stage4_decoder_price',member=r['uid'],status=out['status'],classes=len(out['witnesses']))
    write(R/'DECODER_PRICE1110.json',dict(rows=prices,cap_seconds=60,gate_credit=0,Eye_decode_calls=0))
    passed=[v for v in prices if v['complete']]
    if not all(v['complete'] for v in prices):
        write(R/'REQUEST_DRAFT_1110_READY.json',dict(status='READY_DRAFT_ONLY_NOT_SUBMITTED',queue='lane3',task='Complete hidden-map legal plaintext census for the specified EyeOPENandnull-powered sparse public-action members, then unchangedSELECTOR1076 and a freshmember-hidden4caseowner gate. No Eye recovery permission from this draft.',members=[dict(uid=r['uid'],model=r['model']) for r in eligible],price=pin(R/'DECODER_PRICE1110.json'),required_gate='Atleast3/4freshfrozencases:>=98%characters, certifyeveryremainingdifferencebyexactreencryptionunderlegalkeys; everybodyreencrypts exactly; uniqueplaintextrequires exact; strictnullsreadable-free. Seal alloutputs before revealing answers.',no_submission=True))
        write(R/'GATE1110.json',dict(status='REQUEST_DRAFT_1110_READY' if not passed else 'CENSUS_PRICE_PASS_FRESH_GATE_REQUIRED',complete_members=passed,reason='Complete hidden-map census exceeds frozen60scallbudget for at least one member; unfinished censuses cannot be ranked bySELECTOR1076. Any completed member still requires its fresh gate.',gates=0,Eye_decode_sweeps=0,readable_text=False,owner_gate_credit=0))
    else:
        write(R/'GATE1110.json',dict(status='CENSUS_PRICE_PASS_FRESH_GATE_REQUIRED',complete_members=passed,gates=0,Eye_decode_sweeps=0,owner_gate_credit=0))
    clock('stage4_price_complete',complete=sum(v['complete'] for v in prices),members=len(prices));checkpoint('stage4 census price and conditional owner gate disposition')
if __name__=='__main__':main()
