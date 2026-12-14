// Feasibility only, on 24 common clocks. No retained paths or candidate texts.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Line=array<unsigned char,9>;
using State=array<Line,2>;
using Counts=vector<uint64_t>;
constexpr uint64_t CAP=2000000000;
struct Hash {
    size_t operator()(const State &s)const{
        size_t h=0;
        for(auto& row:s) for(auto v:row) h=h*101+v;
        return h;
    }
};
using Map=unordered_map<State,uint64_t,Hash>;
int depth;
vector<Line> cols;
vector<pair<int,int>> pairs;
Counts paths;
uint64_t attempts;
int a[24][9],b[24][9];

void visit(int t,const int* old,const int* last){
    if(t==depth) return;
    for(auto tap:pairs){
        if(++attempts>CAP) return;
        int now[9],j=0;
        for(;j<9;j++){
            int residue=(a[t][j]-tap.first*old[j]-tap.second*last[j])%83;
            if(residue<0) residue+=83;
            if(residue>=30) break;
            now[j]=residue;
        }
        if(j==9){
            paths[t]++;
            visit(t+1,last,now);
            if(attempts>CAP) return;
        }
    }
}

int main(){
    int sw;
    while(cin>>depth>>sw){
        assert(0<depth && depth<=24);
        cols.resize(depth);
        for(int t=0;t<depth;t++) for(int j=0;j<9;j++){
            int v; cin>>v;
            cols[t][j]=v;
            a[t][8-j]=v;
        }
        string l="CORPUSHERMETICUM",r="HERMETICMUSEUM";
        if(sw) swap(l,r);
        set<pair<int,int>> unique;
        for(char x:l) for(char y:r) unique.emplace(x-64,y-64);
        pairs.assign(unique.begin(),unique.end());
        Map current;
        State init;
        for(auto& row:init) row.fill(66);
        current[init]=1;
        uint64_t used=0;
        Counts layers,counts;
        bool capped=false;
        for(int t=0;t<depth && !current.empty();t++){
            Map after;
            if(used+current.size()*pairs.size()>CAP){capped=true;break;}
            used+=current.size()*pairs.size();
            uint64_t count=0;
            for(const auto& item:current){
                const auto& s=item.first;
                for(auto tap:pairs){
                    State to;
                    int j=0;
                    for(;j<9;j++){
                        int d=(cols[t][j]+83*52-tap.first*s[0][j]-tap.second*s[1][j])%83;
                        if(d>=30) break;
                        to[1][j]=d;
                    }
                    if(j==9){
                        to[0]=s[1];
                        auto weight=item.second;
                        after[to]+=weight;
                        count+=weight;
                        if(after.size()>8000000){capped=true;break;}
                    }
                }
                if(capped) break;
            }
            if(capped) break;
            current.swap(after);
            layers.push_back(current.size());
            counts.push_back(count);
        }
        paths.assign(depth,0);
        attempts=0;
        int start[9]; fill(start,start+9,66);
        visit(0,start,start);
        bool dfs_cap=attempts>CAP;
        if(!dfs_cap) for(int j=0;j<(int)counts.size();j++) assert(paths[j]==counts[j]);
        cout<<capped<<' '<<dfs_cap<<' '<<used<<' '<<attempts;
        for(int i=0;i<(int)layers.size();i++) cout<<' '<<layers[i]<<' '<<counts[i];
        cout<<endl;
    }
}
