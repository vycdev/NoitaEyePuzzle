//81: exact F83 zero-cut filter; no unknown assignment or plaintext scoring.
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <vector>
using Row=std::array<int,30>;
int inverse83[83];
std::vector<unsigned char> read(const char* p) {
 std::ifstream f(p,std::ios::binary); if(!f) throw std::runtime_error("input missing");
 return {std::istreambuf_iterator<char>(f),std::istreambuf_iterator<char>()};
}
int decision(const unsigned char* text,const std::vector<unsigned char>& c) {
 const int length=static_cast<int>(c.size());
 std::array<Row,30> basis{}; std::array<bool,30> occupied{},active{};
 std::array<Row,83> first{}; std::array<bool,83> seen{}; Row prefix{};
 int width=0,rank=0;
 for(int t=0;t<length;t++) { if(text[t]>=30) throw std::runtime_error("bad letter"); active[text[t]]=true; }
 for(int i=0;i<30;i++) width+=active[i];
 for(int t=0;t<length;t++) {
  prefix[text[t]]=(prefix[text[t]]+1)%83;
  int card=c[t]; if(card>=83) throw std::runtime_error("bad card");
  if(!seen[card]) { seen[card]=true; first[card]=prefix; continue; }
  Row row{}; for(int j=0;j<30;j++) row[j]=(prefix[j]-first[card][j]+83)%83;
  for(int p=0;p<30;p++) {
   if(!row[p]) continue;
   if(occupied[p]) {
    int factor=row[p];
    for(int j=p;j<30;j++) row[j]=(row[j]+6889-factor*basis[p][j])%83;
   } else {
    int inv=inverse83[row[p]];
    for(int j=p;j<30;j++) basis[p][j]=(row[j]*inv)%83;
    occupied[p]=true; rank++; break;
   }
  }
  if(rank==width) { for(int j=0;j<30;j++) if(active[j]) return j+1; }
 }
 // e_j in the homogeneous row space forces the nonzero letter cut f_j=0.
 for(int k=0;k<30;k++) if(active[k]) {
  Row unit{}; unit[k]=1;
  for(int p=0;p<30;p++) if(unit[p] && occupied[p]) {
   int factor=unit[p];
   for(int j=p;j<30;j++) unit[j]=(unit[j]+6889-factor*basis[p][j])%83;
  }
  if(std::all_of(unit.begin(),unit.end(),[](int x){return x==0;})) return k+1;
 }
 return 0;
}
int main(int argc,char** argv) { try {
 if(argc!=7) throw std::runtime_error("source cipher decisions survivors cap_seconds step");
 for(int a=1;a<83;a++) for(int b=1;b<83;b++) if(a*b%83==1) inverse83[a]=b;
 auto source=read(argv[1]), cipher=read(argv[2]);
 if(cipher.empty() || source.size()<cipher.size()) throw std::runtime_error("bad lengths");
 double cap=std::stod(argv[5]); size_t step=std::stoull(argv[6]); if(!step) throw std::runtime_error("bad step");
 std::ofstream codes(argv[3],std::ios::binary), offsets(argv[4]);
 if(!codes || !offsets) throw std::runtime_error("output missing");
 const size_t total=(source.size()-cipher.size())/step+1;
 size_t visited=0,survivors=0; auto began=std::chrono::steady_clock::now();
 for(size_t start=0;start+cipher.size()<=source.size();start+=step) {
  if(visited%128==0 && std::chrono::duration<double>(std::chrono::steady_clock::now()-began).count()>=cap) break;
  int code=decision(source.data()+start,cipher); codes.put(static_cast<char>(code));
  if(!code) { offsets<<start<<'\n'; survivors++; }
  visited++;
 }
 double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-began).count();
 std::cout<<"{\"visited\":"<<visited<<",\"total\":"<<total<<",\"survivors\":"<<survivors
 <<",\"elapsed_seconds\":"<<elapsed<<",\"capped\":"<<(visited<total?"true":"false")<<"}\n";
 return 0;
 } catch(const std::exception& e) { std::cerr<<e.what()<<'\n'; return 1; }
}
