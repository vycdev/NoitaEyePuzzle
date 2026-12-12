// Anonymous partitions of ordered repeated stems, whole-stream controls.
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <array>
using namespace std;
struct Search {
  vector<int> v;
  vector<string> stems,phase;
  int p,n,m;
  int pos[9]={},starts[9]={},length[9]={};
  vector<int> by[83];
  vector<int> order;
  long long total=0,fixed=0;
  bool emit;
  Search(vector<int> a,vector<string> w,vector<string> parity,int period,bool write):
    v(a),stems(w),phase(parity),p(period),n(a.size()),m(w.size()),emit(write){
    for(int i=0;i<n;++i)by[v[i]].push_back(i);
    for(auto word:{"DEFEAT","THE","DRAGON"}) for(int i=0;i<m;++i)
      if(stems[i]==word){order.push_back(i);length[i]=stems[i].size();pos[i]=-1;}
  }
  // Pairwise rank conflicts. counts[x] stores the two positions of the
  // first distinct ranks seen on that letter, with backtracking via copies.
  struct State{
    signed char seen[83]={}; // letter code for comparison, local to the skeleton
    int slots[26][2]={};
    int phase0[26]={};
    bool exact=true;
  };
  void extend(int k,int i,int j,const State& prior){
    State state=prior;
    for(int u=0;u<length[i];++u){
      int x=v[j+u],c=stems[i][u]-'A';
      if(state.seen[x] && state.seen[x]!=c+1)return;
      state.seen[x]=c+1;
      int *pair=state.slots[c];
      if(!pair[0]){pair[0]=x+1;state.phase0[c]=phase[i][u];}
      if(pair[0]!=x+1){
        if(p==1 || (pair[1] && pair[1]!=x+1))return;
        pair[1]=x+1;
      }
      if(p==2 && (phase[i][u]==state.phase0[c])!=(pair[0]==x+1))state.exact=false;
    }
    pos[i]=j;
    walk(k+1,state);
    pos[i]=-1;
  }
  void walk(int k,const State& state){
    if(k==m){
      ++total;
      fixed+=state.exact;
      if(emit){
        cout<<m<<" "<<p<<" "<<state.exact;
        for(int i=0;i<m;++i)cout<<" "<<pos[i];
        cout<<"\n";
      }
      return;
    }
    int i=order[k],lo=0,hi=n-length[i];
    for(int z=0;z<m;++z)if(pos[z]>=0){
      if(z<i)lo=max(lo,pos[z]+length[z]);
      else hi=min(hi,pos[z]-length[i]);
    }
    if(lo>hi)return;
    if(stems[i]=="DEFEAT"){
      if(k==0){
        for(int j=lo;j<=hi;++j)if((v[j+1]==v[j+3])==(p==1))extend(k,i,j,state);
      }else{
        for(int z=0;z<p;++z)for(int e:by[state.slots[4][z]-1]){
          int j=e-1;
          if(j>=lo && j<=hi && ((v[j+1]==v[j+3])==(p==1)))extend(k,i,j,state);
        }
      }
    }else if(stems[i]=="THE"){
      for(int z=0;z<p;++z)for(int e:by[state.slots[4][z]-1]){
        int j=e-2;
        if(j>=lo && j<=hi)extend(k,i,j,state);
      }
    }else{
      // Prefer D,A or G when a letter is saturated.
      int h=0;
      while(h<length[i] && !state.slots[stems[i][h]-'A'][p-1])++h;
      if(h==length[i]){
        for(int j=lo;j<=hi;++j)extend(k,i,j,state);
      }else{
        for(int z=0;z<p;++z)for(int e:by[state.slots[stems[i][h]-'A'][z]-1]){
          int j=e-h;
          if(j>=lo && j<=hi)extend(k,i,j,state);
        }
      }
    }
  }
};
int main(){
  int n,emit;
  vector<string> stems(9),phase(9),shortphase(6);
  for(auto& x:stems)cin>>x;
  for(auto& x:phase)cin>>x;
  for(auto& x:shortphase)cin>>x;
  while(cin>>n>>emit){
    vector<int> v(n);
    for(int &x:v)cin>>x;
    long long sums[8]={};
    int idx=0;
    for(int omit:{0,3})for(int p:{1,2}){
      Search task(v,vector<string>(stems.begin()+omit,stems.end()),omit?shortphase:phase,p,emit);
      task.walk(0,Search::State{});
      sums[idx++]=task.total;
      sums[idx++]=task.fixed;
    }
    cout<<"TOTAL";
    for(auto x:sums)cout<<" "<<x;
    cout<<endl;
  }
}
