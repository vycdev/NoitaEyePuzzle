#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <set>
using namespace std;
namespace gap {
using U=unsigned char;
using Deck=array<U,83>;
struct Node {int first=0,next=0;U code=0;};
struct Trie {
    vector<Node> nodes;
    int N,cut;
    Trie(const U *book,const int *starts,int size,int a,int N,int c,int route):N(N),cut(c) {
        nodes.reserve(1+size*N);
        nodes.emplace_back();
        for(int j=0;j<size;++j){
            int seen[30]{},k=0,v=0;
            for(int t=0;t<N;t++) {
                int x=book[starts[j]+t+(t>=cut?4:0)],code;
                if(x==a-1) code=65;
                else if(route){
                    code=seen[x]?1+t-seen[x]:0;
                    seen[x]=1+t;
                } else {
                    if(!seen[x]) seen[x]=++k;
                    code=seen[x];
                }
                int u=edge(v,code);
                if(!u) {
                    u=nodes.size();
                    int prior=nodes[v].first;
                    nodes.push_back({0,prior,U(code)});
                    nodes[v].first=u;
                }
                v=u;
            }
        }
    }
    int edge(int v,int code)const{
        for(int u=nodes[v].first;u;u=nodes[u].next) if(nodes[u].code==code) return u;
        return 0;
    }
};
struct Timeout{};
struct Work {
    const Trie &tr;
    const U *wire;
    int n,mx=0;
    double end;
    uint64_t visits=0;
    void tick(int t){
        if(((++visits)&65535)==0 && double(clock())/CLOCKS_PER_SEC>=end) throw Timeout{};
        mx=max(mx,t);
    }
};
struct Inverse {
    Work &z;
    int step[2],used[83]{},which[83]{};
    Deck back{},shift[257]{};
    vector<Deck> jump;
    Inverse(Work &z,const U *s,const U *q,int d,int e):z(z),step{d,e}{
        for(int i=0;i<z.n;i++){back[q[i]]=i;shift[128][i]=i;}
        for(int k=1;k<=128;k++) for(int i=0;i<z.n;i++){
            shift[128+k][s[i]]=shift[127+k][i];
            shift[128-k][i]=s[shift[129-k][i]];
        }
        // Split a four-update string into runs of powers separated by spaces.
        generate(4,shift[128]);
    }
    void generate(int left,const Deck &perm){
        for(int length=0;length<=left;length++){
            for(int n=0;n<=length;n++){
                int h=(length-n)*step[0]+n*step[1];
                Deck out{};
                for(int i=0;i<z.n;i++) out[i]=shift[128+h][perm[i]];
                if(length==left) jump.push_back(out);
                else {
                    for(int i=0;i<z.n;i++) out[i]=back[out[i]];
                    generate(left-length-1,out);
                }
            }
        }
    }
    bool visit(int t,int node,const Deck &pos,int phase,int count,int space,bool done){
        z.tick(t);
        if(t==z.tr.N) return true;
        auto &p=shift[128+phase];
        if(!done && t==z.tr.cut){
            for(auto &g:jump){
                Deck next{};
                for(int i=t;i<z.tr.N;i++) next[i]=g[p[pos[i]]];
                if(visit(t,node,next,0,count,space,true)) return true;
            }
            return false;
        }
        int r=p[pos[t]];
        if(r==space || (space<0 && !used[r])){
            if(int u=z.tr.edge(node,65)){
                Deck next{};
                for(int i=t+1;i<z.tr.N;i++) next[i]=back[p[pos[i]]];
                if(visit(t+1,u,next,0,count,r,done)) return true;
            }
        }
        if(r==space) return false;
        if(used[r]){
            int u=z.tr.edge(node,used[r]);
            return u && visit(t+1,u,pos,phase+which[r],count,space,done);
        }
        if(int u=z.tr.edge(node,count+1)){
            used[r]=count+1;
            for(int d:step){
                which[r]=d;
                if(visit(t+1,u,pos,phase+d,count+1,space,done)) return true;
            }
            used[r]=0;
        }
        return false;
    }
};
#include "blocks.hpp"
struct Literal {
    Work &z;
    int last[83]{},what[83]{},sep=-1;
    Deck g[3]{};
    set<Deck> menu;
    Literal(Work &z,const U *s,const U *q,int d,int e):z(z){
        for(int j=0;j<z.n;j++){
            g[2][j]=q[j];
            for(int k=0;k<2;k++){
                int v=j,delta=k?e:d;
                for(int i=0;i<abs(delta);++i) v=delta<0?find(s,s+z.n,v)-s:s[v];
                g[k][j]=v;
            }
        }
        for(int code=0;code<81;code++){
            Deck act{};
            for(int i=0;i<z.n;++i){
                int r=i,u=code;
                for(int t=0;t<4;t++){r=g[u%3][r];u/=3;}
                act[i]=r;
            }
            menu.insert(act);
        }
    }
    bool visit(int j,int v,const Deck &deck,bool jumped){
        z.tick(j);
        if(j==z.tr.N) return true;
        if(j==z.tr.cut && !jumped) {
            for(auto &m:menu){
                Deck next{};
                for(int h=0;h<z.n;h++) next[h]=deck[m[h]];
                if(visit(j,v,next,true)) return true;
            }
            return false;
        }
        int r=find(deck.begin(),deck.begin()+z.n,z.wire[j+(jumped?4:0)])-deck.begin();
        int old=last[r];
        if(r!=sep){
            if(int u=z.tr.edge(v,old?j+1-old:0)){
                last[r]=j+1;
                int a=old?what[r]:0,b=old?a:1;
                for(int h=a;h<=b;h++){
                    what[r]=h;
                    Deck next{};
                    for(int i=0;i<z.n;i++) next[i]=deck[g[h][i]];
                    if(visit(j+1,u,next,jumped)) return true;
                }
                last[r]=old;
            }
        }
        if(r==sep || (sep<0 && !old)){
            if(int u=z.tr.edge(v,65)){
                int saved=sep; sep=r;
                Deck next{};
                for(int i=0;i<z.n;i++) next[i]=deck[g[2][i]];
                if(visit(j+1,u,next,jumped)) return true;
                sep=saved;
            }
        }
        return false;
    }
};
}
using namespace gap;
extern "C" Trie *index_gap(const U *book,const int *starts,int size,int a,int N,int cut,int route){
    return new Trie(book,starts,size,a,N,cut,route);
}
extern "C" void drop_gap(Trie *t){delete t;}
extern "C" int edit(Trie *t,const U *b,const U *s,const U *q,int n,int d,int e,const U *wire,int route,
                    uint64_t *stats,double left){
    Work z{*t,wire,n,0,double(clock())/CLOCKS_PER_SEC+left};
    try {
        Deck start{};
        if(!route){
            Inverse run(z,s,q,d,e);
            for(int i=0;i<t->N;++i) start[i]=find(b,b+n,wire[i+4*(i>=t->cut)])-b;
            run.visit(0,0,start,0,0,-1,false);
            stats[1]=run.jump.size();
        } else if(route==1) {
            BlockWalk run(z,b,s,q,d,e);
            if(t->N<=28) run.walk(0,0,uint64_t(0),false);
            else run.walk(0,0,Wide(0),false);
            stats[1]=run.jumps.size();
        } else {
            Literal replay(z,s,q,d,e);
            copy_n(b,n,start.data());
            replay.visit(0,0,start,false);
            stats[1]=replay.menu.size();
        }
    } catch (Timeout &){return -1;}
    stats[0]=z.visits;
    return z.mx;
}
