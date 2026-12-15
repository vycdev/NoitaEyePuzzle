#include "timing.hpp"
#include <memory>
#include <cstdlib>

constexpr int Bound=3,Lim=64;
using Bits64=uint64_t;
struct Pattern {
    int off,lang;
    U distinct[65]{};
    array<Bits64,Lim> partners{};
    Pattern(const U *txt,int n,int off,int lang,bool reverse,int size=Lim):off(off),lang(lang) {
        unsigned mask=0;
        for(int i=0;i<size;++i){
            mask|=1u<<txt[i];
            distinct[i+1]=__builtin_popcount(mask);
        }
        if(!reverse) {
            for(int j=1;j<size;++j)for(int i=0;i<j;++i) {
                bool ok=false;
                for(int a=max(i-Bound,0);a<=min(i+Bound,n-2)&&!ok;++a){
                    int b0=a+j-i,d=Bound-abs(a-i);
                    for(int b=max(a+1,b0-d);b<=min(n-1,b0+d);++b)
                        if(txt[a]==txt[b]){ok=true;break;}
                }
                if(ok)partners[j]|=Bits64(1)<<i;
            }
        }else{
            for(int b=1;b<n;++b)for(int a=0;a<b;++a)if(txt[a]==txt[b]){
                for(int i=max(0,a-Bound);i<=min(size-2,a+Bound);++i){
                    for(int j=max(i+1,b-Bound);j<=min(size-1,b+Bound);++j)
                        if(abs(i-a)+abs((i-a)-(j-b))<=Bound)
                            partners[j]|=Bits64(1)<<i;
                }
            }
        }
    }
};
struct BookIndex {
    vector<Pattern> patterns;
    vector<int> admit[65];
    Text books[2];
    vector<int> starts[2];
    BookIndex(bool reverse) {
        for(int k=0;k<2;++k) {
            auto &b=books[k];
            b=readtext(lang[k]);
            for(int i=0;i+64<=int(b.size());++i)if(!i || b[i-1]==spaceCode[k]) {
                starts[k].push_back(i);
                unsigned mask=0;
                for(int j=0;j<64;++j)mask|=1u<<b[i+j];
                if(__builtin_popcount(mask)<24-Bound)continue;
                int id=patterns.size();
                patterns.emplace_back(b.data()+i,min(64+Bound,int(b.size())-i),i,k,reverse);
                for(int t=24;t<=64;++t)if(patterns.back().distinct[t]>=24-Bound)
                    admit[t].push_back(id);
            }
        }
    }
    void check(const BookIndex &b)const{
        assert(patterns.size()==b.patterns.size());
        for(int i=0;i<int(patterns.size());++i){
            auto &p=patterns[i];auto &q=b.patterns[i];
            assert(p.off==q.off && p.lang==q.lang && p.partners==q.partners);
        }
    }
};
struct Report {
    Budget b{};
    I evaluated[2]={},passed[2]={};
    uint64_t hash=0;
    set<pair<int,int>> hits;
    int longest[2]={};
    void compare(const Report &o)const{
        for(int i:{0,1})assert(evaluated[i]==o.evaluated[i] && passed[i]==o.passed[i] && longest[i]==o.longest[i]);
        assert(b.visits==o.b.visits && hash==o.hash && hits==o.hits);
    }
};
struct Projection {
    // At repeated clocks, remember all earlier clocks of the same reader.
    Bits64 history[83]={},possible[64]={};
    int repeats[64]={},num=0;
    bool ok(const Pattern &p,int t,int d,bool reverse)const{
        int slack=int(p.distinct[t])+Bound-d;
        if(slack<0)return false;
        if(!reverse){
            for(int i=0;i<num;++i){
                int j=repeats[i];
                if(!(p.partners[j]&possible[j]) && --slack<0)return false;
            }
            return true;
        }
        // Count how many distinct target positions have a possible earlier partner.
        int need=t-Bound-p.distinct[t];
        for(int i=num-1;i>=0 && need>0;--i){
            int j=repeats[i];
            if(p.partners[j]&possible[j])--need;
            if(need>i)return false;
        }
        return need<=0;
    }
    bool push(int t,int r){
        possible[t]=history[r];
        history[r]|=Bits64(1)<<t;
        if(possible[t])repeats[num++]=t;
        return !possible[t];
    }
    void pop(int t,int r){
        history[r]=possible[t];
        if(possible[t])--num;
    }
};
struct Search {
    const Model &m;
    const BookIndex &lib;
    const Text &wire;
    const Tables &tables;
    Projection filter{};
    int bit[83]={};
    Report report{};
    using Ids=vector<int>;
    template<bool rev>
    void dfs(const Deck &d,int q,int t,int distinct,const Ids *subset=nullptr){
        int r=rev?d[wire[t]]:int(find(d.begin(),d.end(),wire[t])-d.begin());
        assert(0<r && r<83);
        bool fresh=filter.push(t,r);
        distinct+=fresh;
        Ids rows;
        if(distinct>=24 || t==63){
            auto test=[&](int id,const Pattern &p){
                ++report.evaluated[p.lang];
                if(filter.ok(p,t+1,distinct,rev)){
                    if(id>=0)rows.push_back(id);
                    ++report.passed[p.lang];
                    report.longest[p.lang]=max(report.longest[p.lang],t+1);
                    report.hash=report.hash*1315423911ULL+2*p.off+p.lang;
                    if(t==63)report.hits.emplace(p.lang,p.off);
                }
            };
            if(distinct<24){
                for(int k:{0,1})for(int i:lib.starts[k]){
                    auto &b=lib.books[k];
                    test(-1,Pattern(&b[i],min(67,int(b.size())-i),i,k,rev));
                }
            }else if(distinct<=30){
                const auto &ids=subset?*subset:lib.admit[t+1];
                for(int id:ids)test(id,lib.patterns[id]);
            }
            subset=&rows;
        }
        if(t!=63 && (!subset || !subset->empty())) {
            int lo=fresh?0:bit[r];
            for(int e=lo;e<=(fresh?1:lo);++e) {
                report.b.visit();
                bit[r]=e;
                Deck x=d;
                int next;
                if constexpr(rev){
                    auto &map=tables.dest[q][2*r+e];
                    for(int c=0;c<83;++c)x[c]=map[d[c]];
                    next=q+(e?82-r:r-1)+m.extra;
                }else {
                    swap(x[0],x[r]);
                    int start=e?r:1,size=(e?83:r+1)-start;
                    for(int i=size-1;i>=1;--i)swap(x[start+i],x[start+tables.offsets[q+size][i]]);
                    next=q+size-1+m.extra;
                }
                report.hash=report.hash*1000000007+166*tables.states[next]+2*r+e;
                dfs<rev>(x,next,t+1,distinct,subset);
            }
        }
        filter.pop(t,r);
    }
    void run(bool rev){
        Deck d=m.deck;
        if(rev){
            for(int i=0;i<83;++i)d[m.deck[i]]=i;
            dfs<true>(d,0,0,0);
        }else dfs<false>(d,0,0,0);
    }
};

int small(){
    // All binary target/source pairs through length seven, with a free
    // ending on the source. Compare to ordinary edit-distance DP.
    int tests=0;
    for(int n=1;n<=7;++n)for(int i=0;i<(1<<n);++i) {
        Text b;
        for(int j=0;j<n;++j)b.push_back(i>>j&1);
        Pattern x(b.data(),n,0,0,false,n),y(b.data(),n,0,0,true,n);
        assert(x.partners==y.partners);
        for(int w=0;w<(1<<n);++w) {
            int dist[8][8]={};
            for(int j=0;j<=n;++j)dist[0][j]=dist[j][0]=j;
            Projection rule;
            int d=0;
            for(int j=0;j<n;++j){
                int c=w>>j&1;
                d+=rule.push(j,c);
                for(int k=0;k<n;++k)dist[j+1][k+1]=min({dist[j][k]+(b[k]!=c),dist[j+1][k]+1,dist[j][k+1]+1});
                bool pass=rule.ok(x,j+1,d,false);
                assert(pass==rule.ok(y,j+1,d,true));
                if(*min_element(dist[j+1],dist[j+1]+n+1)<=Bound)assert(pass);
                ++tests;
            }
        }
    }
    return tests;
}
int main(){
    int count,plants;
    cin>>plants;
    cout<<"tiny "<<small()<<endl;
    while(plants--){
        int lang_id,off;
        cin>>lang_id>>off;
        auto b=readtext(lang[lang_id]);
        Pattern p(&b[off],min(67,int(b.size())-off),off,lang_id,false);
        Pattern q(&b[off],min(67,int(b.size())-off),off,lang_id,true);
        Projection rule;
        int d=0;
        for(int j=0;j<64;++j){
            int r;
            cin>>r;
            d+=rule.push(j,r);
            assert(rule.ok(p,j+1,d,false) && rule.ok(q,j+1,d,true));
        }
    }
    cout<<"plants_ok"<<endl;
    cin>>count;
    if(!count)return 0;
    BookIndex a(false),b(true);
    a.check(b);
    I last=0;
    unique_ptr<Tables> tables;
    double ta=0,tb=0;
    for(int i=0;i<count;++i){
        Model m{};m.n=83;
        string tag;
        cin>>tag>>m.seed>>m.extra;
        for(auto &c:m.deck){int j;cin>>j;c=j;}
        Text w(64);
        for(auto &c:w){int j;cin>>j;c=j;}
        assert(cin);
        if(last!=m.seed){tables=make_unique<Tables>(m.seed);last=m.seed;}
        Search x{m,a,w,*tables},y{m,b,w,*tables};
        Times t;
        x.run(false);t.add(t.a);
        y.run(true);t.add(t.b);
        x.report.compare(y.report);
        auto &r=x.report;
        cout<<tag<<" "<<r.b.visits<<" "<<r.hash<<" "<<t.a<<" "<<t.b;
        for(int k:{0,1})cout<<" "<<r.evaluated[k]<<" "<<r.passed[k]<<" "<<r.longest[k]<<" "
                          <<count_if(r.hits.begin(),r.hits.end(),[&](auto v){return v.first==k;});
        cout<<endl;
        ta+=t.a;tb+=t.b;
        if(max(ta,tb)>576)break;
    }
}
