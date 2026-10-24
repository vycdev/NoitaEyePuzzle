// Exact E1 necessary-condition screen, followed by all-nine checks for survivors.
// All input consists of previously declared literal banks, decks and public Eye data.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <queue>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>
using P=std::array<uint8_t,83>;
struct Hash { size_t operator()(P const& a) const {size_t h=1469598103934665603ULL;for(auto v:a)h=(h^v)*1099511628211ULL;return h;} };
struct Bank {std::vector<P> q,inv;};
struct Rec {int bi,di,r,t,f,depth;};
struct Decode {int matched;bool cap;};
std::chrono::steady_clock::time_point endtime;
void guard(){if(std::chrono::steady_clock::now()>=endtime)throw std::runtime_error("stage timeout");}
uint32_t u32(std::ifstream& f){uint32_t n;f.read((char*)&n,4);if(!f)throw std::runtime_error("truncated material");return n;}
Decode decode(Bank const& b,P const& initial,std::vector<uint8_t> const& wire,int r,int timing,std::vector<std::vector<int>> const& lookup){
 int matched=0;size_t at=1,nodes=0; // c0 metadata, ciphertext starts at1
 if(timing){if(initial[wire[1]]!=r)return {0,false};matched=1;at=2;}
 P state=initial;
 while(at<wire.size()){auto const& choices=lookup[state[wire[at]]];if(choices.empty())return {matched,false};if(choices.size()>1)break;P out;for(int k=0;k<83;++k)out[k]=b.inv[choices[0]][state[k]];state=out;++matched;++at;}
 if(at==wire.size())return {matched,false};
 std::vector<P> states{state},next;
 auto captime=std::chrono::steady_clock::now()+std::chrono::milliseconds(250);
 for(;at<wire.size();++at){
  guard();nodes+=states.size();if(nodes>100000||states.size()>10000||std::chrono::steady_clock::now()>=captime)return {matched,true};
  next.clear();std::unordered_set<P,Hash> seen;
  for(auto const& state:states){for(int qi:lookup[state[wire[at]]]){P out;for(int k=0;k<83;++k)out[k]=b.inv[qi][state[k]];if(seen.insert(out).second)next.push_back(out);}}
  if(next.empty())return {matched,false};
  states.swap(next);++matched;
 }
 return {matched,false};
}
int main(int argc,char**argv){
 if(argc!=5 && argc!=6)return 2;std::ofstream audit;if(argc==6)audit.open(argv[5]);auto started=std::chrono::steady_clock::now();endtime=started+std::chrono::seconds(std::stoi(argv[4]));
 std::ifstream f(argv[1],std::ios::binary);uint32_t nb=u32(f),nd=u32(f),nm=u32(f);std::vector<Bank> banks(nb);std::vector<P> decks(nd);
 for(auto& b:banks){uint32_t nq=u32(f);b.q.resize(nq);b.inv.resize(nq);for(size_t j=0;j<nq;++j){f.read((char*)b.q[j].data(),83);for(int k=0;k<83;++k)b.inv[j][b.q[j][k]]=k;}}
 for(auto& d:decks)f.read((char*)d.data(),83);std::vector<std::vector<uint8_t>> wires(nm);for(auto& w:wires){w.resize(u32(f));f.read((char*)w.data(),w.size());}if(!f)return 3;
 std::vector<Rec> tops;uint64_t configs=0,caps=0,complete1=0,complete9=0,actual_messages=0;int maximum=0;bool timeout=false;
 auto retain=[&](Rec z){if(z.depth<8)return;tops.push_back(z);if(tops.size()>800){std::sort(tops.begin(),tops.end(),[](Rec a,Rec b){if(a.depth!=b.depth)return a.depth>b.depth;return std::array<int,5>{a.bi,a.di,a.r,a.t,a.f}<std::array<int,5>{b.bi,b.di,b.r,b.t,b.f};});tops.resize(400);}};
 try{for(uint32_t bi=0;bi<nb;++bi){guard();auto const& b=banks[bi];for(int r=0;r<83;++r){std::vector<std::vector<int>> lookup(83);for(size_t qi=0;qi<b.q.size();++qi)lookup[b.q[qi][r]].push_back(qi);
 for(uint32_t di=0;di<nd;++di)for(int frame=0;frame<2;++frame){P initial;int shift=frame?wires[0][0]:0;for(int k=0;k<83;++k)initial[decks[di][(k+shift)%83]]=k;
 for(int timing=0;timing<2;++timing){++configs;if(configs%10000==0)guard();++actual_messages;auto got=decode(b,initial,wires[0],r,timing,lookup);if(audit)audit<<bi<<'\t'<<di<<'\t'<<r<<'\t'<<timing<<'\t'<<frame<<'\t'<<got.matched<<'\t'<<got.cap<<'\n';caps+=got.cap;maximum=std::max(maximum,got.matched);retain({(int)bi,(int)di,r,timing,frame,got.matched});
 if(got.matched==(int)wires[0].size()-1&&!got.cap){++complete1;bool all=true;for(uint32_t n=1;n<nm;++n){shift=frame?wires[n][0]:0;for(int k=0;k<83;++k)initial[decks[di][(k+shift)%83]]=k;++actual_messages;auto g=decode(b,initial,wires[n],r,timing,lookup);caps+=g.cap;if(g.cap||g.matched!=(int)wires[n].size()-1)all=false;}complete9+=all;}
 }} }
 if(bi%100==0){guard();std::cerr<<"BANK "<<bi<<"/"<<nb<<" configs "<<configs<<" max "<<maximum<<" caps "<<caps<<"\n";}}
 }catch(std::runtime_error const& e){timeout=true;std::cerr<<e.what()<<"\n";}
 std::sort(tops.begin(),tops.end(),[](Rec a,Rec b){if(a.depth!=b.depth)return a.depth>b.depth;return std::array<int,5>{a.bi,a.di,a.r,a.t,a.f}<std::array<int,5>{b.bi,b.di,b.r,b.t,b.f};});if(tops.size()>200)tops.resize(200);std::ofstream top(argv[2]);for(auto z:tops)top<<z.bi<<'\t'<<z.di<<'\t'<<z.r<<'\t'<<z.t<<'\t'<<z.f<<'\t'<<z.depth<<'\n';
 double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-started).count();std::ofstream receipt(argv[3]);receipt<<"{\n\"status\":\""<<(timeout?"UNKNOWN_TIMEOUT":"COMPLETE")<<"\",\n\"banks\":"<<nb<<",\n\"decks\":"<<nd<<",\n\"configurations\":"<<configs<<",\n\"message_decodes\":"<<actual_messages<<",\n\"capped_decodes\":"<<caps<<",\n\"complete_E1\":"<<complete1<<",\n\"complete_all_nine\":"<<complete9<<",\n\"max_E1_matched\":"<<maximum<<",\n\"seconds\":"<<sec<<"\n}\n";
 return timeout?1:0;
}
