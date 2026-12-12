// At most 26 source omissions. No naming table. Two independent exact tests.
#include <algorithm>
#include <cassert>
#include <array>
#include <iostream>
#include <random>
#include <vector>
#include <numeric>
using namespace std;
using V=vector<int>;
using Edge=pair<int,int>;
struct Tape {
    V v,nxt,prv;
    explicit Tape(V x):v(x),nxt(v.size(),1000000),prv(v.size(),-1000000){
        V last(*max_element(v.begin(),v.end())+1,-1000000);
        for(int i=0;i<int(v.size());i++){
            int &j=last[v[i]];
            prv[i]=j;
            if(j>=0)nxt[j]=i;
            j=i;
        }
    }
};
struct Pattern {
    int n;
    vector<Edge> ties;
    vector<V> groups;
    explicit Pattern(V y):n(y.size()){
        Tape t(y);
        for(int j=0;j<n;j++){
            if(t.prv[j]>=0)ties.emplace_back(t.prv[j],j);
            else if(t.nxt[j]<n){
                V g;
                for(int h=j;h<n;h=t.nxt[h])g.push_back(h);
                groups.push_back(g);
            }
        }
        sort(groups.begin(),groups.end(),[](auto&a,auto&b){return a.size()>b.size();});
    }
};
using A=array<int,80>;
long long branches=0,second=0;
// A: iteratively raise earliest legal shifts for each adjacent pair of
// repeated signs. Failed fixed points split the allowed interval in two.
bool forward(const Tape& x,const Pattern& p,int s,A lo,A hi){
    for(;;){
        int split=-1;
        bool changed=false;
        for(int i=1;i<p.n;i++){
            lo[i]=max(lo[i],lo[i-1]);
            if(lo[i]>hi[i])return false;
        }
        for(auto [i,j]:p.ties){
            if(x.v[s+i+lo[i]]==x.v[s+j+lo[j]])continue;
            int a=hi[i]+1,b=hi[j]+1;
            for(int d=lo[i];d<=min(hi[i],hi[j]);d++){
                int t=s+i+d,low=s+j+max(d,lo[j]);
                while(t<low)t=x.nxt[t];
                if(t<=s+j+hi[j]){
                    a=min(a,d);b=min(b,t-s-j);
                    if(b==lo[j])break;
                }
            }
            if(a>hi[i])return false;
            if(a!=lo[i]||b!=lo[j])changed=true;
            else split=i;
            lo[i]=a;lo[j]=b;
        }
        if(changed)continue;
        if(split<0)return true;
        assert(lo[split]<hi[split]);
        branches++;
        A cut=hi;cut[split]=lo[split];
        if(forward(x,p,s,lo,cut))return true;
        lo[split]++;
    }
}
// B: whole rank classes, domains as bit sets, traverse from the right.
// For each possible last occurrence use predecessor lists to find the
// rightmost supporting chain. Branch only if the upper bounds disagree.
using Bits=array<unsigned,80>;
int top(unsigned d){assert(d);return 31-__builtin_clz(d);}
unsigned mask(int k){return (2u<<k)-1;}
bool backward(const Tape& x,const Pattern& p,int s,Bits d){
    for(;;){
        int split=-1;
        bool change=false;
        for(int i=p.n-2;i>=0;i--){
            d[i]&=mask(top(d[i+1]));
            if(!d[i])return false;
        }
        for(auto& g:p.groups){
            int last=g.back();
            A best{};best.fill(-1);
            unsigned support=0;
            for(unsigned left=d[last];left;left&=left-1){
                int v=__builtin_ctz(left);
                int t=s+last+v;
                A use;
                use[last]=v;
                bool ok=true;
                for(int a=int(g.size())-2;a>=0;a--){
                    int i=g[a];
                    int bound=s+i+min(v,top(d[i]));
                    while(t>bound||(t>=s+i && !(d[i]&(1u<<(t-s-i)))))t=x.prv[t];
                    if(t<s+i){ok=false;break;}
                    v=t-s-i;use[i]=v;
                    assert(d[i]&(1u<<v));
                }
                if(ok){
                    support|=1u<<use[last];
                    for(int i:g)best[i]=max(best[i],use[i]);
                }
            }
            if(!support)return false;
            for(int i:g){
                unsigned z=d[i]&mask(best[i]);
                change|=z!=d[i];d[i]=z;
                if(x.v[s+i+top(d[i])]!=x.v[s+last+best[last]])split=last;
            }
        }
        if(change)continue;
        if(split<0)return true;
        second++;
        unsigned one=1u<<top(d[split]);
        assert(d[split]!=one);
        Bits copy=d;copy[split]=one;
        if(backward(x,p,s,copy))return true;
        d[split]^=one;
    }
}
bool solve(const Tape& x,const Pattern& p,int s,int B){
    A lo{},hi{};hi.fill(B);hi[0]=0;
    Bits d;d.fill(mask(B));d[0]=1;
    bool a=forward(x,p,s,lo,hi),b=backward(x,p,s,d);
    assert(a==b);
    return a;
}
V read(){int n;cin>>n;V x(n);for(int&v:x)cin>>v;assert(cin);return x;}
void controls(){
    mt19937 gen(547);
    for(int test=0;test<1000;test++){
        int n=2+gen()%8,b=gen()%5;
        V x(n+b),y(n);
        for(int&v:x)v=gen()%4;
        for(int&v:y)v=gen()%4;
        bool ok=false;
        for(int m=1;m<(1<<(n+b));m+=2)if(__builtin_popcount(m)==n){
            V seq;
            for(int i=0;i<n+b;i++)if(m&(1<<i))seq.push_back(x[i]);
            bool valid=true;
            for(int j=0;j<n;j++)for(int i=0;i<j;i++)if(y[i]==y[j]&&seq[i]!=seq[j])valid=false;
            ok|=valid;
        }
        assert(ok==solve(Tape(x),Pattern(y),0,b));
    }
    for(int b=1;b<=26;b++){
        V y(76),x;
        for(int j=0;j<76;j++){
            y[j]=j%19;
            if(j==1+b)x.insert(x.end(),b,81);
            x.push_back(y[j]);
        }
        assert(solve(Tape(x),Pattern(y),0,b));
        x[0]=82;
        assert(!solve(Tape(x),Pattern(y),0,b));
    }
}
int main(){
    controls();branches=second=0;
    vector<V> eyes;
    for(int p=0;p<9;p++)eyes.push_back(read());
    int m;cin>>m;
    vector<Pattern> cases;
    for(int w=0;w<m;w++){
        int p,i,n;cin>>p>>i>>n;
        cases.emplace_back(V(eyes[p].begin()+i,eyes[p].begin()+i+n));
    }
    for(int z=0;z<16;z++){
        vector<array<int,2>> stats(m);
        for(int r=1;r<=50;r++){
            Tape x(read());if(z%2)continue;
            for(int w=0;w<m;w++){
                int limit=int(x.v.size())-cases[w].n;
                for(int i=0;i<=limit;i++){
                    stats[w][0]++;
                    stats[w][1]+=solve(x,cases[w],i,min(26,limit-i));
                }
            }
        }
        if(z%2==0){
            cout<<z<<" "<<branches<<" "<<second;
            for(auto& v:stats)cout<<" "<<v[0]<<" "<<v[1];
            cout<<endl;
        }
    }
    return 0;
}
