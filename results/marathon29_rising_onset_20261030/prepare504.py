"""Freeze the full menu, theory, selection and decision rules before predictions."""
from common504 import *
import math

ROWS=[
('PN41','Change-ringing method conductor',True,'deck','Twelve alternating adjacent matchings per rail; layer t omits rung j when floor(j/2) mod3 equals base-3 digit t mod3 of a. Second rail uses inverse.','IM12-W2 / IM12-B3','Prior W2 is a maximal paired escapement; B3 is a layered sorting corridor. Addressed ternary omitted-place notation over twelve matching layers is absent from the reviewed menu.'),
('JUG3','Siteswap juggling choreographer',True,'deck','P=(0..40), Q=(24..40); T_a=P^(11*(a mod3)) Q^floor(a/3), inverse on second rail.','IM12-T4 / IM26-SL','Unequal-pile cut plus a short return cycle with mixed-radix letter address; prior local reversals and interleaved complement cycles have neither this product nor these unequal piles.'),
('BRAID','Siteswap juggling choreographer',True,'deck','P=(0..20), Q=(20..40); T_a=P^(a+1) Q^((a+1)^2), inverse on second rail.','IM12-O5 / IM26-SF','Two return-height cycles overlap at exactly one berth and have coupled linear/quadratic winding. Prior regular block actions and disjoint counterrotating complements do not have this one-berth overlap.'),
('THROAT','Hourglass throat calibrator',True,'deck','P=(0..30), Q=(0..36); T_a=P^(a+1) Q^(a+1) P^(-a-1) Q^(-a-1), inverse on second rail.','IM14-EB / IM12-T4','Nested-throat commutator has a moving interior boundary and no reset or overflow. EB is a proposed serial repair cascade; local reversal commutators use involutions rather than nested long cycles.'),
('WARD40','Combination-lock fence designer',False,'deck','On 5x8 rail cells do x+=((a+1)y^2+a) mod5, y+=((a+3)x^2+a) mod8, x+=((a+5)y+a^2) mod5; fix site40; inverse second rail.','IM12-O2','Conservative extension of the proposed rectangular mode shears; no novelty credit for a concrete three-shear specialization.'),
('HUNT41','Change-ringing method conductor',False,'deck','P follows 0,2,...,40,39,37,...,1; T_a=P^(a+1), inverse on second rail.','IM26-SL / pure_rotation','A conjugated rail cycle; conservative extension, not a new abstract mechanism.'),
('CREASE','Rigid origami crease sequencer',True,'deck','Three addressed modular reflection folds. At t=0,1,2 use interval [floor(41t/7),41-floor(41(2-t)/7)); hinge=base3digit_t(a)*floor(width/3) mod width; compose all three, inverse second rail.','IM12-T4 / IM12-O1','Addressed reflections on three unequal overlapping intervals differ from independent fixed-segment reversal polarities and xor butterfly switches. Fold interval boundaries and ternary moving hinges are fixed before scoring.'),
('COR30','Hourglass throat calibrator',False,'deck','T_a rotates the first30 rail sites by a and fixes11 per rail, inverse on second rail.','step490 COR38 / IM26-BG','Width and orientation extension of the published corridor; no new-principle credit.'),
('D41','Siteswap juggling choreographer',False,'register','State g=(x,p) in dihedral D41, g*h=(x+(-1)^p*y,p xor q). Emit D[g*(a,0)], update g<-g*(a,1). Labels82 fixed/unused.','IM12-O5 / IM28-SUM83','Regular nonabelian register specialization; prior regular-block proposal already covers the general idea.'),
('Q80','Belt-trick rotation demonstrator',True,'register','State g=(quaternion q in Q8, c in Z10); reader r_a=(a mod8,2 floor(a/8)); update u_a=((a mod4)+4*(floor(a/4) mod2),1+2 floor(a/8)); emit D[g*r_a], g<-g*u_a. Labels80..82 unused.','IM12-O5 / U2_3x5','Q8 central signs and a parity-toggling Z10 screw form a distinct 80-state regular prior, not the prior 42-point regular bundle or commuting 3x5 odometer. Structural geometry novelty only; group actions are established.'),
('ADD83','Hourglass throat calibrator',False,'register','s_a=1+((a+1)^3 mod82); x<-x+s_a mod83; emit D[x] after increment.','IM28-SUM83','Exact sum-register extension with fixed cubic step table; no novelty credit.'),
('AFF83','Combination-lock fence designer',False,'register','Emit D[u*a+v]; alpha_a=2^(a+1) mod83; beta_a is first (a+1)^3+j mod83 outside {a-alpha_a*b:b<A}; (u,v)<-(u alpha_a,v+u beta_a).','IM28-AFF83','Exact affine-register extension with deterministic coupled coefficient table; no novelty credit.'),
]

def main():
    clock('stage1_menu_theory_start',3600)
    ledger=ROOT/'notes/IDEAS.md';lines=ledger.read_text().splitlines()
    research=ROOT/'data/research-map.json';m=json.loads(research.read_text())
    note_paths=sorted((ROOT/'notes').glob('*MARATHON*.md'))
    prior=[]
    for p in note_paths:
        if p.name=='MARATHON29_RISING_ONSET_20261030.md':continue
        text=p.read_text()
        prior.append(dict(pin=pin(p),persona_lines=[s[:1600] for s in text.splitlines() if 'persona' in s.lower() or 'perspective' in s.lower()]))
    rows=[]
    for rank,(name,persona,new,kind,rule,near,reason) in enumerate(ROWS):
        needles=[s.strip().replace(' /','') for s in near.split('/')]
        citations=[dict(line=i+1,excerpt=s) for i,s in enumerate(lines) if any(n.lower() in s.lower() for n in needles)]
        rows.append(dict(id=name,rank=rank+1,persona=persona,new_scoped=new,kind=kind,exact_rule=rule,
                         nearest_prior=near,novelty_reason=reason,citations=citations[:6],
                         parameters='N83; A27/30; readers2a and U_a=S T_a, S(i)=i+1 mod83, unless register formula explicitly replaces these. Zero initial register state. Public actions frozen; fresh output-label D only.',
                         key_bits=math.lgamma(84)/math.log(2),action_secret_bits=0,
                         key_scope='log2(83!) freely keyed output lookup; all action/register coefficients public and fixed. Initial register identity, so no additional state bits. Equality statistics identify zero D bits. Register unreachable labels create further gauge redundancy.',
                         covariance='Right-action covariance theorem in THEORY.md; non-deck registers use faithful group/affine left multiplication represented by fixed output relabelling.'))
    assert len(rows)>=10 and sum(x['new_scoped'] for x in rows)>=len(rows)/2
    assert len({x['persona'] for x in rows})>=4 and sum(x['kind']=='register' for x in rows)>=2
    save('MENU.json',dict(rows=rows,novelty_scope='Exact topology/transition prior relative to local IDEAS and research map; not new broad families or worldwide invention. Unbuilt prior proposals are charged as prior art.',
                         deck_lift='Each rail has41 sites. Embed first rail in even0..80, second in odd1..81; fix82, then apply S. All deck readers2a land on odd sites after an update, proving no doubles.',
                         toy_scaling='N7/8/9, A2, rail length floor((N-1)/2); same formulas with m in place41, cycle lengths m-10/m-4 clamped3/4; WARD uses2 by floor(m/2); COR width min30,m. Toy control may be degenerate and does not replace N83 validation.',
                         selection='Exact order-0 predictions, equal book within language then equal language. early<=.05 AND late>=1.5*early, injective and universal no-double. At most4 ranked by ratio then menu order, reserving a qualifying register slot.',
                         personas_are_one_executor=True))
    save('NOVELTY.json',dict(ledger_pin=pin(ledger),map_pin=pin(research),prior_reports=prior,
                           related_map_nodes=[dict(id=n.get('id'),title=n.get('title'),rule=n.get('rule')) for n in m.get('nodes',[]) if any(s in str(n).lower() for s in ('marathon12','marathon26','marathon28','rising-hazard','finite-memory','affine-coordinate'))],
                           current_rows=rows,scoped_new=6,total=12,
                           excluded_personas='Mechanical-watch escapement designer (M12), railway interlocking (M8B), loom timing tuner (M26), and other named M1–28 roles are not reused as the four required novel perspectives.'))
    save('PROTOCOL.json',dict(start_utc=START.isoformat(),stage_budgets_seconds=[3600,2700,2400],total_seconds=14400,delivery_reserve_seconds=1200,
       namespace=504000000,workers=1,source='Canonical worker462 NAT; TB3,m16,level3,c=.015673386,EDIT_NAMESPACE271000000; unchanged read-only factory; schedule identical471 first-available4EN4FI rule using new IDs.',
       predicted_source='Natural K histogram and exact pinned-book order0 probabilities; independent K/letters, unequal pair conditional iid; no claim of natural prose.',
       pilot=dict(groups=8,power='95% whole-group bootstrap interval of mean D_positive-mean D_K0 must exclude0; 20000 resamples; independent arm draws, paired group identities retained where applicable; bootstrap namespace504000900.',kill='Any doubles, then S2 median outside inclusive [59,100], the471 empirical8group reference band.'),
       main=dict(groups=32,null='461/478 protected-block matched null,2048 feasible swap proposals, unchanged law',
                 corner='FULL group count lag1..4 <=6 AND lag5..8 >=8 AND S2 in[45,95]; denominator144 per4lag bin',
                 statistic='D=occ5..8-occ1..4; group is unit, 20000 whole-group bootstrap resamples; FULL primary and omission secondary.',
                 omission='drop E1 and W1 bodies: omit body indices0 and1 and all their dyads; 21 pairs/84 opportunities per4lag bin. Separate drop dyad0,1 reported as sensitivity.',
                 floors=[18,13,4,69,119,25],floor_rule='All six, zero triangle conflicts, UNKNOWN fails. Compare fresh original32-group rates against fresh K0.',
                 precedence=['DOUBLES_KILL','FLOOR_KILL if original joint rate below K0','NULL_REACHES if matched null corner rate >= original (including zero ties, as task directs)','NONE if no within-S2-band group mean-D95 interval above0','PARTIAL if rising but S2 or floors fail','CANDIDATE if original corner rate > K0 and own null with floors>=K0'],
                 ambiguity_resolution='PARTIAL records a rising failure descriptively; kill-first labels retain precedence. A tied K0 corner rate cannot be CANDIDATE and is NONE.'),
       weights={'CANDIDATE':'host+3,Heavy-2,others-1','PARTIAL':'host+1','NONE':'Heavy+1,Letter-dependent-1','RISING_UNREACHABLE_IN_MENU':'Heavy+1,Letter-dependent-1','UNPOWERED':'none','FAILED_CONTROL':'none','NULL_REACHES':'none'},
       actual_input='Only prompt-published occupancy counts; no Eye body or hash, no fitting or recovery attempt.',
       frozen_files=[pin(OUT/x) for x in ('machines504.py','predict504.py','common504.py','THEORY.md')]))
    save('STAGE1_MENU_CHECKPOINT.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),menu_pin=pin(OUT/'MENU.json'),protocol_pin=pin(OUT/'PROTOCOL.json'),theory_pin=pin(OUT/'THEORY.md')))
    clock('stage1_menu_theory_checkpoint',3600)

if __name__=='__main__':main()
