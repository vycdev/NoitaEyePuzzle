// Second computation. Scan the full cycle, keeping three rolling multiset
// sums. A modular sum (unlike XOR) can retain repeated occurrences.
#include <cstdint>
#include <array>
#include <vector>
#include <algorithm>
#include <random>
#include <iostream>
#include <cassert>
using namespace std;
using U=uint32_t;
using Wide=uint64_t;
constexpr U p=2147483647;
struct Target{int k;array<int,9> v;U hash;};
vector<Target> ts;
constexpr U mask=16383;
U lookup[mask+1],tag[83];
Wide collisions=0;
U step(U s){
    Wide v=Wide(s)*16807;
    U x=(v>>31)+(v&p);
    return x>=p?x-p:x;
}
int digit(U s,int law){
    if(law==0)return (Wide(s)*83)/p;
    if(law==1)return (Wide(s)*82+p/2)/p;
    return int(83*(s*4.656612875e-10));
}
void verify(U seed,int law,U hash){
    array<int,9> v;
    U s=seed;
    for(int& x:v){s=step(s);x=digit(s,law);}
    sort(v.begin(),v.end());
    for(const auto& t:ts)if(hash==t.hash){
        if(t.v==v)cout<<"match "<<t.k<<" "<<law<<" "<<seed<<"\n";
        else collisions++;
    }
}
int main(){
    int k;
    while(cin>>k){
        Target t{};t.k=k;
        for(int& x:t.v)cin>>x;
        sort(t.v.begin(),t.v.end());
        ts.push_back(t);
    }
    mt19937 gen(67316);
    for(;;){
        for(auto& x:tag)x=gen();
        fill_n(lookup,mask+1,0);
        bool ok=true;
        for(auto& t:ts){
            U h=0;
            for(int y:t.v)h+=tag[y];
            if(h==0||(lookup[h&mask] && lookup[h&mask]!=h)){ok=false;break;}
            t.hash=lookup[h&mask]=h;
        }
        if(ok)break;
    }
    U ring[9][3]={},s=1,sum[3]={};
    U seeds[9]={};
    // At iteration i, append state i+1, inspect the window with first
    // state i-7. The seed of that window is the state at i-8.
    int idx=0;
    for(Wide i=0;i<p-1+8ULL;i++){
        seeds[idx]=s;
        s=step(s);
        int next=idx==8?0:idx+1;
        for(int law=0;law<3;law++){
            U v=tag[digit(s,law)];
            sum[law]+=v-ring[idx][law];
            ring[idx][law]=v;
            if(i>=8 && sum[law] && lookup[sum[law]&mask]==sum[law])
                verify(seeds[next],law,sum[law]);
        }
        idx=next;
        if(i==p-2)assert(s==1);
    }
    cout<<"collisions "<<collisions<<"\n";
}
