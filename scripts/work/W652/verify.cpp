// Independent decision replay from raw letter strings. Filter by
// single-valued projections; union forbidden sets keyed by determinants.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <unordered_map>
#include <string>
using namespace std;
using W=uint64_t;
using Mask=vector<W>;
struct Triple{int c,u,v;};
struct Item{int id; vector<Triple> rows;};
int strict_mode,steps,limit=2000000;
vector<Item> bank[9];
unordered_map<int,Mask> indexer[9];
unordered_map<int,Mask> memo[9][9];
int key(Triple a,int d){
    if(d==0)return a.c*83+a.u;
    if(d==1)return 10000+a.c*83+a.v;
    if(d==2)return 20000+a.u*83+a.v;
    return 30000+(a.c*83+a.u)*83+a.v;
}
int card(const Mask&v){
    int n=0;for(auto u:v)n+=__builtin_popcountll(u);return n;
}
int words(int b){return (bank[b].size()+63)/64;}
Mask& blocked(int a,int i,int b){
    auto &tab=memo[a][b];
    auto it=tab.find(i);
    if(it!=tab.end())return it->second;
    Mask &z=tab[i];
    z.resize(words(b));
    auto &lookup=indexer[b];
    for(auto r:bank[a][i].rows){
        auto same=lookup.find(key(r,3));
        for(int d=0;d<2+strict_mode;d++){
            auto iter=lookup.find(key(r,d));
            if(iter==lookup.end())continue;
            const auto &s=iter->second;
            if(same==lookup.end())for(int k=0;k<(int)s.size();k++)z[k]|=s[k];
            else for(int k=0;k<(int)s.size();k++)z[k]|=s[k]&~same->second[k];
        }
    }
    return z;
}
struct Dom{int b,n;Mask bits;};
int solution[9];
int visit(vector<Dom>& domains){
    if(domains.empty())return 1;
    sort(domains.begin(),domains.end(),[](auto&x,auto&y){return x.n==y.n?x.b>y.b:x.n<y.n;});
    const auto &top=domains.front();
    int a=top.b;
    for(int k=0;k<(int)top.bits.size();k++)for(W w=top.bits[k];w;w&=w-1){
        if(steps>=limit)return -1;
        steps++;
        int i=k*64+__builtin_ctzll(w);
        vector<Dom> sub;
        for(int j=1;j<(int)domains.size();j++){
            auto &old=domains[j];
            auto &bad=blocked(a,i,old.b);
            Mask v(old.bits);
            for(size_t h=0;h<v.size();h++)v[h]&=~bad[h];
            int n=card(v);if(!n)break;
            sub.push_back({old.b,n,move(v)});
        }
        if(sub.size()+1!=domains.size())continue;
        int ans=visit(sub);
        if(ans){solution[a]=bank[a][i].id;return ans;}
    }
    return 0;
}
int main(){
    int t;cin>>strict_mode>>t;
    vector<Dom> dom;
    for(int b=0;b<9;b++){
        int n,m;cin>>n>>m;
        vector<int>x(n+1);for(int&u:x)cin>>u;
        for(int i=0;i<m;i++){
            int id;string s;cin>>id>>s;
            Item p{id,{}};
            unordered_map<int,int> seen;
            bool ok=true;
            for(int j=0;j<min(t,n)&&ok;j++){
                Triple r{s[j]-65,x[j],x[j+1]};
                for(int d=0;d<2+strict_mode;d++){
                    auto entry=seen.emplace(key(r,d),key(r,3));
                    if(entry.first->second!=key(r,3))ok=false;
                }
                p.rows.push_back(r);
            }
            if(ok)bank[b].push_back(move(p));
        }
        Mask all(words(b));
        for(int i=0;i<(int)bank[b].size();i++){
            W bit=W(1)<<(i%64);
            all[i/64]|=bit;
            for(auto r:bank[b][i].rows)for(int d=0;d<4;d++){
                auto &v=indexer[b][key(r,d)];
                if(v.empty())v.resize(words(b));
                v[i/64]|=bit;
            }
        }
        cout<<card(all)<<" ";
        dom.push_back({b,card(all),move(all)});
    }
    int result=visit(dom);
    cout<<steps<<" "<<result;
    if(result==1)for(int v:solution)cout<<" "<<v;
    cout<<endl;
}
