// Finite, crib-free whole-key puzzle menu. One thread, no language score.
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
struct Key {array<unsigned char,83> q,reader;vector<array<unsigned char,83>> pull;};
int main(int argc,char**argv){
 if(argc!=3)return 2;
 ifstream f(argv[1],ios::binary);uint32_t h[4];f.read((char*)h,16);
 if(!f||h[0]!=990||h[2]>30||h[3]>1)return 3;
 int count=h[1],A=h[2],delayed=h[3];vector<Key> keys(count);
 for(auto&k:keys){f.read((char*)k.q.data(),83);f.read((char*)k.reader.data(),83);k.pull.resize(A);for(auto&p:k.pull)f.read((char*)p.data(),83);}
 if(!f||f.peek()!=EOF)return 4;
 double cap=stod(argv[2]);int B;cin>>B;if(B!=9)return 5;vector<vector<int>>ct(B);
 for(auto&body:ct){int n;cin>>n;body.resize(n);for(int&v:body){cin>>v;if(v<0||v>=83)return 6;}}
 auto start=chrono::steady_clock::now();int checked=0,hits=0;bool exhaustive=true;
 for(int ki=0;ki<count;ki++){
  if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){exhaustive=false;break;}
  auto&key=keys[ki];vector<vector<int>>texts;bool valid=true;checked++;
  for(auto&body:ct){array<unsigned char,83>d,next;for(int y=0;y<83;y++)d[key.q[y]]=y;
   vector<int>text;
   for(int glyph:body){int p=0;while(p<83&&d[p]!=glyph)p++;if(p==83||!key.reader[p]){valid=false;break;}
    int t=text.size(),shift=0;if(delayed)for(int j=max(0,t-3);j<t;j++)shift+=text[j]+1;
    int a=((int)key.reader[p]-1-shift)%A;if(a<0)a+=A;text.push_back(a);
    if(delayed&&t<3){for(int i=0;i<83;i++)next[i]=d[(i+1)%83];}
    else {auto&pull=key.pull[delayed?text[t-3]:a];for(int i=0;i<83;i++)next[i]=d[pull[i]];}
    d=next;
   }
   if(!valid)break;texts.push_back(text);
  }
  if(valid){hits++;cout<<"{\"key_index\":"<<ki<<",\"text\":[";for(int b=0;b<B;b++){cout<<(b?",":"")<<"[";for(int t=0;t<(int)texts[b].size();t++)cout<<(t?",":"")<<texts[b][t];cout<<"]";}cout<<"]}\n";}
 }
 cout<<"{\"summary\":true,\"keys_checked\":"<<checked<<",\"domain\":"<<count<<",\"hits\":"<<hits<<",\"exhaustive\":"<<(exhaustive?"true":"false")<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
