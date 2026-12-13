#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
#include <numeric>
#include <cassert>
using namespace std;
struct Edge{int key,v;};
using Row=array<int,83>;
int main(){
    vector<vector<int>> Y(9);
    for(auto &t:Y){int n;cin>>n;t.resize(n);for(int &x:t)cin>>x;}
    for(int rule=0;rule<4;rule++){
        array<int,81> hist{};
        for(int a=0;a<81;a++)for(int b=a+1;b<82;b++)for(int c=b+1;c<83;c++){
            Row ban{};ban[a]=ban[b]=ban[c]=1;
            vector<Edge> edges;edges.reserve(1027);
            int online[83*83];fill_n(online,83*83,-1);
            Row label;iota(label.begin(),label.end(),0);
            for(auto &y:Y){
                for(int i=0;i<int(y.size());i++)if(!ban[y[i]]){
                    int j=i+1,p=i-1;
                    if(rule>=2)while(j<int(y.size())&&ban[y[j]])j++;
                    if(rule==3)while(p>=0&&ban[y[p]])p--;
                    if(rule==0&&(p<0||ban[y[p]]))continue;
                    if(j==int(y.size())||ban[y[j]])continue;
                    int key=83*(p<0?66:y[p])+y[i];
                    edges.push_back({key,y[j]});
                }
                // Independent transition table from a stream with optional resets.
                int prev=-1,key=-1;
                for(int x:y){
                    if(ban[x]){
                        if(rule<2)key=-1;
                        if(rule!=3)prev=x;
                        continue;
                    }
                    if(key>=0){
                        int &t=online[key];
                        if(t<0)t=x;
                        else if(label[x]!=label[t]){
                            int v=label[t],w=label[x];
                            for(int &u:label)if(u==w)u=v;
                        }
                    }
                    key=rule==0&&(prev<0||ban[prev])?-1:83*x+(prev<0?66:prev);
                    prev=x;
                }
            }
            sort(edges.begin(),edges.end(),[](auto u,auto v){return u.key<v.key;});
            Row uf;iota(uf.begin(),uf.end(),0);
            auto root=[&](int i){while(i!=uf[i])i=uf[i];return i;};
            int k=-1,r=-1;
            for(auto [key,v]:edges){
                if(key!=k){k=key;r=v;}
                else uf[root(v)]=root(r);
            }
            Row s{},t{};
            for(int i=0;i<83;i++)if(!ban[i]){s[root(i)]++;t[label[i]]++;}
            sort(s.begin(),s.end());sort(t.begin(),t.end());
            assert(s==t);
            hist[s.back()]++;
        }
        for(int v:hist)cout<<v<<" ";
        cout<<endl;
    }
}
