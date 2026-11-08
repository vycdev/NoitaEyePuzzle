// Exact tau/period separation, using the48 post-BOS pre-chart cells.
#define CD1186_LIBRARY
#include "bp1206_solver.cpp"
int main(int argc,char**argv){
 if(argc!=3)return 2;int name=stoi(argv[1]);Memory en;en.name=name;en.init();ofstream out(argv[2]);vector<Bits>sites;
 for(int u=1;u<83;u++)for(int e=1;e<82;e++)if(gcd(e,82)==1)for(int c=0;c<83;c++){Bits s=0;for(int a=0;a<27;a++)s|=Bits(1)<<((u*en.powers[e][a]+c)%83);sites.push_back(s);}
 long checks=0;int failures=0,minDifferent=83;
 for(int P:{13,17,19,23})for(int k=0;k<16;k++){
  Bits difference[3]{};int z=0;
  for(int v=0;v<3;v++)for(int w=v+1;w<3;w++){
   for(int x=0;x<83;x++)if(en.ranks[P*k+v][x]!=en.ranks[P*k+w][x])difference[z]|=Bits(1)<<x;
   minDifferent=min(minDifferent,pop(difference[z]));z++;
  }
  for(Bits s:sites)for(Bits d:difference){checks++;if(!(s&d))failures++;}
 }
 int graphChecks=0;
 for(int P:{13,17,19,23})for(int Q:{13,17,19,23})if(P<Q){
  vector<int>parent(48);iota(parent.begin(),parent.end(),0);function<int(int)>root=[&](int x){return parent[x]==x?x:parent[x]=root(parent[x]);};
  for(int d:{P,Q})for(int x=0;x+d<48;x++)parent[root(x)]=root(x+d);
  for(int x=0;x<48;x++)if(root(x)!=root(0))return 12;graphChecks++;
 }
 out<<"{\"status\":\""<<(failures?"FAIL":"PASS")<<"\",\"base_id\":"<<name<<",\"raw_outer_tuples\":17423360,\"ordered_phase_pair_checks\":"<<checks<<",\"failures\":"<<failures<<",\"minimum_differing_sites_of83\":"<<minDifferent<<",\"period_pair_graphs\":"<<graphChecks<<",\"graph_positions\":48,\"all_graphs_connected\":true,\"no_Eye_inputs\":true}\n";
 return failures?13:0;
}
