// Independent direct closing-set proof. Enumerate all C, no subtree cuts.
// Binary search for O. Nine unsigned nine-bit fields with guard bits
// compare all residual counts in parallel (panel length <= 135).
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
#include <chrono>
using namespace std;
using Word=__uint128_t;
inline Word bit(int i){return Word(1)<<i;}
inline int low(Word a){return uint64_t(a)?__builtin_ctzll(a):64+__builtin_ctzll(a>>64);}
int n,k;
Word all,guard=0,weights[83],permitted[83];
struct Panel {
    vector<int> r;
    Word before[83]={},ends[83]={},absent;
    int first[83],last[83];
} P[9];
long long sets=0,endpoint[7]={},matched=0,hits=0,nodes=0;
bool stopped=false;
auto start=chrono::steady_clock::now();
double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
void emit(Word b){
    for(;b;b&=b-1)cout<<low(b)<<",";
    cout<<" ";
}
void binary(Word possible,Word chosen,Word close,Word residual,Word capacity) {
    nodes++;
    if((capacity-residual)&guard)return;
    if(!residual){
        matched++;
        for(auto &p:P){
            int level=0;
            for(int x:p.r){
                if(bit(x)&chosen)level++;
                if(bit(x)&close && !level--)return;
            }
            assert(!level);
        }
        emit(chosen);emit(close);cout<<"\n";
        hits++;
        return;
    }
    if(!possible)return;
    int x=low(possible);
    possible^=bit(x);
    Word wt=weights[x];
    if(!((residual-wt)&guard))
        binary(possible,chosen|bit(x),close,residual-wt,capacity-wt);
    binary(possible,chosen,close,residual,capacity-wt);
}
struct Partial {
    Word open,close,total;
    Word ends[9],early[9];
};
void enumerate(int bound,int depth,const Partial &s){
    for(int x=bound-1;x>=0 && !stopped;x--){
        sets++;
        if(sets%1000000==0){
            if(elapsed()>600){stopped=true;return;}
            if(sets%100000000==0)cerr<<"sets "<<sets<<" seconds "<<elapsed()<<" nodes "<<nodes<<"\n";
        }
        Partial t;
        t.close=s.close|bit(x);
        t.open=s.open&permitted[x];
        t.total=s.total+weights[x];
        Word possible=t.open;
        int used=0;
        for(int j=0;j<9;j++){
            auto &p=P[j];
            t.ends[j]=s.ends[j]|p.ends[x];
            t.early[j]=s.early[j]&p.before[x];
            possible&=t.ends[j]|p.absent;
            if(t.total&(Word(255)<<(9*j)))used++;
        }
        if(depth<k)enumerate(x,depth+1,t);
        if(used<3 || !possible)continue;
        bool good=true;
        for(int j=0;j<9;j++)if(!(possible&t.early[j])){good=false;break;}
        if(!good)continue;
        endpoint[depth]++;
        Word capacity=0;
        for(Word v=possible;v;v&=v-1)capacity+=weights[low(v)];
        binary(possible,0,t.close,t.total,capacity);
    }
}
int main(){
    cin>>n>>k;
    all=bit(n)-1;
    Partial root{};
    root.open=all;
    for(int x=0;x<n;x++)permitted[x]=all^bit(x);
    for(int j=0;j<9;j++){
        root.early[j]=all;
        guard|=bit(9*j+8);
        auto &p=P[j];
        int len;cin>>len;assert(len<256);
        p.r.resize(len);p.absent=all;
        fill_n(p.first,n,len);fill_n(p.last,n,-1);
        for(int i=0;i<len;i++){
            int x;cin>>x;p.r[i]=x;
            p.first[x]=min(p.first[x],i);p.last[x]=i;
            p.absent&=~bit(x);
            weights[x]+=bit(9*j);
            if(i)permitted[x]&=~bit(p.r[i-1]);
        }
        for(int c=0;c<n;c++){
            if(p.last[c]<0)p.before[c]=all;
            for(int a=0;a<n;a++){
                if(p.first[a]<p.first[c])p.before[c]|=bit(a);
                if(p.last[a]<p.last[c])p.ends[c]|=bit(a);
            }
        }
    }
    for(int x=0;x<n;x++)assert(weights[x]);
    start=chrono::steady_clock::now();
    enumerate(n,1,root);
    cout<<"end "<<sets<<" "<<nodes<<" "<<matched<<" "<<hits<<" "<<elapsed()<<" "<<stopped;
    for(int i=1;i<=k;i++)cout<<" "<<endpoint[i];
    cout<<"\n";
}
