// Second decision procedure. Order-preserving support sets for sign classes.
#include <iostream>
#include <vector>
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
using namespace std;
using Domain=array<unsigned,128>;
using Lengths=array<int,3>;
struct Audit {
  int alphabet,quota,bound;
  vector<int> source[3],wire[3],keys,answer[3];
  Lengths n;
  int early[3][44],late[3][44],mult[128]{};
  long long tried=0,passed=0,visited=0;
  unsigned bit(int c){return 1u<<c;}
  bool solve(Domain d){
    ++visited;
    // Fixed point of singleton exclusion, monotone supports and shared votes.
    while(true){
      Domain old=d;
      unsigned single=0;
      for(int k:keys){
        unsigned a=d[k]; if(!a)return false;
        if(!(a&(a-1))){if(single&a)return false;single|=a;}
      }
      for(int k:keys)if(d[k]&(d[k]-1))d[k]&=~single;
      bool avail[128]={};
      int votes=0;
      for(int h=0;h<3;h++){
        const auto &s=source[h],&w=wire[h];
        const int end=s.size();
        int j=0;
        for(int i=0;i<n[h];i++){
          while(j<end&&!(d[w[i]]&bit(s[j])))++j;
          if(j==end)return false;
          early[h][i]=j++;
        }
        j=end-1;
        for(int i=n[h]-1;i>=0;i--){
          int k=w[i];
          while(j>=0&&!(d[k]&bit(s[j])))--j;
          if(j<early[h][i])return false;
          late[h][i]=j;
          if(h==0||j>=2){
            if(h==2)votes+=avail[k];
            else avail[k]=true;
          }
          --j;
        }
        for(int i=0;i<n[h];i++){
          unsigned allowed=0;
          for(int z=early[h][i];z<=late[h][i];z++)allowed|=bit(s[z]);
          if(!(d[w[i]]&=allowed))return false;
        }
      }
      if(votes<quota)return false;
      if(d==old)break;
    }
    int pick=-1,size=100;
    for(int k:keys){
      int a=__builtin_popcount(d[k]);
      if(a>1&&(a<size||(a==size&&mult[k]>mult[pick]))){pick=k;size=a;}
    }
    if(pick<0){
      for(int h=0;h<3;h++)answer[h].assign(late[h],late[h]+n[h]);
      return true;
    }
    for(unsigned a=d[pick];a;a&=a-1){
      d[pick]=a&-a;
      if(solve(d))return true;
    }
    return false;
  }
  bool decision(){
    keys={1,2,3,4};
    fill(mult,mult+128,0);
    Domain d{};
    for(int i=1;i<=4;i++)d[i]=bit(i);
    for(int h=0;h<3;h++)for(int j=0;j<n[h];j++){
      int k=wire[h][j];++mult[k];
      if(!d[k]){
        if(keys.size()>=alphabet)return false;
        keys.push_back(k);d[k]=bit(alphabet+1)-32;
        if(!d[k])return false;
      }
    }
    passed++;
    return solve(d);
  }
  void run(){
    cin>>alphabet>>quota>>bound;
    assert(4<=alphabet&&alphabet<30);
    int avail[3];
    for(int h=0;h<3;h++){
      for(auto *z:{&source[h],&wire[h]}){
        int l;cin>>l;z->resize(l);for(int &v:*z)cin>>v;
      }
      avail[h]=min(source[h].size(),wire[h].size());
    }
    bool done=false;
    for(int count=avail[0]+avail[1]+avail[2];count+8>bound&&!done;--count)
      for(int l=0;l<=avail[0]&&!done;l++)
        for(int r=max(0,count-l-avail[2]);r<=min(avail[1],count-l-quota);r++){
          n={l,r,count-l-r};tried++;
          if(decision()){bound=count+8;done=true;break;}
        }
    cout<<bound<<" "<<tried<<" "<<passed<<" "<<visited;
    if(done)for(auto &u:answer){cout<<" "<<u.size();for(int j:u)cout<<" "<<j;}
    cout<<endl;
  }
};
int main(){
 int k;
 while(cin>>k){Audit a;a.run();}
 cerr<<double(clock())/CLOCKS_PER_SEC<<" CPU seconds\n";
}
