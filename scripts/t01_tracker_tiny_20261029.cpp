// Exhaustive reduced T01 family; no files or target data are read.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
int N,V,stepkey,priority;
int mod(int x){return (x%N+N)%N;}
struct State{vector<int> pitch,age,amp;int phase,previous,t;};
int emit(State &s,int a){
 vector<int> contact(N),energy(N);iota(contact.begin(),contact.end(),0);
 for(int x=0;x<N;x++)for(int i=0;i<V;i++)energy[x]+=(s.amp[i]+1)*(N/2-min(mod(x-s.pitch[i]),mod(s.pitch[i]-x)));
 sort(contact.begin(),contact.end(),[&](int a,int b){return energy[a]!=energy[b]?energy[a]>energy[b]:mod(a-priority)<mod(b-priority);});
 vector<int> pool;for(int x:contact){int y=mod(x+s.phase);if(y!=s.previous)pool.push_back(y);}
 int y=pool[a];for(int&i:s.age)i++;
 int i=s.t%V;if(a==1)i=max_element(s.age.begin(),s.age.end())-s.age.begin();
 s.pitch[i]=a;s.amp[i]=a==1?0:1;s.age[i]=0;s.phase=mod(s.phase+stepkey);s.previous=y;s.t++;
 return y;
}
long long countpairs(const vector<vector<int>>&outs,int start,bool arbitrary){
 map<string,long long> counts;
 for(auto&o:outs){string s;array<int,13> names;names.fill(-1);int next=0;
  for(int t=start;t<(int)o.size();t++){
   if(arbitrary){if(names[o[t]]<0)names[o[t]]=next++;s+=char(names[o[t]]);}
   else s+=char(mod(o[t]-o[start]));
  }counts[s]++;
 }long long pairs=0;for(auto&[k,n]:counts)pairs+=n*(n-1)/2;return pairs;
}
int main(){
 constexpr int H=40,W=4,GUARD=16;
 for(auto nv:vector<pair<int,int>>{{7,2},{11,2},{13,3}}){
  N=nv.first;V=nv.second;auto start=chrono::steady_clock::now();
  vector<State> states;vector<int> perm(V);iota(perm.begin(),perm.end(),0);
  do{for(int bits=0;bits<(1<<V);bits++)for(int t=0;t<V;t++)for(int prev=-1;prev<N;prev++){
   State s;s.phase=0;s.t=t;s.previous=prev;s.age=perm;
   for(int i=0;i<V;i++){int a=(bits>>i)&1;s.pitch.push_back(a);s.amp.push_back(a==1?0:1);}states.push_back(s);
  }}while(next_permutation(perm.begin(),perm.end()));
  vector<long long> cyclic(H-GUARD+1),arbitrary(H-GUARD+1);long long censored=0,acensored=0,trajectories=0,checks=0,alignchecks=0,alignfail=0;
  long long keys=0;vector<int> witness;
  for(stepkey=1;stepkey<N;stepkey++)for(priority=0;priority<N;priority++){
   keys++;
   // Same cyclic permutation of voice indices plus any phase offset is covariant.
   for(const auto&s0:states){
    State s=s0;for(int i=0;i<V;i++)emit(s,0);
    for(int i=0;i<V;i++){alignchecks++;if(s.pitch[i]!=0||s.amp[i]!=1)alignfail++;}
    for(int d=0;d<N;d++)for(int a=0;a<2;a++){
     State x=s0,y=s0;y.phase=d;if(y.previous>=0)y.previous=mod(y.previous+d);
     int u=emit(x,a),v=emit(y,a);if(mod(v-u)!=d){cerr<<"covariance failure";return 3;}checks++;
    }
   }
   for(int word=0;word<(1<<W);word++){
    vector<vector<int>>outs;outs.reserve(states.size());
    for(auto s:states){vector<int>o;for(int t=0;t<H;t++)o.push_back(emit(s,(word>>(t%W))&1));outs.push_back(o);trajectories++;}
    long long prev=0,aprev=0;
    for(int w=0;w<=H-GUARD;w++){
     auto p=countpairs(outs,w,false),q=countpairs(outs,w,true);cyclic[w]+=p-prev;arbitrary[w]+=q-aprev;prev=p;aprev=q;
    }
    long long all=(long long)states.size()*(states.size()-1)/2;censored+=all-prev;acensored+=all-aprev;
    if(all-prev&&witness.empty())witness={stepkey,priority,word};
   }
  }
  long long tri=0;for(int a=0;a<N;a++)for(int b=0;b<N;b++)for(int x=0;x<N;x++){if(mod(mod(x+a)+b)!=mod(x+mod(a+b)))return 4;tri++;}
  cout<<"{\"N\":"<<N<<",\"voices\":"<<V<<",\"explicit_keys\":"<<keys<<",\"normalized_states_per_key\":"<<states.size()<<",\"period4_words\":16,\"horizon\":"<<H<<",\"minimum_suffix_observations\":"<<GUARD<<",\"trajectories\":"<<trajectories<<",\"covariance_transition_checks\":"<<checks<<",\"overwrite_checks\":"<<alignchecks<<",\"overwrite_failures\":"<<alignfail<<",\"triangle_checks\":"<<tri<<",\"cyclic_onset_histogram\":[";
  for(int w=0;w<=H-GUARD;w++)cout<<(w?",":"")<<cyclic[w];cout<<"],\"arbitrary_bijection_onset_histogram\":[";
  for(int w=0;w<=H-GUARD;w++)cout<<(w?",":"")<<arbitrary[w];cout<<"],\"cyclic_censored_pairs\":"<<censored<<",\"arbitrary_censored_pairs\":"<<acensored<<",\"censored_witness_key_priority_word\":[";
  for(int i=0;i<(int)witness.size();i++)cout<<(i?",":"")<<witness[i];
  cout<<"],\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}"<<endl;
 }
}
