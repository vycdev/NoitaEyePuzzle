// Degree-only generalization. Receives sorted margins, no Eye labels or blocks.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <numeric>
#include <unordered_map>
#include <vector>
using namespace std;
using M=__uint128_t;
using L=array<M,83>;
using D=array<int,83>;
M bit(int i){return M(1)<<i;}
int pc(M a){return __builtin_popcountll(a)+__builtin_popcountll(a>>64);}
int low(M a){return uint64_t(a)?__builtin_ctzll(a):64+__builtin_ctzll(a>>64);}
struct Key {
    M one,two;
    unsigned info;
    bool operator==(const Key& k) const{return one==k.one && two==k.two && info==k.info;}
};
struct Hash {
    size_t operator()(const Key& k) const {
        uint64_t h=k.info*0x9e3779b97f4a7c15ULL;
        h^=uint64_t(k.one)*0xbf58476d1ce4e5b9ULL;
        h^=uint64_t(k.one>>64)*0x94d049bb133111ebULL;
        h^=uint64_t(k.two)*0x2545f4914f6cdd1dULL;
        h^=uint64_t(k.two>>64)*0xd6e8feb86659fd93ULL;
        return h^(h>>32);
    }
};
struct Node {M possible=0;Node *off=nullptr,*on=nullptr;};
struct Cap {};
struct Search {
    int n,q;
    bool rev;
    D target;
    L reached{},twice{},future{};
    array<vector<pair<int,M>>,83> contributions;
    unordered_map<Key,Node,Hash> memo;
    Node leaf;
    int branches=0;
    int order(int i)const{return rev?n-1-i:i;}
    Search(int n,int q,bool reverse,D d,const vector<int>& perm):
        n(n),q(q),rev(reverse),target(d) {
        array<L,83> byRow{};
        for(int x=0;x<n*n;x++){
            int y=perm[x],a=x/n,c=y/n;
            if(c==y%n)continue;
            M m=bit(c);
            twice[a]|=reached[a]&m;
            reached[a]|=m;
            byRow[c][a]|=bit(x%n);
        }
        for(int i=0;i<n;i++)for(int a=0;a<n;a++)
            if(byRow[i][a])contributions[i].push_back({a,byRow[i][a]});
        M left=0;
        for(int i=n-1;i>=0;i--){
            future[i]=left;
            left|=reached[order(i)];
        }
        assert(left==bit(n)-1);
    }
    Node *build(int i,int r,int missing,int weak,M once,M multi){
        if(r<0 || r>n-i || missing<0 || weak<0)return nullptr;
        if(i==n)return &leaf;
        Key id{once,multi,unsigned((i<<12)|(r<<5)|(missing<<3)|weak)};
        auto p=memo.try_emplace(id);
        if(memo.size()>300000) throw Cap{};
        auto &v=p.first->second;
        if(p.second){
            int a=order(i);
            M seen=reached[a],keep=future[i],leaving=seen&~keep;
            M doubled=multi|twice[a]|(once&seen);
            v.on=build(i+1,r-1,missing,weak-pc(leaving&~doubled),
                       (once|seen)&keep,doubled&keep);
            int zeros=pc(leaving&~once);
            v.off=build(i+1,r,missing-zeros,weak-zeros-pc(leaving&~multi),once&keep,multi&keep);
            if(v.on)v.possible=v.on->possible|bit(a);
            if(v.off)v.possible|=v.off->possible;
        }
        return v.on||v.off?&v:nullptr;
    }
    bool fits(M s) const{
        int freq[84]={};
        for(int j=0;j<n;j++){
            int i=order(j),v=0;
            for(const auto &item:contributions[i]){
                if(s&bit(item.first)) v+=pc(item.second&s);
            }
            ++freq[v];
            if(v<2 && (target[freq[0]+freq[1]-1]>=2 || (v==0 && target[freq[0]-1]>=1)))return false;
        }
        int j=0;
        for(int i=0;i<n;i++)if(freq[i]){
            j+=freq[i];if(target[j-1]>i)return false;
        }
        return true;
    }
    bool visit(int i,Node *v,M chosen){
        if(!v)return false;
        if(++branches>500000)throw Cap{};
        M possible=chosen|v->possible;
        if(!fits(possible))return false;
        if(pc(possible)==q)return true;
        assert(i<n);
        return visit(i+1,v->off,chosen) || visit(i+1,v->on,chosen|bit(order(i)));
    }
    int run(){
        int zeros=0,weak=0;
        for(int i=0;i<n;i++){zeros+=!target[i];weak+=max(0,2-target[i]);}
        assert(zeros<4 && weak<8);
        try {
            Node *root=build(0,q,zeros,weak,0,0);
            if(!root)return 0;
            return visit(0,root,0)?2:1;
        }catch(Cap&){return memo.size()>300000?3:4;}
    }
};
int tiny(){
    int tests=0;
    for(int n=3;n<=8;n++)for(int k=0;k<n*n;k++){
        vector<int> p;
        for(int i=0;i<n*n;i++)p.push_back((k+(n+1)*i)%(n*n));
        for(int q=1;q<=n;q++)for(int h=0;h<=1;h++){
            D target{};
            for(int i=h;i<n;i++)target[i]=i<2-h?1:2;
            if(k%2 && n>=5)target[n-1]=3;
            bool ok=false;
            for(int s=0;s<(1<<n);s++)if(pc(s)==q){
                D d{};
                for(int i=0;i<n*n;i++)
                    if((s>>(i/n)&1)&&(s>>(i%n)&1)&&p[i]/n!=p[i]%n)++d[p[i]/n];
                sort(d.begin(),d.begin()+n);
                bool accept=true;
                for(int i=0;i<n;i++)accept&=d[i]>=target[i];
                ok|=accept;
            }
            for(bool rev:{true,false}){
                Search a(n,q,rev,target,p);
                int t=a.run();
                assert((t==2)==ok && t<3);
                tests++;
            }
        }
    }
    return tests;
}
vector<int> generate(int k,bool inv){
    vector<int> p(6889);
    int sign=inv?-1:1;
    array<int,10000> step;
    for(int x=0;x<10000;x++){
        int y=0;
        for(int d:{1000,100,10,1})y+=d*((10+x/d%10+sign*(k/d%10))%10);
        step[x]=y;
    }
    for(int x=0;x<6889;x++){
        int y=step[x];
        while(y>=6889)y=step[y];
        if(inv)p[y]=x;else p[x]=y;
    }
    return p;
}
int main(){
    using Clock=chrono::steady_clock;
    auto begin=Clock::now();
    D normal{},reverse{};
    for(auto line:{&normal,&reverse})for(auto &x:*line) if(scanf("%d",&x)!=1)return 1;
    printf("%d\n",tiny());fflush(stdout);
    for(int k=0;k<10000;k++){
        if(chrono::duration<double>(Clock::now()-begin).count()>=1650)break;
        auto p=generate(k,false),other=generate(k,true);
        assert(p==other);
        printf("%d",k);
        for(auto target:{normal,reverse})for(bool rev:{false,true}){
            Search a(83,30,rev,target,rev?other:p);
            int t=a.run();
            printf(" %d %zu %d",t,a.memo.size(),a.branches);
        }
        printf("\n");
        if(k%10==9)fflush(stdout);
    }
}
