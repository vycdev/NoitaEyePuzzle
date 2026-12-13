#include <algorithm>
#include <cassert>
#include <ctime>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
struct Search{
    using Map=unordered_map<string,int>;
    Map map;
    vector<const string*> keys;
    vector<pair<int,int>> prev;
    int pos=0,limit;
    Search(string id,int cap):limit(cap){
        keys.push_back(&map.emplace(id,0).first->first);
        prev.emplace_back(-1,-1);
    }
    string trace(int i){
        string s;
        while(i){s.push_back(prev[i].second); i=prev[i].first;}
        return s;
    }
    bool more(){return keys.size()<size_t(limit) && pos<int(keys.size());}
    bool done(){return pos==int(keys.size()) && keys.size()<size_t(limit);}
    bool add(const string &q,int x,Search &other,bool rev,string &answer){
        if(!more()) return false;
        int n=keys.size();
        auto mark=map.emplace(q,n);
        if(!mark.second && mark.first->second!=0) return false;
        if(!mark.second && pos==0) return false;
        if(mark.second){
            keys.push_back(&mark.first->first);
            prev.emplace_back(pos,x);
        }
        auto j=other.map.find(q);
        if(j==other.map.end()) return false;
        string u=trace(pos),v=other.trace(j->second);
        if(rev) swap(u,v);
        reverse(u.begin(),u.end());
        answer=u+char(x)+v;
        return true;
    }
};
int main(){
    clock_t start=clock();
    int i,j,limit;
    while(cin>>i>>j>>limit){
        vector<int> left,in[82];
        int f[29],g[29];
        for(int x=0;x<29;x++){cin>>f[x];if(f[x]>=0) left.push_back(x);}
        for(int y=0;y<29;y++){cin>>g[y];if(g[y]>=0) in[g[y]].push_back(y);}
        string id;
        for(int x=0;x<82;x++) id.push_back(x);
        Search a(id,limit),b(id,limit);
        string hit;
        while(hit.empty() && !a.done() && !b.done() && (a.more()||b.more())){
            bool rev=b.more() && (!a.more() || b.keys.size()<=a.keys.size());
            Search &s=rev?b:a;
            string p=*s.keys[s.pos];
            for(int x:left){
                if(rev){
                    for(int v:in[(int)p[f[x]]]){
                        int k=p.find(char(v));
                        swap(p[f[x]],p[k]);
                        swap(p[x],p[f[x]]);
                        assert(p[x]==v);
                        if(s.add(p,x,a,true,hit)) break;
                        swap(p[x],p[f[x]]);
                        swap(p[f[x]],p[k]);
                    }
                } else {
                    int y=p[x];
                    if(y>=29 || g[y]<0) continue;
                    int k=p.find(char(g[y]));
                    swap(p[k],p[x]);
                    swap(p[x],p[f[x]]);
                    if(s.add(p,x,b,false,hit)) break;
                    swap(p[x],p[f[x]]);
                    swap(p[k],p[x]);
                }
                if(!hit.empty() || !s.more()) break;
            }
            s.pos++;
        }
        cout<<i<<" "<<j<<" "<<a.keys.size()<<" "<<b.keys.size()<<" "<<(a.done()||b.done());
        for(int x:hit) cout<<" "<<x;
        cout<<endl;
    }
    cerr<<"cpu "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
