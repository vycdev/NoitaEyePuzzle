print('790_PROTOCOL_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from protocol790 import *
def main():
 clock('protocol_controls_before');checks=0
 # Independent exact rational boundary enumeration, both sides of strict alpha.
 for den in [100,200,400,800,1200]:
  for d in range(129):
   k=boundary(d,den)
   accepted=[w for w in range(d+1)if Fraction(sum(math.comb(d,j)for j in range(w,d+1)),1<<d)<Fraction(1,den)]
   assert k==min(accepted,default=d+1)
   if k<=d:assert conditional(d,'1:1',den,0)==float(Fraction(sum(math.comb(d,j)for j in range(k,d+1)),1<<d))
   checks+=1
 # Finite mixture vs direct trinomial enumeration at tiny N, with minimum0.
 for n in [1,4,8,16]:
  for q in [Fraction(1,10),Fraction(1,2)]:
   for sh,p in [('2:1',Fraction(2,3)),('1:1',Fraction(1,2))]:
    total=Fraction(0)
    for w in range(n+1):
     for l in range(n-w+1):
      if w<boundary(w+l,100):continue
      total+=Fraction(math.factorial(n),math.factorial(w)*math.factorial(l)*math.factorial(n-w-l))*(q*p)**w*(q*(1-p))**l*(1-q)**(n-w-l)
    actual=power(n,float(q),sh,100,0);assert actual['power_lower']<=float(total)<=actual['power_upper'];checks+=1
 goodnull=[dict(null_hits=0,discordances=20,passes=True)]*6;goodep=[dict(endpoint=e,discordances=100,passes=True)for e in ['CM5F','CM5F','CMm5','CMm5']]
 labels={}
 cases=[('FAILED_CONTROL',False,False,False,goodnull,goodep),('INPUT_INCOMPLETE',True,False,False,goodnull,goodep),('SOURCE_LAW_FAILURE',True,True,False,goodnull,goodep),('NULL_REACHES',True,True,True,[dict(null_hits=1,discordances=0,passes=False)],goodep),('NULL_EVENT_INSUFFICIENT',True,True,True,[dict(null_hits=0,discordances=0,passes=False)],goodep),('NULL_UNRESOLVED',True,True,True,[dict(null_hits=0,discordances=20,passes=False)],goodep),('RETENTION_EVENT_INSUFFICIENT',True,True,True,goodnull,[dict(endpoint='CM5F',discordances=0,passes=False)]),('BOTH_CARDS_RETAIN_MORE_UNDER_FROZEN_PRIORS',True,True,True,goodnull,goodep)]
 for expected,*args in cases:actual=first_match(*args);assert actual==expected;labels[expected]=actual
 for expected,old,new in [('OLD_ENDPOINT_ONLY',True,False),('MERGED_ENDPOINT_ONLY',False,True),('RETENTION_UNRESOLVED',False,False)]:
  ep=[dict(endpoint=e,discordances=100,passes=old if e=='CM5F'else new)for e in ['CM5F','CM5F','CMm5','CMm5']];assert first_match(True,True,True,goodnull,ep)==expected;labels[expected]=expected
 save('PROTOCOL_CONTROLS.json',dict(status='PASS',exact_count_checks=checks,labels=labels,fresh_packets_generated=0,source_key_scheduler_imports=0,readiness='No fresh execution; fixtures only'))
 clock('protocol_controls_checkpoint',exact_count_checks=checks,labels=len(labels))
if __name__=='__main__':main()
