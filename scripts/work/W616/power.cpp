#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <random>
#include <vector>
#include <cstdint>
using namespace std;
using Engine=mt19937_64;
using U=uint64_t;
U pick(Engine& g,U n){assert(n);return uniform_int_distribution<U>(0,n-1)(g);}
U falling(U n,int k){U a=1;while(k--)a*=n--;return a;}
struct Panel {
    int m,n;
    array<int,160> v{},original{},bag{};
    array<int,83> h{};
    vector<int> free,T,E;
    vector<pair<int,int>> D;
    void read(){
        cin>>m;
        for(int i=0;i<m;i++)cin>>v[i];
        original=v;
        cin>>n;
        for(int i=0;i<n;i++){
            int t;cin>>t;
            free.push_back(t);h[v[t]]++;
            if(i && free[i-1]==t-1)E.push_back(t-1);
            if(i>=2 && free[i-2]==t-2)T.push_back(t-2);
        }
        for(int x:E)for(int y:E)if(abs(x-y)>1)D.emplace_back(x,y);
    }
    bool fill(Engine& g,int a=-1,int b=-1,int c=-1,int u=-1,int w=-1){
        // Specify abc at u, or cb at u and ba at w.
        for(int t:free)v[t]=-1;
        auto left=h;
        if(w>=0){
            v[u]=c;v[u+1]=b;v[w]=b;v[w+1]=a;
            left[a]--;left[b]-=2;left[c]--;
        }else if(u>=0){
            v[u]=a;v[u+1]=b;v[u+2]=c;
            left[a]--;left[b]--;left[c]--;
        }
        int k=0;
        for(int x=0;x<83;x++)for(int l=0;l<left[x];l++)bag[k++]=x;
        shuffle(bag.begin(),bag.begin()+k,g);
        for(int t:free)if(v[t]<0)v[t]=bag[--k];
        assert(!k);
        return adjacent_find(v.begin(),v.begin()+m)==v.begin()+m;
    }
};
struct Choice {
    int i,j;
    U num,den;
    vector<U> cumulative;
    vector<array<int,3>> word;
    Choice(int i,int j,const Panel& x,const Panel& y):i(i),j(j){
        U s=0;
        for(int b=0;b<83;b++)if(x.h[b] && y.h[b]>=2)
            for(int a=0;a<83;a++)if(a!=b && x.h[a] && y.h[a])
                for(int c=0;c<83;c++)if(c!=a && c!=b && x.h[c] && y.h[c]){
                    s+=U(x.h[a])*x.h[b]*x.h[c]*y.h[a]*y.h[b]*(y.h[b]-1)*y.h[c];
                    cumulative.push_back(s);
                    word.push_back({a,b,c});
                }
        num=s*x.T.size()*y.D.size();den=falling(x.n,3)*falling(y.n,4);
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int m,n,mode;cin>>m>>n>>mode;
    vector<Panel> p(m);
    for(auto& panel:p)panel.read();
    vector<Choice> menu;
    U scale=m==9?80:1,upper=m==9?1:100;
    for(int i=0;i<m;i++)for(int j=0;j<m;j++)if((i+j)%2){
        Choice x(i,j,p[i],p[j]);
        if(x.num){
            assert(x.num*scale<=x.den*upper);
            menu.push_back(std::move(x));
        }
    }
    assert(!menu.empty());
    for(int rep=0;rep<n;rep++){
        array<uint32_t,8> seed;
        for(auto& t:seed)cin>>t;
        assert(cin);
        seed_seq s(seed.begin(),seed.end());
        Engine g(s);
        int draws=0;
        int i=-1,j=-1,a=-1,b=-1,c=-1,mult=0;
        if(mode==0){
            for(auto& x:p)do{
                if(++draws>100000)throw runtime_error("draw cap");
            }while(!x.fill(g));
        }else for(;;){
            if(++draws>100000)throw runtime_error("plant cap");
            int idx;
            do idx=pick(g,menu.size());
            while(pick(g,menu[idx].den*upper)>=menu[idx].num*scale);
            const auto& choice=menu[idx];
            i=choice.i;j=choice.j;
            const auto& cdf=choice.cumulative;
            auto id=upper_bound(cdf.begin(),cdf.end(),pick(g,cdf.back()))-cdf.begin();
            a=choice.word[id][0];b=choice.word[id][1];c=choice.word[id][2];
            auto& x=p[i];auto& y=p[j];
            int t=x.T[pick(g,x.T.size())];
            auto [u,w]=y.D[pick(g,y.D.size())];
            if(!x.fill(g,a,b,c,t) || !y.fill(g,a,b,c,u,w))continue;
            bool valid=true;
            for(int k=0;k<m;k++)if(k!=i && k!=j && !p[k].fill(g)){valid=false;break;}
            if(!valid)continue;
            int ns=0,nt=0;
            for(int z:x.T)ns+=x.v[z]==a && x.v[z+1]==b && x.v[z+2]==c;
            for(auto [l,r]:y.D)nt+=y.v[l]==c && y.v[l+1]==b && y.v[r]==b && y.v[r+1]==a;
            mult=ns*nt;
            if(!pick(g,mult))break;
        }
        cout<<draws<<' '<<i<<' '<<j<<' '<<a<<' '<<b<<' '<<c<<' '<<mult<<' ';
        for(auto& x:p)for(int t:x.free)cout<<x.v[t]<<' ';
        cout<<'\n';
    }
}
