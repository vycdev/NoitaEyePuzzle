import itertools
from followup_audit import select_nonmenu,closure,digest

def main():
 d=(0,1,2);options=[tuple(itertools.permutations(range(3)))];base=[options[0][0]]
 menu={(d,(0,)),(d,(1,))};samples,available,draws=select_nonmenu(3,d,[],options,base,menu,6,246000000)
 assert available==4 and len(samples)==4 and len(set(samples))==4 and not set(samples)&menu
 samples2,_,_=select_nonmenu(3,d,[],options,base,menu,6,246000000);assert samples==samples2
 exhausted={(d,(i,)) for i in range(6)};samples,available,draws=select_nonmenu(3,d,[],options,base,exhausted,6,246000000)
 assert samples==[] and available==0 and draws==0
 assert closure((0,),[(1,2,0)])=={0,1,2} and closure((0,),[(0,1,2)])=={0}
 assert digest([[0,1],[2]])==digest(((0,1),(2,)))
 print('PASS: deterministic distinct non-menu sampling, exhausted class, closure and digest fixtures')
if __name__=='__main__':main()
