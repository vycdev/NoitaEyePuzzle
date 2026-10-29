#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using State=std::vector<int>;
State digits(uint64_t x,int n,int A) {State a(n);for(int j=n-1;j>=0;j--){a[j]=x%A;x/=A;}return a;}
uint64_t label(const State&s,int A){uint64_t v=0;for(int a:s)v=v*A+a;return v;}
State append(State s,int a){for(size_t j=1;j<s.size();j++)s[j-1]=s[j];s.back()=a;return s;}
struct Trace {std::vector<uint64_t> out; State final;};
Trace encode(const State&input,State state,int A,bool old){Trace r;for(int a:input){if(old)r.out.push_back(label(state,A));state=append(state,a);if(!old)r.out.push_back(label(state,A));}r.final=state;return r;}
State decode(const Trace&t,State state,int A,bool old){State x;for(size_t j=0;j<t.out.size();j++){
  State got=digits(t.out[j],state.size(),A);
  if(old){if(got!=state)throw 1; State next=j+1<t.out.size()?digits(t.out[j+1],state.size(),A):t.final;
    int a=next.back(); if(append(state,a)!=next)throw 2;x.push_back(a);state=next;
  }else {int a=got.back();if(append(state,a)!=got)throw 3;x.push_back(a);state=got;}
}if(state!=t.final)throw 4;return x;}
uint64_t power(int a,int n){uint64_t z=1;while(n--)z*=a;return z;}
int main(){uint64_t cases=0,positions=0,decoded=0;uint64_t rng=292000000;
 for(int A=2;A<=4;A++)for(int k=1;k<=8;k++){
  std::vector<State> starts;
  if(A<=3&&k<=6){for(uint64_t s=0;s<power(A,k);s++)starts.push_back(digits(s,k,A));}
  else {starts.push_back(State(k,0));State c(k);for(int j=0;j<k;j++)c[j]=j%A;starts.push_back(c);
    for(int q=0;q<16;q++){State s(k);for(int&v:s){rng=rng*6364136223846793005ULL+1442695040888963407ULL;v=(rng>>32)%A;}starts.push_back(s);}}
  int limit=A==2?6:(A==3?3:2);
  for(int n=0;n<=limit;n++)for(int old=0;old<2;old++){
   std::map<uint64_t,std::vector<uint64_t>> hist;
   for(uint64_t l=0;l<power(A,n);l++)for(uint64_t r=0;r<power(A,n);r++){
    State left=digits(l,n,A),right=digits(r,n,A);int e=0;uint64_t edits=0;
    for(int j=0;j<n;j++)if(left[j]!=right[j]){++e;edits|=uint64_t(1)<<j;}
    for(const State&pre:starts){auto lt=encode(left,pre,A,old),rt=encode(right,pre,A,old);uint64_t mask=0;
      for(int j=0;j<n;j++)if(lt.out[j]!=rt.out[j])mask|=uint64_t(1)<<j;
      if(decode(lt,pre,A,old)!=left||decode(rt,pre,A,old)!=right)return 5;
      uint64_t direct=0;for(int j=0;j<n;j++){bool unequal=false;int end=j-(old?1:0);for(int q=end-k+1;q<=end;q++)if(q>=0&&q<n&&left[q]!=right[q])unequal=true;if(unequal)direct|=uint64_t(1)<<j;}
      if(mask!=direct)return 6;
      auto&h=hist[mask];if(h.empty())h.resize(n+1);++h[e];++cases;positions+=n;decoded+=2*n;
    }
   }
   // Include every requested mask, including physically impossible ones.
   for(uint64_t mask=0;mask<(uint64_t(1)<<n);mask++){
    auto h=hist[mask];if(h.empty())h.resize(n+1);
    std::cout<<"{\"A\":"<<A<<",\"k\":"<<k<<",\"n\":"<<n<<",\"old\":"<<old<<",\"target\":"<<mask<<",\"prehistories\":"<<starts.size()<<",\"hist\":[";
    for(int e=0;e<=n;e++)std::cout<<(e?",":"")<<h[e];std::cout<<"]}\n";
   }
  }
 }
 std::cerr<<"{\"cases\":"<<cases<<",\"emitted_positions\":"<<positions<<",\"decoded_characters\":"<<decoded<<"}\n";
}
