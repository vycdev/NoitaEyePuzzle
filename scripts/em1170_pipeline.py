"""Timed EM proposals, chronological exact certification, output sealing."""
from em1170_cert import *
def run(spec,cap,tag):
 start=time.monotonic();ip=G/f'inputs/{tag}.em.json';write(ip,spec);mon=child('scripts/em1170_hmm.py',[ip,tag],min(cap-10,240 if 'supplied_naming' in spec else 400),tag+'_EM')
 pp=G/f'outputs/{tag}.proposal.json';certs=[]
 if mon['reason']=='EXIT' and pp.exists():
  proposal=read(pp);candidates=sorted(proposal['candidates'],key=lambda x:(-x['log_likelihood'],x['restart']));o=dict(status='CAPPED',reason='NoCertifiedProposal')
  for i,cand in enumerate(candidates):
   remain=cap-(time.monotonic()-start)-2
   if remain<1:break
   sp={k:v for k,v in spec.items() if k in ('ciphertext','model','supplied_naming','crib','n','A')};sp['proposal']=cand
   # All candidate branch orders receive equal remaining shares. Hints are
   # soft; every search still retains the complete legal key set.
   co,raw,cm=exact_call(sp,remain/(len(candidates)-i),tag+'_cert'+str(i));certs.append(dict(restart=cand['restart'],result=co,monitor=cm))
   if co['status']=='SAT':o=co;break
   if co['status']=='UNSAT':o=co;break
 else:
  proposal={};o=dict(status='CAPPED',reason=mon['reason'])
 out=dict(result=o,proposal=pin(pp) if pp.exists() else None,certifications=certs,seconds=time.monotonic()-start,EM_monitor=mon)
 op=G/f'outputs/{tag}.output.json';write(op,out);seal=dict(input=pin(ip),output=pin(op),proposal=pin(pp) if pp.exists() else None,utc=dt.datetime.now(dt.timezone.utc).isoformat(),sealed_before_grading=True);write(G/f'outputs/{tag}.seal.json',seal)
 return out,seal
def correct(o,truth):
 if o['result']['status']!='SAT':return None
 return sum(a==b for a,b in zip(sum(o['result']['plaintext'],[]),sum(truth['plaintext'],[])))
def diagnostics(out,truth):
 if not out.get('proposal'):return dict(status='NO_COMPLETED_EM_PROPOSAL')
 p=read(ROOT/out['proposal']['path']);traces=p['trace'];final=[x for x in traces if x['iteration']==max(t['iteration'] for t in traces)];true=p['true_log_likelihood'];best=max(x['log_likelihood'] for x in final)
 return dict(true_log_likelihood=true,EM_optimum_log_likelihood=best,EM_optimum_definition='Best final restart at40iterations; not a certified local or global optimum.',true_outscored_EM_optimum=true>best if true is not None else None,final_restarts=final,per_iteration_trace=p['trace'],raw_selected_correct=sum(a==b for a,b in zip(sum(p['selected']['plaintext'],[]),sum(truth['plaintext'],[]))),proposal_not_a_certified_decode=True)
