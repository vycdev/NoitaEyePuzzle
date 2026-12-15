#include "core.hpp"
#define Row EditRow
#include "../W714/alignment.hpp"
#undef Row
#include <functional>
#ifdef EXHAUST
#include "templates.hpp"
#endif

// Group named assignments by the readers and ends they occupy. A wildcard
// can use a reader without naming it. Retain the occupied slot in that case.
using Groups=map<Deck,set<Key>>;
struct One {
    const Index &src;
    const Model &m;
    const Text &wire;
    Budget b{};
    Groups groups[2]{};
    I count[2]={};
    U bits[83]={},slot[24]={};
    unsigned at[83]={};
    vector<I> states=jump_table(m.seed,83,src.n);
    void emit(const EditRow &row){
        Key key{};
        Deck active{};
        for(int i=0;i<src.n;++i){
            int r=slot[i],c=src.slot(row,i);
            active[r]=bits[r]+1;
            if(c<30)key[c]=2*r+bits[r];
        }
        int cost=int(row.op!=src.n);
        groups[cost][active].insert(key);
        ++count[cost];
    }
    template<bool rev,class State>
    void walk(const State &d,I s,int t,const Range *choices,int n){
        if(t==src.n){
            for(int j=0;j<n;++j)for(int i=choices[j].lo;i<choices[j].hi;++i)emit(src.rows[i]);
            return;
        }
        int r;
        if constexpr(rev)r=d.pos[wire[t]];
        else r=find(d.begin(),d.end(),wire[t])-d.begin();
        if(!r)return;
        Range next[25];
        int used=0;
        for(int k=0;k<n;++k) {
            auto a=choices[k];
            auto add=[&](int sym){
                auto rows=src.rows.begin();
                auto l=lower_bound(rows+a.lo,rows+a.hi,sym,[&](auto &v,int z){return v.signature[t]<z;});
                if(l==rows+a.hi || l->signature[t]!=sym)return;
                auto u=upper_bound(l,rows+a.hi,sym,[&](int z,auto &v){return z<v.signature[t];});
                next[used++]={int(l-rows),int(u-rows),sym==31?t+1:a.hole};
            };
            if(!a.hole)add(31);
            unsigned prev=at[r] & ~(a.hole?1u<<(a.hole-1):0u);
            if constexpr(rev)add(prev?1+__builtin_ctz(prev):t+1);
            else add(prev?32-__builtin_clz(prev):0);
        }
        if(!used)return;
        unsigned old=at[r];
        at[r]|=1u<<t;
        slot[t]=r;
        for(int e=old?bits[r]:0;e<2;++e){
            b.visit();
            bits[r]=e;
            auto p=d;
            I z=s;
            if constexpr(rev)p.step(r,e,83,m.extra,states);
            else m.move(p,z,r,e);
            walk<rev>(p,z,t+1,next,used);
            if(old)break;
        }
        at[r]=old;
    }
    void run(){
        Range all{0,int(src.rows.size()),0};
        if(src.audit)walk<true>(Inverse(m.deck),0,0,&all,1);
        else walk<false>(m.deck,m.seed,0,&all,1);
    }
};
using Mask=unsigned;
struct Branch {int child[30]={}; Mask letters=0;int head=-1;};
struct Anchors {
    vector<Branch> trie{1};
    vector<int> link;
    bool reverse;
    int len;
    Anchors(const Text &book,int n,bool rev):link(book.size(),-1),reverse(rev),len(n){
        for(int i=0;i+n<=int(book.size());++i){
            int node=0;
            for(int t=0;t<n;++t){
                int c=book[i+(rev?n-1-t:t)];
                if(!trie[node].child[c]){
                    trie[node].child[c]=trie.size();
                    trie[node].letters|=1u<<c;
                    trie.emplace_back();
                }
                node=trie[node].child[c];
            }
            link[i]=trie[node].head;trie[node].head=i;
        }
    }
    template<class Emit>void find(const Mask *ok,int t,int v,const Emit &emit)const{
        if(t==len){
            for(int i=trie[v].head;i!=-1;i=link[i])emit(i);
        }else for(Mask a=ok[reverse?len-1-t:t]&trie[v].letters;a;a&=a-1)
            find(ok,t+1,trie[v].child[__builtin_ctz(a)],emit);
    }
};
struct Book {
    const Text &src;
    int width,n,avail;
    bool rev;
    map<int,Anchors> dict;
    vector<int> stamp;
    int seq=0;
    Book(const Text &s,int w,int target,int full,bool reverse):
        src(s),width(w),n(target),avail(full),rev(reverse),stamp(s.size()){}
    vector<int> cuts(int k){
        vector<int> a;
        for(int j=0;j<=k+1;++j){
            int p=n*j/(k+1);
            if(rev && j<=k && j%2 && p>a.back()+1)--p;
            if(j)dict.try_emplace(p-a.back(),src,p-a.back(),rev);
            a.push_back(p);
        }
        return a;
    }
};
struct Conditional {
    Book &book;
    int k;
    const Model &m;
    const Text &wire;
    Budget budget{};
    I group_count=0,names=0,leaves=0,paths=0,queries=0;
    int longest=0;
    bool found=false;
    vector<int> part=book.cuts(k);
    vector<I> jump_states=jump_table(m.seed,83,book.n);
    int read[24]={};
    Mask ok[24]={},eq[30]={};
    bool diagonal(const U *s)const{
        int d[13],e[13];
        int n=book.n;
        fill(d,d+13,-100);
        d[6]=0;
        for(int cost=0;cost<=k;++cost){
            fill(e,e+13,-100);
            for(int shift=-cost;shift<=cost;++shift){
                int j=6+shift;
                int t=cost?max({d[j]+1,d[j-1],d[j+1]+1}):0;
                if(t<0 || t+shift<0)continue;
                while(t<n && ok[t]>>s[t+shift]&1)++t;
                if(t>=n)return true;
                e[j]=t;
            }
            copy(e,e+13,d);
        }
        return false;
    }
    bool bitcheck(const U *s)const{
        int n=book.n;
        Mask reach[5];
        for(int i=0;i<=k;++i)reach[i]=(1u<<(i+1))-1;
        for(int j=0;j<n+k;++j){
            Mask before=0;
            for(int t=0;t<=k;++t){
                auto old=reach[t];
                reach[t]=((old<<1)&eq[s[j]])|before|(before<<1);
                if(t)reach[t]|=reach[t-1]<<1;
                before=old;
            }
            if(reach[k]>>n&1)return true;
        }
        return false;
    }
    // Dropping an aligned character pays for one substitution. The
    // occupied union already fits the alphabet. No names for edited sites.
    bool exact(const U *s,int a,int b,int z,Key &key)const{
        if(a==book.n)return true;
        int letter=s[b],r=read[a],old=key[letter];
        if(old==r || (!old && find(key.begin(),key.end(),r)==key.end())){
            key[letter]=r;
            if(exact(s,a+1,b+1,z,key))return true;
            key[letter]=old;
        }
        return z && (exact(s,a+1,b,z-1,key)||exact(s,a,b+1,z-1,key)||exact(s,a+1,b+1,z-1,key));
    }
    void check(const Key &key) {
        ++paths;
        Key assigned{};
        Mask free=(1u<<book.width)-1,bySlot[83]={};
        fill(eq,eq+30,0);
        for(int l=0;l<book.width;++l)if(int r=key[l]/2){
            assigned[l]=r;
            bySlot[r]=1u<<l;
            free&=~(1u<<l);
        }
        for(int t=0;t<book.n;++t){
            Mask u=bySlot[read[t]];
            ok[t]=u?u:free;
            for(Mask z=ok[t];z;z&=z-1)eq[__builtin_ctz(z)]|=1u<<(t+1);
        }
        ++book.seq;
        for(int i=0;i<=k && !found;++i) {
            int t=part[i];
            book.dict.at(part[i+1]-t).find(ok+t,0,0,[&](int loc){
                for(int off=max(0,loc-t-k);off<=loc-t+k && off+book.avail<=int(book.src.size()) && !found;++off){
                    if((off && book.src[off-1]!=book.width-1)||book.stamp[off]==book.seq)continue;
                    book.stamp[off]=book.seq;
                    ++queries;
                    const U *s=book.src.data()+off;
                    if(!(book.rev?diagonal(s):bitcheck(s)))continue;
                    assert(diagonal(s) && bitcheck(s));
                    budget.join();
#ifdef EXHAUST
                    bool yes=enumerate_alignments(read,book.n,s,k,assigned);
                    assert(yes==exact(s,0,0,k,assigned));
                    if(yes)found=true;
#else
                    if(exact(s,0,0,k,assigned))found=true;
#endif
                }
            });
        }
    }
    template<bool rev,class State>
    void project(const State &d,I s,int t,int used,Deck &actions,const set<Key> &bindings){
        longest=max(t,longest);
        if(t==book.n){
            ++leaves;
            for(auto &key:bindings)if(!found)check(key);
            return;
        }
        int r;
        if constexpr(rev)r=d.pos[wire[t]];
        else r=find(d.begin(),d.end(),wire[t])-d.begin();
        if(!r || (!actions[r] && used==book.width))return;
        int old=actions[r];
        read[t]=r;
        for(int e=old?old-1:0;e<2 && !found;++e){
            budget.visit();
            actions[r]=1+e;
            auto x=d;
            I z=s;
            if constexpr(rev)x.step(r,e,83,m.extra,jump_states);
            else m.move(x,z,r,e);
            project<rev>(x,z,t+1,used+!old,actions,bindings);
            if(old || t+1==book.n)break; // terminal free ends are interchangeable for existence
        }
        actions[r]=old;
    }
    void run(const Groups &g){
        for(auto &[mask,keys]:g){
            int occupied=83-count(mask.begin(),mask.end(),0);
            if(occupied>book.width)continue;
            Deck active=mask;
            ++group_count;
            names+=keys.size();
            if(book.rev)project<true>(Inverse(m.deck),0,0,occupied,active,keys);
            else project<false>(m.deck,m.seed,0,occupied,active,keys);
            if(found)break;
        }
    }
};
int main(int argc,char **){
    string file,tag;
    int sep,avail,n,u,v;
    bool audit=argc>1;
    while(cin>>file>>sep>>avail>>n>>u>>v){
        auto text=readtext(file);
        Index index(text,u,sep,avail,audit);
        Book book(text,sep+1,v,avail,audit);
        while(n--){
            Model m{};m.n=83;
            cin>>tag>>m.seed>>m.extra;
            for(auto &x:m.deck){int j;cin>>j;x=j;}
            Text a(u),b(v);
            for(auto w:{&a,&b})for(auto &x:*w){int j;cin>>j;x=j;}
            assert(cin);
            One small{index,m,a};
            small.run();
            for(int j:{0,1}){
                if(j)for(auto &[mask,names]:small.groups[0])small.groups[1][mask].insert(names.begin(),names.end());
                Conditional rest{book,4-j,m,b};
                rest.budget.visits=small.b.visits;
                rest.run(small.groups[j]);
                cout<<tag<<"."<<j<<" "<<small.count[0]<<" "<<small.count[1]<<" "<<rest.budget.visits<<" "
                    <<rest.group_count<<" "<<rest.names<<" "<<rest.longest<<" "<<rest.leaves<<" "
                    <<rest.paths<<" "<<rest.queries<<" "<<rest.budget.joins<<" "<<rest.found<<endl;
            }
        }
    }
}
