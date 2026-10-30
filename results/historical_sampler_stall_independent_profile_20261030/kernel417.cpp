// Step270 bounded iid TC-prior discovery. Never enumerates S/action tuples.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Vec=vector<int>;
using Clock=chrono::steady_clock;
const double C=.015673386;
string join(const Vec&v){string s;for(int x:v){if(s.size())s+=',';s+=to_string(x);}return s;}
int main(int argc,char**argv){
 if(argc!=6)return 2;
 ofstream trace(string(argv[2])+".depth",ios::binary);
 ifstream in(argv[1]);ofstream out(argv[2]);uint64_t target=stoull(argv[3]);uint64_t seed=stoull(argv[4]);bool pilot=stoi(argv[5]);
 int n,a,f,m;in>>n>>a>>f>>m;vector<Vec>ct(9);int L=0;
 for(auto&row:ct){int l;in>>l;L+=l;row.resize(l);for(int&x:row)in>>x;}
 mt19937_64 rng(seed);auto uni=[&](){return generate_canonical<double,53>(rng);};
 auto index=[&](int k){return int(rng()%k);};
 Vec sites(n);iota(sites.begin(),sites.end(),0);auto start=Clock::now();
 uint64_t draws=0,full=0,rejections=0; vector<uint64_t> depths(L+1); double proposal_seconds=0,decode_seconds=0,aggregate_seconds=0,independent_seconds=0,trace_seconds=0,output_seconds=0;int bestprefix=0;set<string>first_keys;map<string,uint64_t>found;
 // Check the timer in bounded batches, never sleep/busy-wait.
 while(draws<target){
  for(int batch=0;batch<256 && draws<target;batch++){
   auto phase=Clock::now(); ++draws;Vec rest;for(int x:sites)if(x!=ct[0][0])rest.push_back(x);shuffle(rest.begin(),rest.end(),rng);
   Vec read{ct[0][0]};for(int j=0;j<a-1;j++)read.push_back(rest[j]);sort(read.begin(),read.end());
   Vec F=read,G;for(int j=a-1;int(F.size())<f;j++)F.push_back(rest[j]);sort(F.begin(),F.end());
   vector<bool>inside(n,false);for(int x:F)inside[x]=true;for(int x:sites)if(!inside[x])G.push_back(x);
   Vec S=sites;
   for(Vec group:{F,G}){Vec vals=group;shuffle(vals.begin(),vals.end(),rng);for(int j=0;j<int(group.size());j++)S[group[j]]=vals[j];}
   Vec xf=F,xg=G;shuffle(xf.begin(),xf.end(),rng);shuffle(xg.begin(),xg.end(),rng);
   for(int j=0;j<min(f,n-f);j++)if(uni()<C)swap(S[xf[j]],S[xg[j]]);
   vector<Vec>actions(a),pairs(a);bool valid=true;
   for(int letter=0;letter<a;letter++){
    if(m==1){
     vector<array<int,2>>ps;vector<double>weights;double z=0;
     for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
      Vec U=S;swap(U[x],U[y]);bool ok=true;for(int r:read)if(U[r]==read[letter])ok=false;if(!ok)continue;
      double w=inside[x]!=inside[y]?C/n*(1./f+1./(n-f)):(1-C)*2./n/(inside[x]?f-1:n-f-1);
      ps.push_back({x,y});z+=w;weights.push_back(z);
     }
     if(ps.empty()){valid=false;break;}
     int h=lower_bound(weights.begin(),weights.end(),uni()*z)-weights.begin();auto [x,y]=ps[h];
     actions[letter]=S;swap(actions[letter][x],actions[letter][y]);pairs[letter]={x,y};
    }else{
     bool ok=false;
     for(int attempt=0;attempt<100000&&!ok;attempt++){
      Vec T=sites,p;
      for(int j=0;j<m;j++){
       int x=index(n);bool cross=uni()<C;Vec group=(inside[x]^cross)?F:G;Vec choices;
       for(int y:group)if(y!=x)choices.push_back(y);
       int y=choices[index(choices.size())];swap(T[x],T[y]);p.push_back(x);p.push_back(y);
      }
      Vec U(n);for(int j=0;j<n;j++)U[j]=S[T[j]];
      ok=true;for(int r:read)if(U[r]==read[letter])ok=false;
      if(ok){actions[letter]=U;pairs[letter]=p;}else++rejections;
     }
     if(!ok){valid=false;break;}
    }
   }
   if(!valid){cerr<<"proposal generation exhausted";return 3;}
   string repr=join(S)+"\t"+join(read)+"\t"+join(F);
   for(auto p:pairs)repr+="\t"+join(p);
   if(first_keys.size()<2)first_keys.insert(repr);
   if(pilot&&first_keys.size()>=2){
    for(const string&s:first_keys)out<<s<<'\n';
    cerr<<"{\"draws\":"<<draws<<",\"distinct_legal_keys\":"<<first_keys.size()<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<"}\n";return 0;
   }
   proposal_seconds+=chrono::duration<double>(Clock::now()-phase).count(); phase=Clock::now(); string text;bool ok=true;int prefix=0;
   for(auto row:ct){
    Vec D=sites,next(n);
    for(int c:row){
     int letter=0;while(letter<a&&D[read[letter]]!=c)letter++;
     if(letter==a){ok=false;break;}
     text+=char('0'+letter);++prefix;
     for(int j=0;j<n;j++)next[j]=D[actions[letter][j]];D=next;
    }
    if(!ok)break;
   }
   decode_seconds+=chrono::duration<double>(Clock::now()-phase).count(); auto trace_start=Clock::now();uint16_t d=prefix;trace.write(reinterpret_cast<char*>(&d),sizeof(d));trace_seconds+=chrono::duration<double>(Clock::now()-trace_start).count(); ++depths[prefix]; bestprefix=max(bestprefix,prefix); phase=Clock::now();
   auto independent_start=Clock::now();
   vector<Vec> inv(a,Vec(n)); for(int b=0;b<a;b++)for(int j=0;j<n;j++)inv[b][actions[b][j]]=j;
   int depth2=0; bool ok2=true; string text2;
   for(const auto& row:ct){Vec pos=sites;
    for(int c:row){int b=0;while(b<a && pos[c]!=read[b])b++;
     if(b==a){ok2=false;break;} ++depth2;text2+=char('0'+b);
     for(int &x:pos)x=inv[b][x];
    } if(!ok2)break;
   }
   independent_seconds+=chrono::duration<double>(Clock::now()-independent_start).count();
   if(depth2!=prefix || ok2!=ok || text2!=text){cerr<<"independent decoder disagreement";return 4;}
   if(!ok)continue;
   phase=Clock::now(); ++full;Vec names(a,-1);int used=0;
   for(char&v:text){int x=v-'0';if(names[x]<0)names[x]=used++;v=char('0'+names[x]);}
   // Keep sorted-reader factorized witnesses and their full canonical text.
   ++found[text+"\t"+repr]; aggregate_seconds+=chrono::duration<double>(Clock::now()-phase).count();
  }
 }
 auto output_start=Clock::now();trace.close(); for(auto&[s,count]:found)out<<count<<'\t'<<s<<'\n';
 output_seconds=chrono::duration<double>(Clock::now()-output_start).count(); cerr<<"{\"trace_seconds\":"<<trace_seconds<<",\"output_seconds\":"<<output_seconds<<",\"draws\":"<<draws<<",\"full_decode_hits\":"<<full<<",\"distinct_witnesses\":"<<found.size()
     <<",\"distinct_legal_keys_at_least\":"<<first_keys.size()<<",\"best_decoded_prefix\":"<<bestprefix
     <<",\"proposal_seconds\":"<<proposal_seconds<<",\"decode_seconds\":"<<decode_seconds<<",\"independent_seconds\":"<<independent_seconds<<",\"aggregate_seconds\":"<<aggregate_seconds<<",\"prefix_histogram\":["; for(int i=0;i<=L;i++){if(i)cerr<<",";cerr<<depths[i];} cerr<<"],\"action_rejection_draws\":"<<rejections<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<"}\n";
}
