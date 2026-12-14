#pragma once
#include "data.hpp"

// Pairwise phase relaxation for W740. Three shapes:
// compact 30 (contains compact 27), spread 27, spread 30.
struct Triple {
    Bits set[3]{};
};
struct Shape {
    int n,mult,width;
    std::vector<int> C;
};
struct Difference {
    int n;
    Shape form[3];
    Triple delta[82],points[82],full;
    Difference(int n=82):n(n) {
        if(n==82){
            form[0]={82,1,59,{}};
            form[1]={82,55,53,{}};
            form[2]={41,15,29,{}};
            for(int j=0;j<30;++j){
                form[0].C.push_back(j);
                if(j<27)form[1].C.push_back(j*82/27);
                form[2].C.push_back(j*82/30);
            }
        } else {
            assert(n==4);
            form[0]={4,1,1,{0}};
            form[1]={4,1,3,{0,1}};
            form[2]={2,1,1,{0,2}};
        }
        for(int i=0;i<3;++i){
            const auto &s=form[i];
            full.set[i]=bit(n)-1;
            for(int d=0;d<n;++d){
                for(int a:s.C)for(int b:s.C)
                    delta[d].set[i]|=bit((d+n-a+b)%n);
                points[d].set[i]=bit((s.mult*d)%s.n);
            }
            // Verify that C-C is precisely an interval in the projected
            // cycle, including every lift in the 2-to-1 case.
            assert(s.width%2==1);
            for(int d=0;d<n;++d) {
                int v=s.mult*d%s.n;
                assert(bool(delta[0].set[i]&bit(d))==
                       (std::min(v,s.n-v)<=s.width/2));
            }
        }
    }
};

// First traversal. Build forward reachable nodes by ending row. Every
// event stores its z. Equal mode and equal z give identical futures.
namespace graph {
struct Event {
    int z, prev, link;
};
struct Layer {
    int count=0;
    Event e[164];
    int add(int v){
        int k=count++;
        assert(count<=164);
        e[k]={v,-1,-1};
        return k;
    }
};
struct Wire {
    Layer layer[137];
    int len;
    void build(const Byte *y,int l,const Table &b,int n){
        len=l;
        for(int t=0;t<l;++t)layer[t].count=0;
        for(int mode=0;mode<2;++mode){
            int lo=0,hi=n;
            for(int t=0;t<l;++t){
                auto &cur=layer[t];
                int begin=cur.count;
                int idx[82];
                std::fill_n(idx,n,-1);
                for(int i=lo;i<hi;++i){
                    int r=t?(mode?layer[t-1].e[i].z:y[t-1]):i;
                    int z=b[r][y[t]];
                    if(idx[z]<0)idx[z]=cur.add(z);
                    auto &v=cur.e[idx[z]];
                    if(t){
                        layer[t-1].e[i].link=v.prev;
                        v.prev=i;
                    }
                }
                lo=begin;hi=cur.count;
            }
        }
    }
};
struct Check {
    const Difference &cfg;
    Timer &timer;
    int pending;
    // At a split, each pair of parent choices is tried. The shift offset
    // must work for the whole aligned interval.
    void visit(const Layer *a,const Layer *b,int i,int j,int t,Triple allowed){
        while(true){
            timer.step();
            const auto &u=a[t].e[i], &v=b[t].e[j];
            int d=u.z-v.z;
            if(d<0)d+=cfg.n;
            const auto &m=cfg.delta[d];
            Bits valid=0;
            for(int k=0;k<3;++k) valid|=(allowed.set[k]&=m.set[k]);
            if(!valid)return;
            if(!t){
                for(int k=0;k<3;++k)if(allowed.set[k])pending&=~(1<<k);
                return;
            }
            i=u.prev;j=v.prev;--t;
            assert(i>=0&&j>=0);
            if(a[t].e[i].link<0&&b[t].e[j].link<0)continue;
            for(int p=i;p>=0&&pending;p=a[t].e[p].link)
                for(int q=j;q>=0&&pending;q=b[t].e[q].link){
                    for(int k=0;k<3;++k)if(!(pending>>k&1))allowed.set[k]=0;
                    visit(a,b,p,q,t,allowed);
                }
            return;
        }
    }
    int fits(const Wire &a,const Wire &b,int lag,int want){
        int l=std::min(a.len-lag,b.len);
        if(l<=0)return want;
        pending=want;
        const Layer *x=a.layer+lag,*y=b.layer;
        Triple allowed=cfg.full;
        for(int i=0;i<x[l-1].count&&pending;++i)
            for(int j=0;j<y[l-1].count&&pending;++j){
                for(int k=0;k<3;++k)if(!(pending>>k&1))allowed.set[k]=0;
                visit(x,y,i,j,l-1,allowed);
            }
        return want^pending;
    }
};
}

// Second traversal. Simulate all reset choices, searching each row by
// linear scan. Sort the resulting whole traces from the last digit back.
namespace gaps {
struct Wire {
    int len,total;
    Panel path[164];
    std::array<Byte,164> end[137],digit[137];
    void build(const Byte *y,int l,const Table &q,int n){
        len=l;
        for(int h=0;h<2*n;++h){
            int r=h%n;
            for(int t=0;t<l;++t){
                int z=std::find(q[r].begin(),q[r].begin()+n,y[t])-q[r].begin();
                assert(z<n);
                path[h][l-1-t]=z;
                r=h>=n?z:y[t];
            }
        }
        auto less=[l](const Panel &x,const Panel &y){return std::memcmp(x.data(),y.data(),l)<0;};
        auto eq=[l](const Panel &x,const Panel &y){return !std::memcmp(x.data(),y.data(),l);};
        std::sort(path,path+2*n,less);
        total=std::unique(path,path+2*n,eq)-path;
        for(int t=0;t<l;++t){
            for(int i=total-1;i>=0;--i){
                digit[t][i]=path[i][l-1-t];
                end[t][i]=(i+1==total||digit[t][i]!=digit[t][i+1])?i+1:end[t][i+1];
            }
        }
    }
};
// A translate of an interval of width w covers the observed points iff
// there is a circular run of n-w empty positions. Double the run length
// then overlap the two largest powers of two to test the exact length.
inline bool gap(Bits occupied,const Shape &s){
    Bits blank=(bit(s.n)-1)^occupied;
    int target=s.n-s.width;
    int k=1;
    for(;k*2<=target;k*=2)
        blank&=((blank<<k)|(blank>>(s.n-k)));
    int r=target-k;
    return bool(blank&((blank<<r)|(blank>>(s.n-r))));
}
struct Check {
    const Difference &cfg;
    Timer &timer;
    int pending;
    void visit(const Wire &a,const Wire &b,int lag,int t,int lo,int hi,int p,int q,Triple seen){
        while(true){
            timer.step();
            int x=t+lag;
            int next=std::min(hi,int(a.end[x][lo]));
            int stop=std::min(q,int(b.end[t][p]));
            if(next<hi||stop<q){
                for(int i=lo;i<hi&&pending;i=a.end[x][i])
                    for(int j=p;j<q&&pending;j=b.end[t][j])
                        visit(a,b,lag,t,i,std::min(hi,int(a.end[x][i])),
                              j,std::min(q,int(b.end[t][j])),seen);
                return;
            }
            int v=int(a.digit[x][lo])-int(b.digit[t][p]);
            if(v<0)v+=cfg.n;
            const auto &which=cfg.points[v];
            for(int k=0;k<3;++k)seen.set[k]|=which.set[k];
            if(!(t%8)||t==1){
                int can=0;
                for(int k=0;k<3;++k)
                    if((pending>>k&1)&&gap(seen.set[k],cfg.form[k]))can|=1<<k;
                if(!can)return;
                if(!t){pending&=~can;return;}
            }
            --t;
        }
    }
    int fits(const Wire &a,const Wire &b,int lag,int want){
        pending=want;
        int t=std::min(a.len-lag,b.len)-1;
        if(t<0)return want;
        visit(a,b,lag,t,0,a.total,0,b.total,{});
        return want^pending;
    }
};
}
