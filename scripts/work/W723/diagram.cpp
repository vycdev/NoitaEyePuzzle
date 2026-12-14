// Existence of an immediate-abort suffix with arbitrary initial occupancy.
// Every site outside the suffix's acceptances may be supplied on entry.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <unordered_map>
#include <vector>
using namespace std;
using U=uint64_t;
using Mask=__uint128_t;
struct Limit {};
constexpr int P=2147483647;
struct Diagram {
    // Negative indices are never used. 0 and 1 are false and true.
    struct Node {int v,a,b;};
    vector<Node> nodes{{99,0,0},{99,1,1}};
    vector<int> spare;
    unordered_map<U,int> unique,cache;
    int peak=0,target=-1,collect=4000000;
    array<int,84> root{};
    long long allocated=0;
    static U key(int v,int a,int b) {
        return (U(v)<<48)|(U(a)<<24)|U(b);
    }
    int make(int v,int a,int b) {
        if(a==b) return a;
        assert(v<nodes[a].v && v<nodes[b].v);
        U k=key(v,a,b);
        auto it=unique.find(k);
        if(it!=unique.end()) return it->second;
        if(unique.size()>=8000000) throw Limit{};
        int j=int(nodes.size());
        if(!spare.empty()) {
            j=spare.back();
            spare.pop_back();
            nodes[j]={v,a,b};
        } else nodes.push_back({v,a,b});
        unique.emplace(k,j);
        ++allocated;
        peak=max(peak,int(unique.size()));
        return j;
    }
    void mark(int j,vector<bool>& live) {
        if(j<2 || live[j]) return;
        live[j]=true;
        mark(nodes[j].a,live);
        mark(nodes[j].b,live);
    }
    void gc() {
        cache.clear();
        vector<bool> live(nodes.size());
        for(int j:root) mark(j,live);
        for(auto it=unique.begin();it!=unique.end();) {
            if(live[it->second]) ++it;
            else {spare.push_back(it->second);it=unique.erase(it);}
        }
        collect=min(8000000,int(unique.size())+2000000);
    }
    // Before reaching target combine an acceptance and a duplicate
    // successor. At target, X_r=1 leaves only the duplicate successor.
    // After target the two suffixes are combined by ordinary union.
    int apply(int a,int b,bool before) {
        if(!before) {
            if(!a || a==b) return b;
            if(!b) return a;
            if(a==1 || b==1) return 1;
            if(a>b) swap(a,b);
        } else if(b==1 || !(a||b)) return b;
        U k=key(int(before),a,b);
        auto it=cache.find(k);
        if(it!=cache.end()) return it->second;
        Node x=nodes[a],y=nodes[b];
        int j=min(x.v,y.v),dest;
        if(before && j>=target) {
            int u=x.v==target?x.b:a;
            int v=y.v==target?y.b:b;
            dest=make(target,apply(u,v,false),v);
        } else {
            int l=apply(x.v==j?x.a:a,y.v==j?y.a:b,before);
            int h=apply(x.v==j?x.b:a,y.v==j?y.b:b,before);
            dest=make(j,l,h);
        }
        if(cache.size()>4000000) cache.clear();
        cache.emplace(k,dest);
        return dest;
    }

    int step(int d,int n,int c,int r,int variable) {
        cache.clear();
        if(int(unique.size())>=collect) gc();
        int a=d==c?1:d<c?0:root[(d-c)%84];
        int b=(r && d>n-r)?root[(d-n+r)%84]:0;
        target=variable;
        int v=d<c?0:!r?(d==c?0:a):apply(a,b,true);
        return root[d%84]=v;
    }
    bool evaluate(int j,Mask set) const {
        while(j>1) {
            auto t=nodes[j];
            j=((set>>t.v)&1)?t.b:t.a;
        }
        return j;
    }
    Mask missing(int j,const vector<int>& order) const {
        assert(j);
        Mask f=0;
        // Set every available bit to one unless that would force false.
        while(j>1) {
            auto t=nodes[j];
            if(t.b) j=t.b;
            else {f|=Mask(1)<<order[t.v];j=t.a;}
        }
        return f;
    }
};

int tiny() {
    int checks=0;
    for(int n:{3,4}) {
        int length=n==3?7:6,m=1;
        for(int i=0;i<length;i++) m*=n;
        for(int k=0;k<m;k++) for(int c:{n-1,n}) {
            vector<int> r(length+1);
            Diagram g;
            for(int d=1,v=k;d<=length;d++,v/=n) {
                r[d]=v%n;
                int root=g.step(d,n,c,r[d],r[d]);
                for(int set=0;set<(1<<(n-1));set++) {
                    bool ok=false;
                    for(int start=set;start<(1<<(n-1));start++) if((set&start)==set) {
                        int t=d,seen=start*2;
                        while(t>0) {
                            int x=r[t];
                            if(seen&(1<<x)) t-=n-x;
                            else {
                                t-=c;
                                if(x) {
                                    seen|=1<<x;
                                    if(!t && seen==(1<<n)-2) ok=true;
                                }
                            }
                        }
                    }
                    assert(g.evaluate(root,2*set)==ok);
                    ++checks;
                }
                if(d==4) g.gc();
            }
        }
    }
    return checks;
}

int main() {
    cerr<<"tiny "<<tiny()<<endl;
    int n=83,H=65536;
    vector<int> tape(H+1),r(H+1),order;
    tape[0]=234899046;
    for(int d=1;d<=H;d++) {
        tape[d]=int(1407677000LL*tape[d-1]%P);
        for(int i=82;i && d>=83-i;i--) if(int64_t(2)*tape[d-83+i]*i<P) {
            r[d]=i;
            if(find(order.begin(),order.end(),i)==order.end()) order.push_back(i);
            break;
        }
    }
    assert(order.size()==82);
    for(int mode=0;mode<2;mode++) {
        auto before=clock();
        vector<int> vars=order,rank(83);
        if(!mode) sort(vars.begin(),vars.end());
        for(int j=0;j<82;j++) rank[vars[j]]=j;
        for(int c:{82,83}) {
            Diagram g;
            int oldest=0,limit=0,active=0;
            Mask missing=0;
            string status="complete";
            try {
                for(int d=1;d<=H;d++) {
                    if(double(clock()-before)/CLOCKS_PER_SEC>=598) {status="timeout";break;}
                    int u=g.step(d,n,c,r[d],rank[r[d]]);
                    if(u) {
                        oldest=d;
                        missing=g.missing(u,vars);
                        ++active;
                    }
                    limit=d;
                    if(c==83 && d%5000==0) cerr<<mode<<" "<<d<<" "<<g.peak<<" "<<g.unique.size()<<endl;
                    if(oldest && d-oldest>=c) break;
                }
            } catch(Limit&) {status="node_cap";}
            if(c==82) assert(oldest==492 && active==6);
            cout<<mode<<" "<<c<<" "<<status<<" "<<limit<<" "<<oldest<<" "<<active<<" "
                <<g.peak<<" "<<g.allocated<<" "<<double(clock()-before)/CLOCKS_PER_SEC;
            for(int i=1;i<=82;i++) if((missing>>i)&1) cout<<" "<<i;
            cout<<endl;
        }
    }
}
