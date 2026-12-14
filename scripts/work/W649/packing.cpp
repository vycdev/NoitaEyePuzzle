// Greedy disjoint conflicts. The Python side rechecks every certificate.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
constexpr int MAX=83;
using Map=array<int,MAX>;
using Ids=vector<int>;
using Pieces=vector<Ids>;
int get(){
    int n;cin>>n;assert(cin);return n;
}
struct Equation{
    int a,b,i,j;
    Map f,g;
};
struct Packet{
    int n;
    vector<Equation> edges;
    vector<pair<int,const Map*>> adj[MAX];
    Packet(int n,int m):n(n),edges(m){
        for(auto &e:edges){
            e.a=get();e.b=get();e.i=get();e.j=get();
            for(int x=0;x<n;x++){
                int v=get();
                e.f[x]=v;
                e.g[v]=x;
            }
        }
    }

    bool possible(const Ids& use){
        for(int i=0;i<n;i++) adj[i].clear();
        for(int k:use){
            const auto &e=edges[k];
            adj[e.a].emplace_back(e.b,&e.f);
            adj[e.b].emplace_back(e.a,&e.g);
        }
        bool reached[MAX]={};
        Map img[MAX];
        int queue[MAX];
        for(int r=0;r<n;r++){
            if(reached[r] || adj[r].empty()) continue;
            bool live[MAX];
            fill(live,live+n,true);
            for(int x=0;x<n;x++) img[r][x]=x;
            queue[0]=r;
            reached[r]=true;
            int len=1;
            for(int j=0;j<len;j++){
                int u=queue[j];
                for(auto [v,p]:adj[u]){
                    const Map &f=*p;
                    if(!reached[v]){
                        reached[v]=true;
                        queue[len++]=v;
                        for(int x=0;x<n;x++) img[v][x]=f[img[u][x]];
                    }else{
                        for(int x=0;x<n;x++)
                            live[x]&=(img[v][x]==f[img[u][x]]);
                    }
                }
            }
            bool any=false;
            for(int x=0;x<n && !any;x++) if(live[x]){
                bitset<MAX> used;
                for(int j=0;j<len;j++) used.set(img[queue[j]][x]);
                any=int(used.count())==len;
            }
            if(!any) return false;
        }
        return true;
    }

    Pieces pack(bool backward,bool physical){
        Ids left(edges.size());
        iota(left.begin(),left.end(),0);
        if(backward) reverse(left.begin(),left.end());
        Pieces result;
        while(!possible(left)){
            int lo=0,hi=left.size();
            while(hi>lo+1){
                int mid=(lo+hi)/2;
                if(possible(Ids(left.begin(),left.begin()+mid))) lo=mid;
                else hi=mid;
            }
            Ids w(left.begin(),left.begin()+hi);
            for(int j=0;j<int(w.size());){
                Ids trial=w;
                trial.erase(trial.begin()+j);
                if(!possible(trial)) w.swap(trial);
                else j++;
            }
            assert(!w.empty() && !possible(w));
            result.push_back(w);
            bitset<2048> endpoints;
            for(int k:w){
                endpoints.set(edges[k].i);
                endpoints.set(edges[k].j);
            }
            Ids keep;
            for(int k:left){
                if(physical && (endpoints[edges[k].i] || endpoints[edges[k].j])) continue;
                if(find(w.begin(),w.end(),k)==w.end()) keep.push_back(k);
            }
            left.swap(keep);
        }
        return result;
    }
};
int main(){
    ios_base::sync_with_stdio(false);
    int packets=get();
    for(int t=0;t<packets;t++){
        int n=get(),m=get();
        Packet p(n,m);
        for(bool physical:{false,true}){
            auto a=p.pack(false,physical),b=p.pack(true,physical);
            const auto &w=a.size()>=b.size()?a:b;
            cout<<a.size()<<" "<<b.size()<<" ";
            for(const auto &ids:w){
                cout<<ids.size()<<" ";
                for(int k:ids) cout<<k<<" ";
            }
            cout<<"\n";
        }
    }
}
