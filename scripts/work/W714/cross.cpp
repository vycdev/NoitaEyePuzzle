#include "punctures.hpp"
#include <random>

// Drop the action coordinate and ignore unassigned holes. Precompute
// exclusions directly for each incompatible letter or slot. In parallel,
// use the ordinary posting lookup on records with the action bit cleared.
using Word=uint64_t;
struct Block {
    Word banned[30][83]={},all=0;
};
struct Conflict {
    vector<Block> pages;
    Conflict(const List &rows):pages((rows.size()+63)/64){
        for(int i=0;i<int(rows.size());++i){
            auto &p=pages[i/64];
            Word bit=Word(1)<<(i%64);
            p.all|=bit;
            for(int c=0;c<30;++c) if(int v=rows[i].key[c]){
                int r=v/2;
                for(int u=0;u<30;++u) if(c!=u) p.banned[u][r]|=bit;
                for(int s=1;s<83;++s) if(r!=s) p.banned[c][s]|=bit;
            }
        }
    }
    bool any(const Hit &y)const{
        for(auto &p:pages) {
            Word live=p.all;
            for(int j=29;j>=0 && live;--j) if(int v=y.key[j]) live&=~p.banned[j][v/2];
            if(live) return true;
        }
        return false;
    }
};
Hit strip(Hit x){
    for(auto &v:x.key) v&=~1;
    return x;
}
void check(){
    mt19937 rng(714);
    for(int trial=0;trial<128;++trial) {
        List rows;
        auto produce=[&](){
            Hit h{};
            vector<int> sites(82); iota(sites.begin(),sites.end(),1);
            shuffle(sites.begin(),sites.end(),rng);
            for(int j=0;j<30;++j) if(rng()%30<unsigned(1+trial%22))
                h.key[j]=2*sites[j]+rng()%2;
            return h;
        };
        for(int i=0;i<130;++i) rows.push_back(strip(produce()));
        Conflict conflict(rows);
        Directory index(rows);
        for(int k=0;k<64;++k){
            Hit h=produce();
            if(k==0){
                h=rows.back();
                for(auto &v:h.key) if(v) v^=1;
            }
            bool direct=false;
            for(auto &x:rows) {
                bool ok=true;
                for(int a=0;a<30;++a) if(x.key[a]) for(int b=0;b<30;++b) if(h.key[b])
                    if((a==b)!=(x.key[a]/2==h.key[b]/2)) ok=false;
                direct|=ok;
            }
            assert(k || direct);
            assert(conflict.any(h)==direct);
            assert(index.query(strip(h),[](auto &){return true;})==direct);
        }
    }
}
int main(int argc,char **argv){
    assert(argc==2);
    int reverse=stoi(argv[1]);
    check();
    auto menu=settings();
    for(int l=0;l<2;++l) {
        auto book=readtext(lang[l]);
        List rows[12];
        Budget budget[12];
        for(int p=0;p<2;++p) {
            Lookup words(book,p?20:24,spaceCode[l],64,reverse);
            for(int c=0;c<12;++c){
                auto &left=rows[c];
                Conflict conflict(left);
                Directory index(left);
                Counts counts;
                I support=0;
                Search(words,menu[c],excerpt(c,p),budget[c],counts,[&](auto &a,int){
                    if(!p){
                        left.push_back(strip(a.hit));
                        return;
                    }
                    bool hit=conflict.any(a.hit);
                    bool alternative=index.query(strip(a.hit),[&](const Hit &x){
                        budget[c].join();
                        assert(mergeable(x.key,strip(a.hit).key));
                        return true;
                    });
                    assert(hit==alternative);
                    support+=hit;
                });
                cout<<l<<' '<<c<<' '<<p<<' '<<budget[c].visits<<' '<<budget[c].joins<<' '<<support;
                counts.print();
                cout<<endl;
            }
        }
    }
}
