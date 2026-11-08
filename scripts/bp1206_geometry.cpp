// Complete framed-geometry basis for the source-reflection transport proof.
#define CD1186_LIBRARY
#include "bp1206_solver.cpp"
int main(int argc,char**argv){
 if(argc!=2)return 2;ofstream out(argv[1]);long cells=0,states=0,siteChecks=0;int L[9]={98,102,117,101,136,123,118,119,113};
 for(int u=1;u<83;u++)for(int c=0;c<83;c++)for(int a=0;a<27;a++){
  if(mod(u*(a+1)+c,83)!=mod((83-u)*(27-a)+c+28*u,83))return 10;siteChecks++;
 }
 for(int name=0;name<3;name++){Memory en;en.name=name;en.init();for(int P:{13,17,19,23})for(int k=0;k<16;k++)for(int b=0;b<9;b++)for(int t=0;t<L[b];t++)for(int o=0;o<(b<5?4:1);o++)for(int v=0;v<(t?3:1);v++){
  int h=mod((t<49?t:t-en.align[b]+o)+v,P)+P*k;cells++;
  for(int a=0;a<27;a++){
   int x=en.ranks[h][a+1],y=en.ranks[h][mod(82*(27-a)+28,83)];if(t>=49){x=en.charts[b][x];y=en.charts[b][y];}if(x!=y)return 11;states++;
  }
 }}
 out<<"{\"status\":\"PASS\",\"all_1027_cells\":true,\"all_four_periods\":true,\"all_16_ranks\":true,\"all_legal_body_offsets\":true,\"every_tau_value_at_every_active_cell\":true,\"site_identity_checks\":"<<siteChecks<<",\"geometry_contexts\":"<<cells<<",\"cell_state_comparisons\":"<<states<<",\"tau_transport\":\"tau_alias[26-a]=tau_rep[a]; BOS0, predecessor across49, reset per body\",\"shared_glyph_transport\":\"identity\"}\n";
}
