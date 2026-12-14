// J: exact search with an automaton for the longest matching suffix.
// Distinguish only unused multiplicities; identical copies have a fixed
// consume order. Memo entries store the greatest distance already failed.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
struct Edge {int next,letter,base,remain;};
struct Node {array<int,26> to{};int link=0,depth=0;};
struct State{
    Mask unused;
    int vertex,match;
    bool operator==(const State &b) const{
        return unused==b.unused && vertex==b.vertex && match==b.match;
    }
};
struct Hash{
    size_t operator()(const State &s) const{
        uint64_t z=uint64_t(s.unused)*0x9e3779b97f4a7c15ull+uint64_t(s.unused>>64);
        z^=uint64_t(s.vertex*8192+s.match)*0xd6e8feb86659fd93ull;
        z=(z^(z>>30))*0xbf58476d1ce4e5b9ull;
        z=(z^(z>>27))*0x94d049bb133111ebull;
        return z^(z>>31);
    }
};
struct Solver{
    string x,path;
    int n,h,start,root;
    vector<Node> trie;
    vector<Edge> adj[128];
    unordered_map<State,int,Hash> failures;
    int calls=0;
    bool capped=false;
    int seen[128]={},stamp=0;
    Solver(string text):x(text),path(text),n(x.size()),h(n/4+1){
        map<string,int> ids;
        for(int i=0;i+3<=n;++i){
            string v=x.substr(i,3);
            ids.emplace(v,int(ids.size()));
        }
        start=ids.at(x.substr(0,3));root=ids.at(x.substr(n-3));
        for(int i=3;i<n;++i){
            auto &a=adj[ids.at(x.substr(i-3,3))];
            int symbol=x[i]-'A';
            auto k=find_if(a.begin(),a.end(),[&](Edge e){return e.letter==symbol;});
            if(k!=a.end()) ++k->remain;
            else a.push_back({ids.at(x.substr(i-2,3)),symbol,0,1});
        }
        int base=0;
        for(auto &a:adj){
            sort(a.begin(),a.end(),[](Edge l,Edge r){return l.letter<r.letter;});
            for(auto &e:a){e.base=base;base+=e.remain;}
        }
        assert(base==n-3 && base<=125);
        trie.emplace_back();
        for(int i=0;i<n;++i){
            int s=0;
            for(int j=i;j<min(n,i+h);++j){
                int z=x[j]-'A';
                if(!trie[s].to[z]){
                    trie[s].to[z]=int(trie.size());
                    trie.emplace_back();
                    trie.back().depth=j-i+1;
                }
                s=trie[s].to[z];
            }
        }
        vector<int> q{0};
        for(size_t j=0;j<q.size();++j){
            int u=q[j];
            for(int z=0;z<26;++z){
                int v=trie[u].to[z], suffix=trie[trie[u].link].to[z];
                if(v){
                    trie[v].link=u?suffix:0;
                    q.push_back(v);
                } else if(u) trie[u].to[z]=suffix;
            }
        }
    }
    bool can_return(int v,int u){
        // After taking an optional exit, at least one other exit of u
        // remains, so a valid walk must be able to return there.
        int stack[128],k=0;
        seen[v]=++stamp;
        stack[k++]=v;
        while(k){
            int z=stack[--k];
            if(z==u) return true;
            for(auto &e:adj[z]) if(e.remain && seen[e.next]!=stamp){
                seen[e.next]=stamp;stack[k++]=e.next;
            }
        }
        return false;
    }
    bool dfs(int t,int u,int s,int changed,Mask unused){
        if(calls==30000000){capped=true;return false;}
        ++calls;
        changed=min(changed,n/4);
        if(n-t+changed<n/4) return false;
        if(t==n) return u==root;
        int options=0;
        for(auto &e:adj[u]) options+=e.remain>0;
        State key{unused,u,s};
        if(options>1){
            auto it=failures.find(key);
            if(it!=failures.end() && it->second>=changed) return false;
        }
        for(auto &e:adj[u]) if(e.remain){
            int z=trie[s].to[e.letter];
            if(trie[z].depth>=h) continue;
            path[t]='A'+e.letter;
            --e.remain;
            Mask bit=Mask(1)<<(e.base+e.remain);
            assert(unused&bit);
            bool ok=(options==1 || can_return(e.next,u)) &&
                dfs(t+1,e.next,z,changed+(path[t]!=x[t]),unused^bit);
            ++e.remain;
            if(ok || capped) return ok;
        }
        if(options>1){
            if(failures.size()>=2000000){capped=true;return false;}
            failures[key]=changed;
        }
        return false;
    }
    char solve(){
        int s=0;
        for(int j=0;j<3;++j) s=trie[s].to[x[j]-'A'];
        if(dfs(3,start,s,0,(Mask(1)<<(n-3))-1)) return 'Y';
        return capped?'C':'N';
    }
};
int main(int argc,char **argv){
    const double limit=argc==2?stod(argv[1]):718.;
    ios::sync_with_stdio(false);cin.tie(nullptr);
    string x;
    while(cin>>x && double(clock())/CLOCKS_PER_SEC<limit){
        Solver task(x);
        char state=task.solve();
        cout<<state<<" "<<task.calls<<" "<<task.failures.size()<<" "
            <<(state=='Y'?task.path:"-")<<"\n";
    }
    cerr<<"native CPU "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
