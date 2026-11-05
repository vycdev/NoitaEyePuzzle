// Sentence/clause-conditioned character and word-prefix priors for the puzzle.
#include <array>
#include <unordered_map>
#include <fstream>
#include <string>
#include <vector>
#include <cmath>
#include <cstdint>
#include <algorithm>
namespace gp1040 {
using Counts=std::array<uint32_t,32>;
struct Prior {
 int A=0;std::unordered_map<uint64_t,Counts> chars;
 std::unordered_map<std::string,Counts> words;
 static uint64_t key(const std::vector<int>&v,int begin){uint64_t k=1;for(int i=begin;i<int(v.size());i++)k=(k<<5)|v[i];return k;}
 void train(const std::string&s){
  std::vector<int> hist{A};
  for(unsigned char ch:s){int c=ch-97;if(c<0||c>=A)continue;
   chars[1][c]++;
   for(int n=1;n<=std::min(8,int(hist.size()));n++)chars[key(hist,hist.size()-n)][c]++;
   hist.push_back(c);if(hist.size()>8)hist.erase(hist.begin());
  }
  // Prefix-completion probabilities include an explicit end-of-word space.
  std::string prev="^",part;size_t p=0;
  while(p<s.size()){
   size_t end=s.find(char(97+A-1),p);if(end==std::string::npos)end=s.size();
   std::string w=s.substr(p,end-p);
   if(!w.empty()&&w.size()<=40){
    for(size_t k=0;k<=w.size();k++){
     int next=k==w.size()?A-1:w[k]-97;
     words["*|"+w.substr(0,k)][next]++;
     words[prev+"|"+w.substr(0,k)][next]++;
    }
    prev=w;
   }p=end+1;
  }
 }
 std::array<double,32> distribution(const std::string&s,bool mix)const{
  std::array<double,32> p{};auto root=chars.find(1);double total=0;
  if(root!=chars.end())for(int a=0;a<A;a++)total+=root->second[a];
  for(int a=0;a<A;a++)p[a]=((root==chars.end()?0:root->second[a])+.1)/(total+.1*A);
  std::vector<int> h;if(s.size()<8)h.push_back(A);for(char c:s)h.push_back(c-97);if(h.size()>8)h.erase(h.begin(),h.end()-8);
  for(int n=1;n<=int(h.size());n++){
   auto it=chars.find(key(h,h.size()-n));if(it==chars.end())continue;
   double z=0,types=0;for(int a=0;a<A;a++){z+=it->second[a];types+=it->second[a]>0;}
   if(!z)continue;
   for(int a=0;a<A;a++)p[a]=(std::max(0.,double(it->second[a])-.75)+.75*types*p[a])/z;
  }
  if(mix){
   size_t sep=s.rfind(char(97+A-1));std::string part=sep==std::string::npos?s:s.substr(sep+1),prev="^";
   if(sep!=std::string::npos){auto p2=s.rfind(char(97+A-1),sep?sep-1:0);prev=s.substr(p2==std::string::npos?0:p2+1,sep-(p2==std::string::npos?0:p2+1));}
   std::array<double,32> wp=p;
   for(const std::string&k:std::vector<std::string>{"*|"+part,prev+"|"+part}){
    auto it=words.find(k);if(it==words.end())continue;double z=0;for(int a=0;a<A;a++)z+=it->second[a];
    if(z)for(int a=0;a<A;a++)wp[a]=(it->second[a]+10.*wp[a])/(z+10.);
   }
   for(int a=0;a<A;a++)p[a]=.7*p[a]+.3*wp[a];
  }
  return p;
 }
 void save(const std::string&path)const{
  std::ofstream f(path,std::ios::binary);uint64_t n=chars.size(),m=words.size();f.write((char*)&A,4);f.write((char*)&n,8);
  std::vector<uint64_t> keys;for(auto&v:chars)keys.push_back(v.first);std::sort(keys.begin(),keys.end());
  for(auto k:keys){f.write((char*)&k,8);f.write((char*)chars.at(k).data(),128);}
  f.write((char*)&m,8);std::vector<std::string> ws;for(auto&v:words)ws.push_back(v.first);std::sort(ws.begin(),ws.end());
  for(auto&k:ws){uint32_t l=k.size();f.write((char*)&l,4);f.write(k.data(),l);f.write((char*)words.at(k).data(),128);}
 }
 void load(const std::string&path){
  std::ifstream f(path,std::ios::binary);uint64_t n,m;f.read((char*)&A,4);f.read((char*)&n,8);chars.reserve(n);
  for(uint64_t i=0;i<n;i++){uint64_t k;Counts c{};f.read((char*)&k,8);f.read((char*)c.data(),128);chars.emplace(k,c);}
  f.read((char*)&m,8);words.reserve(m);
  for(uint64_t i=0;i<m;i++){uint32_t l;f.read((char*)&l,4);std::string k(l,' ');Counts c{};f.read(k.data(),l);f.read((char*)c.data(),128);words.emplace(k,c);}
  if(!f)throw std::runtime_error("invalid prior file");
 }
};
}
