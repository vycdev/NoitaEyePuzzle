// Sound puzzle-menu filter: the exact inherited fixed-point propagation and
// injective matching, with no invocation of its branching search.
#define main np1174_inherited_main
#include "np1174_native.cpp"
#undef main
int main(int argc,char**argv){
 if(argc!=7)return 2;
 ifstream in(argv[1],ios::binary);
 auto ri=[&](){int x;in.read((char*)&x,4);return x;};
 N=ri();P=ri();vector<U> original_dom(N);
 for(auto& x:original_dom)in.read((char*)&x,16);
 vector<vector<int>> original_cand(P);
 for(int p=0;p<P;p++){
  int K=ri();auto& ph=phases.emplace_back();ph.m=ri();ph.glyph.resize(ph.m);ph.id.resize(K);
  for(int&g:ph.glyph)g=ri();for(int&r:ph.id)r=ri();
  ph.support.resize(size_t(K)*ph.m);in.read((char*)ph.support.data(),ph.support.size()*16);
  original_cand[p].resize(K);for(int r=0;r<K;r++)original_cand[p][r]=r;
 }
 if(!in)return 3;
 const auto original_phases=phases;
 ifstream tables(argv[2],ios::binary);int K;tables.read((char*)&K,4);
 vector<unsigned char> forward(size_t(10)*K*27);tables.read((char*)forward.data(),forward.size());
 if(!tables)return 4;
 ifstream req(argv[3],ios::binary);auto rr=[&](){int x;req.read((char*)&x,4);return x;};int count=rr();
 ofstream out(argv[4]);cap=stod(argv[5]);int offset=stoi(argv[6]);
 for(int entry=0;entry<count;entry++){
  phases=original_phases;auto cand=original_cand;auto dom=original_dom;
  int constraints=rr();start=Clock::now();capped=false;mutant=false;checks=filters=hallfail=nodes=leaves=0;
  bool valid=true;
  for(int c=0;c<constraints;c++){
   int p=rr(),g=rr(),ctx=rr(),a=rr();
   if(p<0||p>=P||ctx< -1||ctx>8||a<0||a>=27)return 5;
   auto& ph=phases[p];auto it=find(ph.glyph.begin(),ph.glyph.end(),g);
   if(it==ph.glyph.end())return 6;int j=it-ph.glyph.begin();
   for(size_t r=0;r<ph.id.size();r++){
    int x=forward[(size_t(ctx+1)*K+ph.id[r])*27+a];
    ph.support[r*ph.m+j]&=U(1)<<x;
   }
  }
  if(!req)return 7;
  try{valid=propagate(cand,dom);}catch(int){valid=true;}
  out<<"{\"index\":"<<entry+offset<<",\"status\":\""<<(capped?"CAPPED":valid?"SURVIVE":"UNSAT")
     <<"\",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()
     <<",\"candidate_checks\":"<<checks<<",\"hall_failures\":"<<hallfail<<",\"branch_nodes\":0}\n";
  out.flush();
 }
 return 0;
}
