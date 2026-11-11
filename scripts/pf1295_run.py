"""PHASEFIT puzzle-law compatibility, with a frozen synthetic separation gate."""
from pf1295_common import *
import shutil

OLD=ROOT/'results/phasepos_1293_20261111'
IX=[FEATURES.index(x) for x in ('w48:fourier28','w24:mod3','w48:mod3')]
ARMS=list(itertools.product(('en','fi'),('P','T')))
LAYOUTS=['regular','random','cluster']
WIDTHS=[0,3,5,8,12,20]
ADVANCES=['one','constant','none']
GRID=[dict(layout=r,width=w,advance=c) for r,w,c in itertools.product(LAYOUTS,WIDTHS,ADVANCES)]
def label(c):return f'{c["layout"]}_W{c["width"]}_{c["advance"]}'
def disposition(c):
    r,w,a=c['layout'],c['width'],c['advance']
    if w==0 and a=='none':return 'infeasible: identity full actions cannot be universally no-double'
    if w==0 and r=='cluster' and a=='one':return 'infeasible: consecutive reader bank intersects its shift by1'
    if r=='random' and a=='constant':return 'alias: random_W%d_one (site multiplication by inverse advance)'%w
    if a=='none' and r!='regular':return 'alias: regular_W%d_none (site conjugation; support laws exchangeable)'%w
    return 'run'

def guard(stage):
    clock(stage);free=shutil.disk_usage(ROOT).free
    assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return free

def rank(ref,x):
    """Full conformal Mahalanobis rank, including query in symmetric covariance."""
    z=np.vstack((ref,x));z=z-z.mean(axis=0);cov=z.T@z/(len(z)-1)
    cov=.95*cov+.05*np.diag(np.diag(cov))
    inv=np.linalg.pinv(cov,hermitian=True)
    d=np.einsum('ni,ij,nj->n',z,inv,z)
    p=float(np.sum(d>=d[-1]-1e-10)/len(d))
    return dict(p=p,accept=p>.05,distance=float(d[-1]),rank=int(round(p*len(d))),denominator=len(d))

def freeze():
    guard('freeze_before_scores_and_eye_replay')
    assert not (R/'PROTOCOL.json').exists()
    dump('START',dict(start_utc=START.isoformat(),limit_seconds=10800,free_bytes=shutil.disk_usage(ROOT).free,max_workers=1,max_processes=2,initial_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()))
    dump('PROTOCOL',dict(features=[FEATURES[i] for i in IX],grid=[dict(**c,label=label(c),status=disposition(c)) for c in GRID],
        pilot_reference_count=40,pilot_heldout_count=40,full_reference_count=200,
        pilot_targets=['regular_W3_one','random_W8_one'],
        pilot_gate='Each EN/FI x P/T arm and each target: accept >=36/40 own heldouts and reject >=20/40 opposite-target heldouts. Stop as too weak if any fails. Forty fresh reference plants in every feasible nonalias grid cell; independent40 heldouts per target. No tuning or target Eye comparison on failure.',
        rank='For each query append to reference. Compute mean and sample covariance symmetrically on n+1 points; shrink covariance 5% to its own diagonal. Squared Mahalanobis distance with symmetric pseudoinverse. Upper rank count distances>=query-1e-10 divided by n+1. Accept p>.05. This is the central95% region by outward depth; ties conservative. No Gaussian tail. n40 pilot and n200 main.',
        seeds='1295000000000 + arm*100000000 + stage*10000000 + grid_index*10000 + plant_index; stages1 pilot ref,2 target heldout,3 main ref,4 C0nd ref. Key seed adds10^13. Book alternates by plant_index%2.',
        sources=pin(OLD/'SOURCES.json'),geometry=pin(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json'),opening_nodes=len(CELLS),
        source_arms='Reuse1293 public books, A27, P independent prose suffixes / T q=.75 then same selected1279 S3 projection.',
        law='Common reset random-named83-card deck. Emit at reader r_a; pull update U_a(r)=T_a(r)+c mod83. Width3 denotes EXACT1293 L1249 endpoint prior: uniform even rank0/2 (identity,3cycle,two swaps), actually support0/3/4. W5/8/12/20 uniform support-s derangements. Nonzero advance retains pinned T0 identity; none necessarily releases this pin and samples all27 rows. All rows satisfy U_a(R) excludes r_a.',
        readers='Regular r_a=3a; cluster r_a=a; random uniform ordered27-subset. With nonzero advance and pinned T0 condition (r0-c) not in R as1293. For zero disturbance require R and R+c disjoint. Draw nonzero c uniformly1..82 before readers and jointly reject incompatible bank/c; fixed banks induce the conditional c distribution. None uses no identity-row reader condition.',
        equivalences='Random readers: any nonzero advance maps to1 by site multiplication, preserving endpoint/support priors and conditioning. None: all reader layouts conjugate under arbitrary site permutations because endpoint priors are conjugacy invariant and no coordinate advance exists. Zero-disturbance cluster advance1 impossible; constant advances27..56 are feasible. Random zero-disturbance readers sampled exactly by uniform circular gaps>=2 (uniform weak compositions of29 into27 parts), uniform circular root, random ordering.',
        controls='Stage0 rebuild all144 frozen Eye statistics from public glyph positions once and compare1293 receipt, plus3 pinned roundtrips and83/83 advance-only positions. Stage2 uses saved three-vector only after powered pilot and fresh main references, with C0nd n200 perarm. No key fitting/decoder or gate credit. All-depth mod7 noted only; no new test.',
        recommendation='Report accepted cells separately in all4arms. Conservative compatible set is union (any arm accepts); robust set intersection(all4). Current regularW3one excluded by this diagnostic only if all4 reject. Least departure: single-axis changes first; layouts random then cluster, widths5,8,12,20, advanceconstant thennone; no decoder authorization.',
        code_pins=[pin(ROOT/'scripts/pf1295_common.py'),pin(Path(__file__))]))
    guard('freeze_complete')

if __name__=='__main__':freeze()
