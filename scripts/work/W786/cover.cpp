// Cover the ranks by 27 triples and an unrestricted singleton. Cross-check
// with affine substitution over GF(3) and independently built row constraints.
#ifdef NDEBUG
#error These proofs require assertions
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Byte=unsigned char;
using T=array<int,3>;
constexpr int N=82, Z=82;
int n;
T perm[6],inv[6];
int comp[6][6],rev[6];
struct Obs {int r=-1,s=0;};
struct Eq {int x,y; int p;}; // T(y)=p(T(x))
struct Event {int a,b; Obs o;};
vector<Event> ev;
Obs mat[N][N];
vector<Eq> paired[N][N];
struct Group {T members; vector<Eq> eq;};
vector<Group> triples;
int supplied[N];
int nodes, leaves, root_count;
double deadline;
struct Limit {};
double now(){return double(clock())/CLOCKS_PER_SEC;}

void init(){
    T a={0,1,2};
    for(int i=0;i<6;i++){
        perm[i]=a;
        for(int u=0;u<3;u++)inv[i][a[u]]=u;
        next_permutation(a.begin(),a.end());
    }
    for(int i=0;i<6;i++){
        rev[i]=int(find(perm,perm+6,inv[i])-perm);
        for(int j=0;j<6;j++){
            T out;
            for(int u=0;u<3;u++)out[u]=perm[i][perm[j][u]];
            comp[i][j]=int(find(perm,perm+6,out)-perm);
        }
    }
}

struct Forest {
    Byte par[N],trans[N],dom[N],size[N];
    Forest(){
        for(int i=0;i<n;i++)par[i]=i,trans[i]=0,dom[i]=7,size[i]=1;
    }
    pair<int,int> locate(int x) const {
        int f=0;
        while(par[x]!=x){f=comp[f][trans[x]];x=par[x];}
        return {x,f};
    }
    bool fix(int x,int value){
        auto [u,f]=locate(x);
        dom[u]&=1<<inv[f][value];
        return dom[u];
    }
    bool link(Eq q){
        auto [a,f]=locate(q.x);
        auto [b,g]=locate(q.y);
        int h=comp[rev[g]][comp[q.p][f]];
        if(a!=b){
            if(size[a]<size[b])swap(a,b),h=rev[h];
            par[b]=a;trans[b]=h;size[a]+=size[b];
        }
        int keep=0;
        for(int c=0;c<3;c++){
            int y=perm[h][c];
            if((a==b ? y==c : (dom[b]>>y)&1)) keep|=1<<c;
        }
        dom[a]&=keep;
        return dom[a];
    }
};

// For the second route h(x)=slope*T(x)+offset. Eagerly substitute one
// free ternary variable into all expressions when imposing an equality.
struct Linear {
    Byte var[N],slope[N],offset[N];
    Linear(){for(int r=0;r<n;r++)var[r]=r,slope[r]=1,offset[r]=0;}
    void replace(int x,int a,int y,int b){
        for(int i=0;i<n;i++)if(var[i]==x){
            var[i]=y;offset[i]=(offset[i]+slope[i]*b)%3;slope[i]=slope[i]*a%3;
        }
    }
    bool fix(int x,int value){
        if(!slope[x])return offset[x]==value;
        replace(var[x],0,Z,(value+3-offset[x])*slope[x]%3);
        return true;
    }
    bool link(Eq q){
        int x=q.x,y=q.y;
        int a=(perm[q.p][1]+3-perm[q.p][0])%3;
        int b=perm[q.p][0];
        int u=a*slope[x]%3, v=slope[y];
        int k=(a*offset[x]+b+3-offset[y])%3; // v*Y-u*X = k
        if(var[x]==var[y]){
            int coef=(v+3-u)%3;
            if(!coef)return k==0;
            replace(var[x],0,Z,k*coef%3);
        }else if(!v){
            assert(u);
            replace(var[x],0,Z,(3-k)*u%3);
        }else replace(var[y],u*v%3,var[x],k*v%3);
        return true;
    }
};

template<bool second> Eq equality(Obs x,Obs y){
    if constexpr(!second)return {x.r,y.r,comp[y.s][rev[x.s]]};
    T order;
    for(int a=0;a<3;a++){
        int h=0;
        while(perm[x.s][h]!=a)h++;
        order[a]=perm[y.s][h];
    }
    return {x.r,y.r,int(find(perm,perm+6,order)-perm)};
}
template<bool second> void append(vector<Eq>& out,Obs a,Obs b){
    if(a.r>=0 && b.r>=0)out.push_back(equality<second>(a,b));
}
template<bool second> void rules(Group &g){
    T a=g.members;
    auto &list=g.eq;
    if constexpr(!second){
        for(int u=0;u<3;u++)for(int v=u+1;v<3;v++){
            auto &extra=paired[a[u]][a[v]];
            list.insert(list.end(),extra.begin(),extra.end());
        }
        Obs first;
        for(int x:a)for(int y:a)if(mat[x][y].r>=0){
            append<false>(list,first,mat[x][y]);first=mat[x][y];
        }
    }else{
        // In the transposed matrix map all three indices to a single
        // bucket. Check the column, row and common intersection together.
        Obs square;
        for(int z=0;z<n;z++){
            Obs row,col;
            bool inside=z==a[0] || z==a[1] || z==a[2];
            for(int x:a){
                if(mat[z][x].r>=0){
                    Obs &p=inside?square:row;
                    append<true>(list,p,mat[z][x]);p=mat[z][x];
                }
                if(!inside && mat[x][z].r>=0){
                    append<true>(list,col,mat[x][z]);col=mat[x][z];
                }
            }
        }
    }
}

template<typename S,bool second> bool block(S& state,T a,T b){
    Obs prev;
    for(int x:a)for(int y:b){
        auto o=mat[x][y];
        if(o.r<0)continue;
        if(prev.r>=0 && !state.link(equality<second>(prev,o)))return false;
        prev=o;
    }
    return true;
}
template<typename S> bool orient(S &st,T ranks,T values){
    for(int i=0;i<3;i++)if(!st.fix(ranks[i],values[i]))return false;
    return true;
}
template<typename S> bool possible(const S &st,T ranks){
    for(T order:perm){S w=st;if(orient(w,ranks,order))return true;}
    return false;
}
int assigned[N],tags[N];
bool accept(int singleton){
    // A relaxed leaf need not admit attachment of the spare.
    leaves++;
    int old=assigned[singleton];
    for(int owner=0;owner<n/3;owner++) for(int tag=0;tag<3;tag++){
        int table[27][27]={};
        assigned[singleton]=owner;tags[singleton]=tag;
        bool ok=true;
        for(auto e:ev){
            int &v=table[assigned[e.a]][assigned[e.b]];
            int h=1+inv[e.o.s][tags[e.o.r]];
            if(v && v!=h){ok=false;break;}
            v=h;
        }
        if(ok){
            int bank[27][3]={};
            for(int i=0;i<n;i++)if(i!=singleton)bank[assigned[i]][tags[i]]=i;
            for(auto e:ev){
                int h=table[assigned[e.a]][assigned[e.b]]-1;
                int u=perm[e.o.s][h];
                int out=bank[assigned[e.o.r]][u];
                if(e.o.r==singleton && out==bank[owner][tag])out=singleton;
                assert(out==e.o.r);
            }
            return true;
        }
    }
    assigned[singleton]=old;
    return false;
}
template<typename S,bool second> bool search(S state,vector<int> const &candidates,
        vector<T> &chosen,int singleton){
    if((nodes++&15)==0 && now()>deadline)throw Limit{};
    if(int(chosen.size())==n/3){
        if(singleton<0)singleton=int(find(assigned,assigned+n,-1)-assigned);
        return accept(singleton);
    }
    int counts[N]={};
    vector<int> left;
    for(int id:candidates){
        auto &g=triples[id];
        T a=g.members;
        if(assigned[a[0]]!=-1 || assigned[a[1]]!=-1 || assigned[a[2]]!=-1)continue;
        S next=state;
        bool ok=true;
        if(!chosen.empty()){
            for(auto e:g.eq)if(!next.link(e)){ok=false;break;}
            if(!ok)continue;
            for(auto b:chosen)if(!block<S,second>(next,a,b) || !block<S,second>(next,b,a)){ok=false;break;}
            if(!ok || !possible(next,a))continue;
        }
        left.push_back(id);
        for(int r:a)counts[r]++;
    }
    int pivot=-1,empty=0;
    for(int i=0;i<n;i++){
        int r=second?n-1-i:i;
        if(assigned[r]!=-1)continue;
        if(pivot<0 || counts[r]<counts[pivot])pivot=r;
        empty+=counts[r]==0;
    }
    if(empty>int(singleton<0))return false;
    assert(pivot>=0);
    if(singleton<0){
        assigned[pivot]=-2;
        if(search<S,second>(state,left,chosen,pivot))return true;
        assigned[pivot]=-1;
    }
    for(int id:left){
        auto &g=triples[id];
        T a=g.members;
        if(find(a.begin(),a.end(),pivot)==a.end())continue;
        S next=state;
        for(auto e:g.eq)assert(next.link(e));
        for(auto b:chosen)assert((block<S,second>(next,a,b)&&block<S,second>(next,b,a)));
        for(int r:a)assigned[r]=int(chosen.size());
        chosen.push_back(a);
        for(T order:perm){
            S branch=next;
            if(!orient(branch,a,order))continue;
            for(int c=0;c<3;c++)tags[a[c]]=order[c];
            if(search<S,second>(branch,left,chosen,singleton))return true;
        }
        chosen.pop_back();
        for(int r:a)assigned[r]=-1;
    }
    return false;
}

#if defined(FIXED) || defined(FOUR)
#include "fixed.hpp"
#endif
#ifdef FOUR
#include "four.hpp"
#endif
template<typename S,bool second> bool run(){
    S base;
    fill(assigned,assigned+n,-1);
    for(auto &row:mat)for(auto &cell:row)cell=Obs{};
    for(int i=0;i<int(ev.size());i++){
        auto e=ev[second?ev.size()-1-i:i];
        auto &o=second?mat[e.b][e.a]:mat[e.a][e.b];
        if(o.r<0)o=e.o;
        else if(!base.link(equality<second>(o,e.o)))return false;
    }
    if constexpr(!second){
        for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
            auto &v=paired[x][y];v.clear();
            for(int z=0;z<n;z++){
                append<false>(v,mat[x][z],mat[y][z]);
                append<false>(v,mat[z][x],mat[z][y]);
            }
        }
    }
    triples.clear();
    int taken=0;
    for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)for(int c=b+1;c<n;c++){
        if((taken++ & 2047)==0 && now()>deadline)throw Limit{};
#ifdef FIXED
        if(c==n-1)continue;
#endif
        if(supplied[a]>=0 && (supplied[b]!=supplied[a] || supplied[c]!=supplied[a]))continue;
        T ranks={a,b,c};
        S test=base;
        Group g{ranks,{}};
        rules<second>(g);
        bool ok=true;
        for(auto e:g.eq)if(!test.link(e)){ok=false;break;}
        if(ok && possible(test,ranks))triples.push_back(std::move(g));
    }
    root_count=int(triples.size());
    vector<int> indices(root_count);iota(indices.begin(),indices.end(),0);
    if(second)reverse(indices.begin(),indices.end());
    vector<T> chosen;
#ifdef FOUR
    bans.clear();
    for(auto &g:triples){
        S trial=base;
        for(auto e:g.eq)assert(trial.link(e));
        vector<T> only={g.members};
        assert(filter(trial,only));
        bans.push_back(blocked(trial));
    }
    return search_four<S,second>(base,indices,chosen,-1);
#elif defined(FIXED)
    return fixed_search<S,second>(base,indices,chosen);
#else
    return search<S,second>(base,indices,chosen,-1);
#endif
}

int main(){
    init();
    double per,total;
    double spent[2]={};
    int count;
    cin>>per>>total;
    while(cin>>n>>count){
        assert(n<=82 && n%3==1);
        for(int i=0;i<n;i++)cin>>supplied[i];
        ev.resize(count);
        for(auto &e:ev)cin>>e.a>>e.b>>e.o.r>>e.o.s;
        for(int a=0;a<2;a++){
            double start=now();deadline=start+min(per,total-spent[a]);
#ifdef FOUR
            deadline=start+((a?120:24)-spent[a]);
#endif
            nodes=leaves=root_count=0;
            int ans=-1;
            try{
                if(deadline>start)ans=a?run<Linear,true>():run<Forest,false>();
            }catch(Limit&){}
            spent[a]+=now()-start;
            cout<<ans<<' '<<root_count<<' '<<nodes<<' '<<leaves<<' '<<spent[a]<<' ';
        }
        cout<<endl;
    }
}
