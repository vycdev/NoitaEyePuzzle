#define main unused_puzzle_main
#include "pc1166_solver.cpp"
#undef main
#include <cassert>
int main(){
 n=5;A=3;long long checks=0;
 for(int d0=1;d0<32;d0++)for(int d1=1;d1<32;d1++)for(int d2=1;d2<32;d2++){
  int ds[3]={d0,d1,d2};U want[3]={0,0,0};
  for(int x=0;x<5;x++)for(int y=0;y<5;y++)for(int z=0;z<5;z++)
   if(x!=y&&x!=z&&y!=z&&(d0&(1<<x))&&(d1&(1<<y))&&(d2&(1<<z))){want[0]|=bit(x);want[1]|=bit(y);want[2]|=bit(z);}
  State s;s.B={U(d0),U(d1),U(d2)};bool changed=false;bool ok=matching(s,changed);
  if(ok!=(want[0]!=0))return 1;
  if(ok)for(int a=0;a<3;a++)if(s.B[a]!=want[a])return 2;
  checks++;
 }
 State s;s.B={U(3),U(3),U(3)};bool changed=false;
 bool production=matching(s,changed);
 auto matching_disabled=[](State&,bool&){return true;};
 State mutant;mutant.B={U(3),U(3),U(3)};bool disabled=matching_disabled(mutant,changed);
 assert(!production&&disabled);
 cout<<"{\"status\":\"PASS\",\"domain_triples\":"<<checks<<",\"Hall_deficit_domains\":[[0,1],[0,1],[0,1]],\"production_partial_domain_verdict\":\"REJECTED\",\"matching_disabled_partial_domain_verdict\":\"ACCEPTED\",\"full_decoder_mutant\":\"Noninjective SAT fault retained separately in CONTROLS1166\"}"<<endl;
 return 0;
}
