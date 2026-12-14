#include "alignment.hpp"
#include <chrono>
#include <functional>
using Occupied=array<U,83>; // 0 unused, 1 or 2 for the action
struct Totals {
    I input=0,groups=0,bindings=0,leaves=0,rows=0,filters=0,approx=0;
    Budget budget;
    bool found=false;
    int cap=0;
    void print(int l,int cell,int side){
        cout<<l<<' '<<cell<<' '<<side<<' '<<cap<<' '<<budget.visits<<' '<<budget.joins
            <<' '<<input<<' '<<groups<<' '<<bindings<<' '<<leaves<<' '<<rows<<' '<<filters
            <<' '<<approx<<' '<<found<<endl;
    }
};
using Keys=vector<Key>;
struct Projection {
    const Setting &s;
    const Text &wire;
    int width;
    bool audit;
    Totals &stats;
    Deck pos,dest[2];
    Text ranks;
    using Fn=function<void(const Text &,const Keys &)>;
    const Fn &filter;
    void walk(Deck d,int t,int used,Occupied &active,const Keys &names){
        if(t==int(wire.size())){
            ++stats.leaves;
            stats.rows+=names.size();
            if(filter) filter(ranks,names);
            return;
        }
        int r=audit?int(d[wire[t]]):int(find(d.begin(),d.end(),wire[t])-d.begin());
        if(!r || (!active[r] && used==width)) return;
        ranks[t]=r;
        int old=active[r];
        int n=used+!old;
        if(t+1==int(wire.size())){
            stats.budget.visit();
            walk(d,t+1,n,active,names);
            return;
        }
        for(int a:{0,1}) if(!old || old==1+a){
            stats.budget.visit();
            active[r]=a+1;
            if(!audit) walk(s.move(d,r,a),t+1,n,active,names);
            else {
                Deck z;
                for(int j=0;j<83;++j) z[j]=dest[a][d[j]];
                z[wire[t]]=0;
                z[t?wire[t-1]:s.d[0]]=dest[a][r];
                walk(z,t+1,n,active,names);
            }
            if(stats.found) break;
        }
        active[r]=old;
    }
    void run(const Record &records){
        for(int j=0;j<83;++j){
            pos[s.d[j]]=j;
            for(int a:{0,1}) dest[a][s.q[a][j]]=j;
        }
        map<Occupied,set<Key>> groups;
        for(auto &row:records.rows){
            Occupied tags{};
            auto add=[&](int v){if(v) tags[v/2]=1+v%2;};
            for(auto v:row.key) add(v);
            add(records.extra[row.off]);
            groups[tags].insert(row.key);
        }
        stats.input=records.rows.size();
        stats.groups=groups.size();
        ranks.resize(wire.size());
        for(auto &row:groups){
            auto active=row.first;
            int n=83-count(active.begin(),active.end(),0);
            if(n>width) continue;
            Keys names(row.second.begin(),row.second.end());
            stats.bindings+=names.size();
            walk(audit?pos:s.d,0,n,active,names);
            if(stats.found) break;
        }
    }
};
struct Branch {int child[30]={}; uint32_t mask=0; int head=-1;};
struct Anchor {
    vector<Branch> trie;
    vector<int> link;
    bool reverse;
    int length;
    Anchor(const Text &book,int n,bool rev):trie(1),link(book.size(),-1),reverse(rev),length(n) {
        for(int i=0;i+n<=int(book.size());++i){
            int node=0;
            for(int j=0;j<n;++j){
                int c=book[i+(rev?n-1-j:j)];
                if(!trie[node].child[c]){
                    trie[node].child[c]=trie.size();
                    trie[node].mask|=1u<<c;
                    trie.emplace_back();
                }
                node=trie[node].child[c];
            }
            link[i]=trie[node].head;
            trie[node].head=i;
        }
    }
    template<class Fn> void scan(const U *pattern,uint32_t free,int k,int t,const Fn &take) const {
        if(t==length){
            for(int i=trie[k].head;i!=-1;i=link[i]) take(i);
            return;
        }
        int c=pattern[reverse?length-1-t:t];
        if(c==30){
            for(uint32_t m=free&trie[k].mask;m;m&=m-1)
                scan(pattern,free,trie[k].child[__builtin_ctz(m)],t+1,take);
        }else if(int v=trie[k].child[c]) scan(pattern,free,v,t+1,take);
    }
};
struct Book {
    const Text &source;
    int n,sep;
    bool reverse;
    vector<array<int,5>> starts;
    vector<int> seen;
    int seq=0;
    int cuts[5];
    map<int,Anchor> dict;
    Book(const Text &book,int sep,int target,int avail,bool rev):source(book),n(target),sep(sep),
          reverse(rev),starts(book.size()+8),seen(book.size(),0) {
        for(int j=0;j<=4;++j) cuts[j]=n*j/4;
        if(reverse && n>=24) {cuts[1]--;cuts[3]--;}
        if(reverse && n==20) {cuts[1]++;cuts[3]++;}
        for(int j=0;j<4;++j) dict.try_emplace(cuts[j+1]-cuts[j],source,cuts[j+1]-cuts[j],reverse);
        for(int i=0;i+avail<=int(book.size());++i) if(!i || book[i-1]==sep){
            for(int j=i;j<=i+6;++j){
                auto &v=starts[j];
                assert(v[0]<4);
                ++v[0]; v[v[0]]=i;
            }
        }
        // Real source has no adjacent spaces. Tiny test input has the same convention.
    }
};
struct Reduce {
    Book &index;
    Totals &stats;
    U pattern[24]={};
    uint32_t free=0,eq[30]={};
    bool myers(const U *s)const{
        int n=index.n,score=n;
        uint32_t pos=~0u,neg=0,high=1u<<(n-1);
        for(int i=0;i<n+3;++i){
            uint32_t m=eq[s[i]],v=m|neg,h=(((m&pos)+pos)^pos)|m;
            uint32_t plus=neg|~(h|pos),minus=pos&h;
            score+=int(bool(plus&high))-int(bool(minus&high));
            if(score<=3) return true;
            if(score>3+n+2-i) return false;
            plus=(plus<<1)|1;
            minus<<=1;
            pos=minus|~(v|plus);
            neg=plus&v;
        }
        return false;
    }
    // Furthest-reaching diagonal recurrence on the relaxed projected strings.
    bool diagonal(const U *s)const{
        int a[9]; fill(a,a+9,-100); a[4]=0;
        for(int e=0;e<=3;++e){
            int b[9]; fill(b,b+9,-100);
            for(int k=-e;k<=e;++k){
                int v=e?max({a[4+k]+1,a[4+k-1],a[4+k+1]+1}):0;
                while(v<index.n && (pattern[v]==s[v+k] ||
                      (pattern[v]==30 && (free>>s[v+k]&1)))) ++v;
                if(v==index.n) return true;
                b[k+4]=v;
            }
            copy(b,b+9,a);
        }
        return false;
    }
    bool exact(const Text &r,const U *source,int i,int j,int remain,Key &key)const{
        if(i==index.n) return true;
        int c=source[j],site=r[i];
        if(!key[c]?find(key.begin(),key.end(),site)==key.end():key[c]==site){
            int old=key[c];
            key[c]=site;
            if(exact(r,source,i+1,j+1,remain,key)) return true;
            key[c]=old;
        }
        if(!remain) return false;
        return exact(r,source,i+1,j+1,remain-1,key) || exact(r,source,i+1,j,remain-1,key)
            || exact(r,source,i,j+1,remain-1,key);
    }
    void run(const Text &ranks,const Keys &names){
        for(auto &bind:names){
            Key key{};
            U slot[83];
            fill(slot,slot+83,30);
            free=(1u<<(index.sep+1))-1;
            for(int c=0;c<=index.sep;++c) if(bind[c]){
                key[c]=bind[c]/2;
                slot[key[c]]=c;
                free&=~(1u<<c);
            }
            uint32_t missing=0;
            fill(eq,eq+30,0);
            for(int t=0;t<index.n;++t){
                int c=slot[ranks[t]];
                pattern[t]=c;
                if(c==30) missing|=1u<<t;
                else eq[c]|=1u<<t;
            }
            for(uint32_t z=free;z;z&=z-1) eq[__builtin_ctz(z)]=missing;
            ++index.seq;
            // At least one of four disjoint pieces survives the three edits.
            for(int j=0;j<4 && !stats.found;++j){
                int t=index.cuts[j];
                auto &a=index.dict.at(index.cuts[j+1]-t);
                a.scan(pattern+t,free,0,0,[&](int loc){
                    if(loc+3<t || stats.found) return;
                    auto &choices=index.starts[loc+3-t];
                    for(int u=1;u<=choices[0];++u){
                        int i=choices[u];
                        if(index.seen[i]==index.seq) continue;
                        index.seen[i]=index.seq;
                        const U *s=index.source.data()+i;
                        ++stats.filters;
                        if(!(index.reverse?diagonal(s):myers(s))) continue;
                        ++stats.approx;
                        stats.budget.join();
                        if(exact(ranks,s,0,0,3,key)){stats.found=true;return;}
                    }
                });
            }
            if(stats.found) return;
        }
    }
};
void run(const Setting &s,Book &book,const Index &oneIndex,const Text &x,const Text &y,
         int l,int c,int p,bool audit){
    Totals stats;
    try {
        Record one;
        Engine(oneIndex,s,x,stats.budget,one);
        Reduce reduce{book,stats};
        Projection::Fn handler=[&](auto &r,auto &names){reduce.run(r,names);};
        Projection q{s,y,book.sep+1,audit,stats,{},{},{},handler};
        q.run(one);
    }catch(int e){stats.cap=e;}
    stats.print(l,c,p);
}
int main(int argc,char **argv){
    assert(argc==3);
    int audit=stoi(argv[1]);
    auto menu=settings();
    if(stoi(argv[2])) {
        int l,c,m,n,sep,avail;
        string source,a,b;
        while(cin>>l>>c>>m>>n>>sep>>avail>>source>>a>>b) {
            Text x,y,txt;
            for(auto v:source) txt.push_back(v-'A');
            for(auto v:a) x.push_back(v-'!');
            for(auto v:b) y.push_back(v-'!');
            Index idx(txt,m,sep,avail,audit);
            Book book(txt,sep,n,avail,audit);
            run(menu[c],book,idx,x,y,l,c,0,audit);
        }
    }else for(int l=0;l<2;++l) {
        auto source=readtext(lang[l]);
        for(int p=0;p<2;++p) {
            Index index(source,p?20:24,spaceCode[l],64,audit);
            Book book(source,spaceCode[l],p?24:20,64,audit);
            for(int c=0;c<12;++c) {
                auto x=excerpt(c,p),y=excerpt(c,1-p);
                x.resize(p?20:24);y.resize(p?24:20);
                run(menu[c],book,index,x,y,l,c,p,audit);
            }
        }
    }
}
