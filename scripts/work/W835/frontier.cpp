#include "core.hpp"
#include "../W714/relation.hpp"
#include <functional>

struct Input {
    Model m{};
    string tag;
    array<Text,2> wire{Text(64),Text(64)};
    void read(){
        m.n=83;
        cin>>tag>>m.seed>>m.extra;
        for(auto &c:m.deck){int j;cin>>j;c=j;}
        for(auto &w:wire)for(auto &c:w){int j;cin>>j;c=j;}
        assert(cin);
    }
};
struct Scan {
    const Library &lib;
    const Input &in;
    const vector<I> &states;
    Budget a{},b{};
    I probes=0,blocks=0;
    List gather(int k,int n){
        Forward f{in.m,lib,in.wire[k],a};
        auto x=f.collect(n);
        Backward g{in.m,lib,in.wire[k],b,states};
        auto y=g.collect(n);
        assert(f.log==g.log && x.size()==y.size());
        sort_hits(x);sort_hits(y);
        assert(equal(y.begin(),y.end(),x.begin(),same_hit));
        return x;
    }
    void replay(const Hit &x,const Hit &y,int n,bool separate)const{
        if(!separate)replay_pair(in.m,lib.book,x,y,in.wire,n,n,states);
        else {
            assert(why(x.key,y.key)!=1);
            for(int k:{0,1}){
                const Hit &h=k?y:x;
                replay_pair(in.m,lib.book,h,h,{in.wire[k],in.wire[k]},n,n,states);
            }
        }
    }
    using Refs=vector<const Hit*>;
    // Fixed letter order, reserving individual comparisons for positive
    // bits returned from the exact posting lists.
    bool posting(const Refs &x,const Refs &y,int k,
                 const function<void(const Hit&,const Hit&)> &verify){
        if(x.empty() || y.empty())return false;
        static const int freq[]={26,29,4,0,8,19,13,14,18,17,11,7,10,20,12,24,3,15,21,6,9,22,1,2,5,16,23,25,27,28};
        if(k==30 || x.size()*y.size()<4000000 || min(x.size(),y.size())<8){
            if(x.size()<y.size()){
                List v;
                for(auto t:x)v.push_back(*t);
                Directory idx(v);
                for(auto t:y){
                    ++probes;
                    if(idx.query(*t,[&](const Hit &u){verify(u,*t);return true;}))return true;
                }
            }else{
                List v;
                for(auto t:y)v.push_back(*t);
                Directory idx(v);
                for(auto t:x){
                    ++probes;
                    if(idx.query(*t,[&](const Hit &u){verify(*t,u);return true;}))return true;
                }
            }
            return false;
        }
        int l=freq[k];
        Refs lhs[166],rhs[166],nonempty;
        for(auto t:y){
            int r=t->key[l];
            rhs[r].push_back(t);
            if(r)nonempty.push_back(t);
        }
        if(posting(x,rhs[0],k+1,verify))return true;
        if(nonempty.empty())return false;
        for(auto t:x)lhs[t->key[l]].push_back(t);
        if(posting(lhs[0],nonempty,k+1,verify))return true;
        for(int i=2;i<166;++i)if(posting(lhs[i],rhs[i],k+1,verify))return true;
        return false;
    }
    bool check(List &left,List &right,int n,bool separate,bool direct=false){
        // W714 Directory indexing. Requiring the initial shared names as an
        // extra filter is valid only when both sides use the same end bits.
        int common=0;
        while(common<n && common<2 && !separate && in.wire[0][common]==in.wire[1][common])++common;
        map<int,List> xs,ys;
        Keys keys[2];
        for(int k:{0,1}) {
            List &src=k?right:left;
            auto &dst=k?ys:xs;
            for(auto h:src){
                if(separate)for(auto &x:h.key)x&=254;
                keys[k].push_back(h.key);
                dst[bucket(lib.book,h,common)].push_back(h);
            }
        }
        bool one=false;
        for(auto &[bucket_id,x]:xs){
            auto &y=ys[bucket_id];
            if(y.empty())continue;
            Refs u,v;
            for(auto &t:x)u.push_back(&t);
            for(auto &t:y)v.push_back(&t);
            one=posting(u,v,0,[&](const Hit &p,const Hit &q){
                a.join();
                assert(mergeable(p.key,q.key));
                auto full=[&](List &all,const Hit &h){
                    auto it=find_if(all.begin(),all.end(),[&](Hit t){
                        if(separate)for(auto &c:t.key)c&=254;
                        return same_hit(t,h);
                    });
                    assert(it!=all.end());
                    return *it;
                };
                replay(full(left,p),full(right,q),n,separate);
            });
            if(one)break;
        }
        Divide other{b};
        bool two=other.check(keys[0],keys[1]);
        blocks+=other.blocks;
        assert(one==two);
        if(direct) {
            bool yes=false;
            for(auto &u:left)for(auto &v:right)
                yes|=why(u.key,v.key)==0 || (separate && why(u.key,v.key)==2);
            assert(yes==one);
        }
        return one;
    }
    void run(int l,int h,bool plant){
        clock_t begin=clock();
        int strict=0,loose=0,last=0;
        set<int> offsets;
        I inside=0;
        Forward f{in.m,lib,in.wire[1],a};
        auto nop=[](int,const Forward &){};
        f.dfs(in.m.deck,in.m.seed,0,0,64,nop);
        Backward g{in.m,lib,in.wire[1],b,states};
        auto alt=[](int,int,const Backward &){};
        g.dfs(Inverse(in.m.deck),0,lib.first.size(),0,64,0,alt);
        assert(f.log==g.log);
        last=f.log.tally.last;
        if(last>=20){
            auto y=gather(1,20);
            for(auto &v:y)offsets.insert(v.off);
            for(int off:offsets)inside+=off>=l && off+20<=h;
        }
        for(int n=min(last,24);n && !strict;--n){
            List x=gather(0,n);
            if(x.empty())continue;
            List y=gather(1,n);
            cerr<<in.tag<<" n="<<n<<" sizes "<<x.size()<<" "<<y.size()<<" cpu "<<(clock()-begin)/double(CLOCKS_PER_SEC)<<endl;
            bool ok=check(x,y,n,false,plant);
            if(!loose && check(x,y,n,true,plant))loose=n;
            if(ok)strict=n;
        }
        assert(strict<=loose && (!plant || strict==24));
        cout<<in.tag<<" "<<strict<<" "<<loose<<" "<<last<<" "<<offsets.size()<<" "<<inside<<" "
            <<a.visits<<" "<<a.joins<<" "<<b.joins<<" "<<probes<<" "<<blocks<<endl;
    }
};
int main(){
    ios::sync_with_stdio(false);
    string file;
    int count,l,h;
    while(cin>>file>>l>>h>>count){
        auto book=readtext(file);
        vector<int> starts(count);
        for(auto &i:starts)cin>>i;
        Library lib(book,starts,64);
        int tasks;
        cin>>tasks;
        while(tasks--){
            Input in;
            in.read();
            auto states=jump_table(in.m.seed,83,64);
            Scan search{lib,in,states};
            search.run(l,h,file.find("practice")==0);
        }
    }
}
