#include "core.hpp"
#include <memory>

// Relative draw offset q is measured from the beginning of the original
// deal. The compiler builds physical and inverse routes separately.
constexpr int L=32,Max=83+6806+L*82;
using Trace=array<U,L>;
#ifdef POSITION
Deck dest[Max+1][2][83];
#else
Deck draw[Max+1];
#endif
void setup(){
#ifdef POSITION
    auto v=jump_table(S,83,Max/82+2);
    for(int q=0;q<=Max-82;++q)for(int e:{0,1})for(int r=1;r<=82;++r){
        Deck &d=dest[q][e][r];
        iota(d.begin(),d.end(),0);
        int size=e?83-r:r, lo=e?r:1;
        // Working backwards through the swaps gives the final positions
        // of original slots. Include the read/top swap last in this map.
        for(int i=1;i<size;++i){
            auto product=i*v[q+size-i];
            int j=product/P+((product%P)*2>P);
            swap(d[lo+i],d[lo+j]);
        }
        swap(d[0],d[r]);
    }
#else
    I s=S;
    for(int q=1;q<=Max;++q){
        s=s*G%P;
        for(int i=1;i<=81 && q+i<=Max;++i)
            draw[q+i][i]=(s*i+P/2)/P;
    }
#endif
}

struct Branch {
    int first=0,link=0;
    U letter=0,books=0;
};
struct Tree {
    vector<Branch> nodes{1};
    int get(int k,int a)const{
        for(int j=nodes[k].first;j;j=nodes[j].link)if(nodes[j].letter==a)return j;
        return 0;
    }
    void add(const Text &book,int start,int lang){
        int seen[30]={},k=0;
        for(int t=1;t<=L;++t){
            int &v=seen[book[start+t-1]];
#ifdef POSITION
            if(!v)v=t;
            int edge=v;
#else
            int edge=v?t-v:0;
            v=t;
#endif
            int u=get(k,edge);
            if(!u) {
                u=nodes.size();
                nodes.push_back({0,nodes[k].first,U(edge),0});
                nodes[k].first=u;
            }
            k=u;
            nodes[k].books|=1<<lang;
        }
    }
};
struct Totals {
    uint64_t hash=0;
    I visits=0,dead=0;
    int best[4]={};
    array<int,L+1> counts{},fixed{};
    void enter(int t,int q,int r,int e,int languages,bool strict) {
        if(++visits>50000000)throw 1;
        hash=hash*1000000007+((((uint64_t(q)*83+r)*2+e)*4+languages)*2+strict);
        ++counts[t];
        fixed[t]+=strict;
        if(languages&1) {
            best[0]=max(best[0],t);
            if(strict)best[1]=max(best[1],t);
        }
        if(languages&2) {
            best[2]=max(best[2],t);
            if(strict)best[3]=max(best[3],t);
        }
    }
};
struct Walk {
    const Tree &trie;
    Trace wire;
    int extra;
    int mark[83]={},bits[83]={};
    Totals out{};
#ifdef POSITION
    void walk(Trace d,int v,int t,int q,bool strict){
        int r=d[t];
        int old=mark[r];
        int w=trie.get(v,old?old:t+1);
        if(!r || !w){++out.dead;return;}
        if(!old)mark[r]=t+1;
        for(int e=0;e<=1;++e){
            if(!old)bits[r]=e;
            bool keep=strict && bits[r]==e;
            int next=q+(e?82-r:r-1)+extra;
            out.enter(t+1,next,r,e,trie.nodes[w].books,keep);
            if(t+1<L){
                auto &map=dest[q][e][r];
                Trace x=d;
                for(int i=t+1;i<L;++i)x[i]=map[d[i]];
                walk(x,w,t+1,next,keep);
            }
        }
        mark[r]=old;
    }
    void run(const Deck &d,int q){
        Trace x;
        for(int t=0;t<L;++t)x[t]=find(d.begin(),d.end(),wire[t])-d.begin();
        walk(x,0,0,q,true);
    }
#else
    void walk(const Deck &d,int v,int t,int q,bool strict){
        int r=find(d.begin(),d.end(),wire[t])-d.begin();
        int old=mark[r];
        int w=trie.get(v,old?t+1-old:0);
        if(!w || !r){++out.dead;return;}
        mark[r]=t+1;
        for(int e:{0,1}){
            if(!old)bits[r]=e;
            int low=e?r:1,high=e?82:r;
            int last=q+high-low+1;
            int next=last-1+extra;
            bool keep=strict && (!old || e==bits[r]);
            out.enter(t+1,next,r,e,trie.nodes[w].books,keep);
            if(t+1<L){
                Deck a=d;
                swap(a[0],a[r]);
                for(int j=high-low;j>0;--j)swap(a[low+j],a[low+draw[last][j]]);
                walk(a,w,t+1,next,keep);
            }
        }
        mark[r]=old;
    }
    void run(const Deck &d,int q){walk(d,0,0,q,true);}
#endif
};
int main(){
    ios::sync_with_stdio(false);
    clock_t start=clock();
    setup();
    Tree lib;
    lib.nodes.reserve(6000000);
    for(int i=0;i<2;++i){
        auto b=readtext(lang[i]);
#ifdef POSITION
        int n;
        cin>>n;
        while(n--){int off;cin>>off;lib.add(b,off,i);}
#else
        for(int j=0;j+64<=(int)b.size();++j)if(!j || b[j-1]==spaceCode[i])lib.add(b,j,i);
#endif
    }
    struct Task {string tag;Deck d;Trace w;int extra,lo,hi;};
    int cases;
    cin>>cases;
    vector<Task> inputs(cases);
    for(auto &c:inputs){
        cin>>c.tag>>c.extra>>c.lo>>c.hi;
        for(auto &v:c.d){int i;cin>>i;v=i;}
        for(auto &v:c.w){int i;cin>>i;v=i;}
        assert(cin && c.hi<=6889);
    }
    for(int off=0;;++off){
        bool active=false;
        for(auto &c:inputs)if(c.lo+off<=c.hi){
            active=true;
            Walk w{lib,c.w,c.extra};
            w.run(c.d,c.lo+off);
            auto &a=w.out;
            uint64_t check=0;
            for(int j=1;j<=L;++j)check=check*257+a.counts[j]*131+a.fixed[j];
            cout<<c.tag<<" "<<off<<" "<<a.visits<<" "<<a.dead<<" "<<a.hash<<" "<<check;
            for(int k:a.best)cout<<" "<<k;
            cout<<'\n';
        }
        if(!active)break;
        if(off%64==0){
            double cpu=double(clock()-start)/CLOCKS_PER_SEC;
            cout.flush();
            cerr<<"through "<<off<<" at "<<cpu<<" CPU s"<<endl;
            if(cpu>1180)break;
        }
    }
    cerr<<"total "<<double(clock()-start)/CLOCKS_PER_SEC<<endl;
}
