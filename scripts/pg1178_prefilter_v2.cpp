// Stronger sound puzzle propagation: a phase candidate must admit an injective
// assignment of all of its glyph domains. This is a necessary condition only;
// no candidate is assumed or branched on and no complete key is selected.
#define main np1174_inherited_main
#define propagate np1174_base_propagate
#include "np1174_native.cpp"
#undef propagate
#undef main
long long conditional_checks=0,conditional_failures=0;
bool phase_matching(const Phase& ph,int r,const vector<U>& dom){
 vector<U> ds(ph.m);vector<int> order(ph.m),owner(N,-1);
 for(int j=0;j<ph.m;j++){
  ds[j]=dom[ph.glyph[j]]&ph.support[size_t(r)*ph.m+j];if(!ds[j])return false;order[j]=j;
 }
 sort(order.begin(),order.end(),[&](int a,int b){return __builtin_popcountll((uint64_t)ds[a])+__builtin_popcountll((uint64_t)(ds[a]>>64))<__builtin_popcountll((uint64_t)ds[b])+__builtin_popcountll((uint64_t)(ds[b]>>64));});
 function<bool(int,vector<bool>&)> aug=[&](int g,vector<bool>& seen){U a=ds[g];while(a){int x=bit(a);a&=a-1;if(seen[x])continue;seen[x]=true;if(owner[x]<0||aug(owner[x],seen)){owner[x]=g;return true;}}return false;};
 for(int g:order){vector<bool> seen(N);if(!aug(g,seen))return false;}
 return true;
}
bool strong_propagate(vector<vector<int>>& cand,vector<U>& dom){
 while(true){
  if(!np1174_base_propagate(cand,dom))return false;
  bool changed=false;
  for(int p=0;p<P;p++){
   auto& c=cand[p];vector<int> keep;keep.reserve(c.size());
   for(int r:c){conditional_checks++;if((conditional_checks&255)==0)tick();
    if(phase_matching(phases[p],r,dom))keep.push_back(r);else conditional_failures++;
   }
   if(keep.empty())return false;
   if(keep.size()!=c.size()){c=move(keep);changed=true;}
  }
  if(!changed)return true;
 }
}
int main(int argc,char**argv){
 if(argc!=7)return 2;ifstream in(argv[1],ios::binary);
 auto ri=[&](){int x;in.read((char*)&x,4);return x;};N=ri();P=ri();vector<U> original_dom(N);
 for(auto&x:original_dom)in.read((char*)&x,16);vector<vector<int>> original_cand(P);
 for(int p=0;p<P;p++){
  int K=ri();auto&ph=phases.emplace_back();ph.m=ri();ph.glyph.resize(ph.m);ph.id.resize(K);
  for(int&g:ph.glyph)g=ri();for(int&r:ph.id)r=ri();ph.support.resize(size_t(K)*ph.m);in.read((char*)ph.support.data(),ph.support.size()*16);
  original_cand[p].resize(K);for(int r=0;r<K;r++)original_cand[p][r]=r;
 }
 if(!in)return 3;const auto original_phases=phases;
 ifstream tables(argv[2],ios::binary);int K;tables.read((char*)&K,4);vector<unsigned char> forward(size_t(10)*K*27);tables.read((char*)forward.data(),forward.size());if(!tables)return 4;
 ifstream req(argv[3],ios::binary);auto rr=[&](){int x;req.read((char*)&x,4);return x;};int count=rr();ofstream out(argv[4]);cap=stod(argv[5]);int offset=stoi(argv[6]);
 for(int entry=0;entry<count;entry++){
  phases=original_phases;auto cand=original_cand;auto dom=original_dom;int constraints=rr();start=Clock::now();capped=false;mutant=false;checks=filters=hallfail=nodes=leaves=conditional_checks=conditional_failures=0;
  for(int c=0;c<constraints;c++){
   int p=rr(),g=rr(),ctx=rr(),a=rr();if(p<0||p>=P||ctx< -1||ctx>8||a<0||a>=27)return 5;
   auto&ph=phases[p];auto it=find(ph.glyph.begin(),ph.glyph.end(),g);if(it==ph.glyph.end())return 6;int j=it-ph.glyph.begin();
   for(size_t r=0;r<ph.id.size();r++){int x=forward[(size_t(ctx+1)*K+ph.id[r])*27+a];ph.support[r*ph.m+j]&=U(1)<<x;}
  }
  if(!req)return 7;bool valid=true;try{valid=strong_propagate(cand,dom);}catch(int){valid=true;}
  out<<"{\"index\":"<<entry+offset<<",\"status\":\""<<(capped?"CAPPED":valid?"SURVIVE":"UNSAT")<<"\",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<",\"candidate_checks\":"<<checks<<",\"hall_failures\":"<<hallfail<<",\"conditional_checks\":"<<conditional_checks<<",\"conditional_failures\":"<<conditional_failures<<",\"branch_nodes\":0}\n";out.flush();
 }
 return 0;
}
