"""Stage 1 catalogue and immutable public mechanisms, before any packet draws."""
from common548 import *
import math
IDS=('WB1','WB4','PIPE2','PIPE4','PIPE6')
def prototype(id,A,N=83):
    pipeline=id.startswith('PIPE');d=int(id[4:] if pipeline else id[2:]);m=N//2
    assert A<=m
    S=[(i+1)%N for i in range(N)];actions=[]
    for a in range(A):
        T=list(range(N));x=a%m;y=(a+1)%m
        for rail in (0,1):T[2*x+rail],T[2*y+rail]=T[2*y+rail],T[2*x+rail]
        actions.append([S[i] for i in T])
    return dict(id=id,N=N,A=A,d=d,pipeline=pipeline,S=S,actions=actions,D=list(range(N)),read=[2*a for a in range(A)])
def main():
    clock('stage1_menu_before')
    ledger=(ROOT/'notes/IDEAS.md').read_text().splitlines()
    def citations(terms):return [dict(path='notes/IDEAS.md',line=i+1,excerpt=s) for i,s in enumerate(ledger) if any(t in s for t in terms)][:5]
    personas=['Typewriter carriage repairer','CPU instruction pipeline designer','Postal sorting-frame clerk','Photographic darkroom process timer']
    rows=[
      ('WB',0,False,['IM16-BD','IM13-PD'],'Emit D[2a]; afterwards D <- D S T_(oldest); d-letter FIFO, blank T=I. d=1,2,3,4,6.','A plain delayed-action extension; no new delay principle.','d'),
      ('SPLIT',0,True,['IM16-BD','IM23-LC8'],'Emit D[2a]; D <- D S A_a B_(oldest), where A_a swaps even sites 2a and 2(a+1 mod41), B_a swaps their odd partners; d=4.','Separately timed rail halves, rather than one delayed full tape.','4'),
      ('RATCHET',0,False,['IM23-AS8','IM16-SU'],'Emit D[2a]; D <- D S T_(sum(last4 letters+1) mod A); shift input into last4. Empty entries contribute0.','Additive context selector extension.','4'),
      ('PIPE_SUM',1,True,['IM21-LF4','IM16-BD'],'Emit D[2((a+sum(pending letters+1)) mod41)]; commit D <- D S T_(oldest); pending d-letter FIFO. d=2,4,6.','Joint write-behind and moving parity-rail reader; no last-output guard/repair.','d'),
      ('PIPE_ALT',1,True,['IM21-LF4','IM16-PR'],'Emit D[2((a+sum((-1)^j(q_j+1))) mod41)]; same delayed commits, d=4, oldest j=0, blanks contribute0.','Signed queue-reader convolution coupled to delayed commits.','4'),
      ('FORWARD',1,False,['IM13-PD','IM16-BD'],'Materialize F=D U_q0 ... U_q(d-1), emit F[2a], shift oldest into D and enqueue a; d=4, blank U=I.','Forwarding is algebraically ordinary immediate-action encoding; catalogue alias.','0'),
      ('DUE_TAG',2,True,['IM13-PD','IM16-BD'],'Emit D[2a]; advance S, then apply all due T jobs in increasing insertion order; a queues T_a with deadline t+1+(a mod3).','Letter-specific due times and deterministic out-of-order release.','3'),
      ('PAIR_STAMP',2,True,['IM13-PD','IM16-SU'],'Emit D[2a]; D <- D S T_((q0+2q1+3) mod A), q=(last2 input letters), initial(-1,-1), then shift a.','Two-letter delayed address, rather than delayed single action.','2'),
      ('SORT_WINDOW',2,True,['IM13-PD','IM23-LQ8'],'Emit D[2a]; D <- D S T_(median_lower(last4) mod A); blanks=-1 mapped to identity; shift a.','Persistent updates indexed by a rolling order statistic, rather than queue release.','4'),
      ('DARK_EXPOSURE',3,True,['IM16-SU','IM23-CW8'],'Emit D[2a]; D <- D S (T_q0 T_q1 T_q0^-1), q=last2, blank T=I; shift a.','Asymmetric two-stage delayed conjugate, rather than commutator of word products.','2'),
      ('DARK_DRY',3,False,['IM16-SU','IM14-EB'],'Emit D[2a]; if last3 inputs all equal, D <- D S T_a; otherwise D <- D S; shift a.','Finite-context activation gate extension.','3'),
      ('PIPE_ENDPOINT',3,True,['IM21-LF4','IM16-BD'],'Emit D[2((a+q_newest-q_oldest) mod41)]; commit oldest, d=4; blanks=-1 contribute0 to each endpoint via x+1.','Endpoint-difference reader plus delayed commit, distinct from a sum filter.','4'),
    ]
    menu=[]
    for id,p,new,prior,rule,why,settle in rows:
        menu.append(dict(id=id,persona=personas[p],new_scoped=new,nearest_prior=prior,citations=citations(prior),exact_rule=rule,parameters='N83, A27/30, public S(i)=i+1 mod83; T_a swaps rail addresses a and a+1 mod41 on both rails. No other free coefficients.',novelty_reason=why,key_bits=dict(mechanical_D=math.lgamma(84)/math.log(2),secret_actions=0,secret_initial_queue=0,deduced=0),covariance='Finite input context flushes after '+settle+' common symbols; subsequent identical readers and right updates keep E D^-1 fixed. FORWARD cancels pending right actions and is ordinary immediate-action covariance.',settling=settle,selected=id in ('WB','PIPE_SUM')))
    save('MENU.json',dict(count=len(menu),new_count=sum(r['new_scoped'] for r in menu),personas=personas,rows=menu,novelty_scope='Concrete repository timing/reader law, not worldwide novelty or a new abstract cipher family.',persona_audit='All named M1..30 notes and IDEAS inspected. Cable knitting, tape-loop music, bell-ringing, cache-coherence, optical delay lines and elevators were excluded as reused roles. Four roles here absent; one executor, no delegation.'))
    save('PROTOTYPES.json',dict(prototypes=[prototype(id,A) for id in IDS for A in (27,30)],public=True,namespace=548000000))
    save('DESIGN.json',dict(arms=list(IDS),pilot_base=548010000,main_base=548100000,source='Verbatim 511/523 TB3/A+BE3, level3; fresh source/key namespace548000000; one common reset per group.',power='K0 vs K0_NULL exact two-sided paired sign-flip p<=.05 on joint floors OR noncommutation. Separately every non-killed arm must have abs(mean early arm-K0 contrast)>full width of its exact group-bootstrap95% percentile interval; any failure stops all as UNPOWERED.',pilot_kills='Doubles first; then0/8 joints with K0>=2/8. No retuning.',corner='All six floors jointly AND45<=S2<=95 AND occ1_4<=6/144 AND occ5_8>=8/144.',verdict_order=['DOUBLES_KILL','FLOOR_KILL','NULL_REACHES','CANDIDATE','PARTIAL','NONE'],null_reach='At least one original joint; own null joints>=K0 joints AND (null median S2 in band OR null median rise leg). Conservative inherited partial-OR veto fixed before pilot.',candidate='corner count strictly greater than K0 and own null, joints>=K0.',partial='joints>=K0 and S2 median in band with rise leg missing; OR all six medians meet floors and S2 median in band and rise medians meet thresholds but no group corners.',weights={'CANDIDATE':'host+3, Heavy-2, next-largest other-1','PARTIAL':'host+1, Heavy-1','NONE':'Heavy+1, Unknown-1','NO_COVARIANT_ARM':'Heavy+1, Unknown-1','UNPOWERED':'none','FAILED_CONTROL':'none','NULL_REACHES':'none'},hosts={'WB1':'Letter-dependent','WB4':'Letter-dependent','PIPE2':'Context','PIPE4':'Context','PIPE6':'Context'},ranking='All five eligible frozen arms kept. Distance abs(E[S2]-66)/50 + max(0,early-6/144)/(6/144) + max(0,8/144-late)/(8/144). Exact finite-sum WB moments; fixed8192-fork/book PIPE surrogate forecast. Stable IDS ties.',interval='Exact empirical whole-group bootstrap over all8^8 ordered resamples via6435 count vectors, percentile2.5/97.5; full width upper-lower. Planning n=ceil(8*(width/abs(mean))^2), at least6 for exact two-sided signs. Conditional plug-in estimate, not guaranteed power.'))
    clock('stage1_menu_checkpoint')
if __name__=='__main__':main()
