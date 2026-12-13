#include <algorithm>
#include <array>
#include <cassert>
#include <vector>
#include <iostream>
#include <numeric>
using namespace std;
using Row=array<int,83>;
using Rows=vector<vector<int>>;
using Mask=unsigned __int128;
using Graph=array<Mask,83>;
Mask bit(int i){return Mask(1)<<i;}
int pop(Mask x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
int low(Mask x){return (unsigned long long)x?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
struct Edge{int r,s,w;};
struct Data {
    Graph out{},back{};
    vector<Edge> edges;
    array<vector<pair<int,int>>,83> adj;
    Data(const Rows& Y,int mask){
        for(int j=0;j<9;j++)if(mask>>j&1){
            auto &y=Y[j];
            for(int i=1;i<int(y.size());i++){
                int r=y[i-1],s=y[i],w=1+(i==1?66:y[i-2]);
                edges.push_back({r,s,w});
                out[r]|=bit(s);
                back[s]|=bit(r);
            }
            int prev=66;
            for(int i=0;i+1<int(y.size());i++){
                adj[y[i]].push_back({y[i+1],(prev+1)%4});
                adj[y[i+1]].push_back({y[i],(3-prev%4)%4});
                prev=y[i];
            }
        }
    }
    bool X(Mask ban)const{
        Row parent,size;
        iota(parent.begin(),parent.end(),0);size.fill(1);
        auto root=[&](int u){while(u!=parent[u])u=parent[u];return u;};
        for(int i=0;i<83;i++)if(!(ban&bit(i))){
            Mask v=out[i]&~ban;
            if(!v)continue;
            int x=root(low(v));
            for(v&=v-1;v;v&=v-1){
                int y=root(low(v));
                if(x==y)continue;
                if(size[y]>size[x])swap(x,y);
                parent[y]=x;size[x]+=size[y];
                if(size[x]>20)return false;
            }
        }
        return true;
    }
    bool X2(Mask ban)const{
        Mask rem=(bit(83)-1)^ban,left=rem;
        while(rem){
            Mask q=bit(low(rem));
            int c=0;
            while(q){
                c+=pop(q);
                if(c>20)return false;
                rem^=q;
                Mask p=0;
                for(;q;q&=q-1)p|=back[low(q)];
                p&=left;left^=p;
                for(;p;p&=p-1)q|=out[low(p)];
                q&=rem;
            }
        }
        return true;
    }
    bool P(Mask ban)const{
        Row par,delta{},size;
        iota(par.begin(),par.end(),0);size.fill(1);
        for(auto [r,s,w]:edges){
            if(ban&(bit(r)|bit(s)))continue;
            while(par[r]!=r){w+=delta[r];r=par[r];}
            while(par[s]!=s){w-=delta[s];s=par[s];}
            if(r==s){if(w%4)return false;continue;}
            if(size[r]<size[s]){swap(r,s);w=-w;}
            par[s]=r;delta[s]=w%4;size[r]+=size[s];
        }
        return true;
    }
    bool P2(Mask ban)const{
        Row value{},q;
        Mask marked=ban;
        for(int i=0;i<83;i++)if(!(marked&bit(i))){
            int k=1;q[0]=i;marked|=bit(i);
            for(int j=0;j<k;j++){
                int u=q[j];
                for(auto [v,w]:adj[u]){
                    if(ban&bit(v))continue;
                    int d=(value[u]+w)%4;
                    if(marked&bit(v)){if(value[v]!=d)return false;}
                    else {marked|=bit(v);value[v]=d;q[k++]=v;}
                }
            }
        }
        return true;
    }
    bool verify(int rule,Mask ban)const{
        bool a=rule?P(ban):X(ban);
        assert(a==(rule?P2(ban):X2(ban)));
        return a;
    }
};
Graph pairs(const vector<int>& y){
    Graph row{};
    for(int a=0;a<83;a++)for(int b=0;b<a;b++){
        int last=-1,lo=0,hi=0,v=0;
        bool ok=true;
        for(int r:y)if(r==a||r==b){
            if(last==r)ok=false;
            last=r;v+=r==a?1:-1;lo=min(lo,v);hi=max(hi,v);
        }
        assert(ok==(hi-lo<=1));
        if(ok){row[a]|=bit(b);row[b]|=bit(a);}
    }
    return row;
}
bool C(const Graph& g){
    Mask covered=0;
    int count=0;
    for(int a=0;a<83;a++)for(Mask s=g[a]&(bit(a)-1);s;s&=s-1){
        int b=low(s);
        for(Mask t=g[a]&g[b]&(bit(b)-1);t;t&=t-1){
            int c=low(t);
            Mask u=g[a]&g[b]&g[c]&(bit(c)-1);
            if(u){covered|=u|bit(a)|bit(b)|bit(c);count+=pop(u);}
        }
    }
    int check=0;
    Mask union2=0;
    for(int a=0;a<83;a++)for(int b=a+1;b<83;b++)if(g[a]&bit(b))
      for(int c=b+1;c<83;c++)if((g[a]&g[b])&bit(c))
        for(int d=c+1;d<83;d++)if((g[a]&g[b]&g[c])&bit(d)){
            check++;union2|=bit(a)|bit(b)|bit(c)|bit(d);
        }
    assert(check==count&&union2==covered);
    return count>=20&&pop(covered)>=80;
}
int main(){
    int rule;
    while(cin>>rule){
        Rows Y(9);
        for(auto &y:Y){int n;cin>>n;y.resize(n);for(int &x:y)cin>>x;}
        Graph G[9];
        if(rule==2||rule<0)for(int j=0;j<9;j++)G[j]=pairs(Y[j]);
        auto compatible=[&](int m){
            Graph g;g.fill(bit(83)-1);
            for(int j=0;j<9;j++)if(m>>j&1)for(int x=0;x<83;x++)g[x]&=G[j][x];
            return C(g);
        };
        if(rule>=0){
            int a,b,c;cin>>a>>b>>c;
            assert(rule==2?compatible(511):Data(Y,511).verify(rule,bit(a)|bit(b)|bit(c)));
            cout<<"ok\n";continue;
        }
        for(int r=0;r<3;r++){
            bool pass[512]={true};
            for(int m=1;m<=511;m++){
                bool prune=false;
                for(int s=m;s;s&=s-1)if(!pass[m^(s&-s)])prune=true;
                if(!prune){
                    if(r==2)pass[m]=compatible(m);
                    else{
                        Data test(Y,m);
                        for(int a=0;a<81&&!pass[m];a++)for(int b=a+1;b<82&&!pass[m];b++)
                          for(int c=b+1;c<83;c++)if(test.verify(r,bit(a)|bit(b)|bit(c))){pass[m]=true;break;}
                    }
                }
                if(pass[m])cout<<m<<" ";
            }
            cout<<endl;
        }
    }
}
