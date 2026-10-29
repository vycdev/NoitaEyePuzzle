// Local oracle sampler: simultaneous 2/3 distinct transposition-factor changes.
// No action-menu census, language score, motif score or single-factor fallback.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <map>
#include <random>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Key=vector<array<int,4>>;
struct Node {int parent,c,depth;};
struct Rec {Key representative;vector<vector<int>> text;vector<Key> witnesses;set<string> physical;};
int n,A,target; vector<int>S,R;vector<vector<int>>ct,truth,bodyNodes;vector<Node>nodes;
vector<vector<int>> actions(const Key&k){vector<vector<int>>u(A,S);for(int a=0;a<A;a++){swap(u[a][k[a][0]],u[a][k[a][1]]);swap(u[a][k[a][2]],u[a][k[a][3]]);}return u;}
bool legal(const vector<vector<int>>&u){for(int a=0;a<A;a++)for(int r:R)if(u[a][r]==R[a])return false;return true;}
bool decode(const vector<vector<int>>&u,vector<vector<int>>&q,int&bad){
    int deck[512][11],letter[512];for(int x=0;x<n;x++)deck[0][x]=x;
    for(int i=1;i<(int)nodes.size();i++){
        auto nd=nodes[i];int a=0;for(;a<A;a++)if(deck[nd.parent][R[a]]==nd.c)break;
        if(a==A){bad=nd.depth;return false;}letter[i]=a;
        for(int x=0;x<n;x++)deck[i][x]=deck[nd.parent][u[a][x]];
    }
    q.clear();for(auto row:bodyNodes){vector<int>z;for(int v:row)z.push_back(letter[v]);q.push_back(z);}return true;
}
string canon(const vector<vector<int>>&q){int names[12];fill(names,names+12,-1);int next=0;string s;for(auto row:q){for(int a:row){if(names[a]<0)names[a]=next++;s.push_back(char('A'+names[a]));}s.push_back('/');}return s;}
string phys(const vector<vector<int>>&u){string s;for(auto row:u)for(int x:row)s.push_back(char('A'+x));return s;}
void keyjson(const Key&k){cout<<'[';for(int a=0;a<A;a++){if(a)cout<<',';cout<<"[["<<k[a][0]<<','<<k[a][1]<<"],["<<k[a][2]<<','<<k[a][3]<<"]]";}cout<<']';}
void textjson(const vector<vector<int>>&q){cout<<'[';for(int i=0;i<(int)q.size();i++){if(i)cout<<',';cout<<'[';for(int j=0;j<(int)q[i].size();j++){if(j)cout<<',';cout<<q[i][j];}cout<<']';}cout<<']';}
int main(){
    double cap;uint64_t seed,maxproposals;cin>>n>>A>>target>>cap>>seed>>maxproposals;
    if(n!=11 || A<2 || A>6)return 2;
    S.resize(n);R.resize(A);for(int&x:S)cin>>x;for(int&x:R)cin>>x;
    Key root(A);for(auto&row:root)for(int&x:row)cin>>x;
    int bodies;cin>>bodies;ct.resize(bodies);truth.resize(bodies);for(auto&row:ct){int L;cin>>L;row.resize(L);for(int&x:row)cin>>x;}for(auto&row:truth){int L;cin>>L;row.resize(L);for(int&x:row)cin>>x;}
    if(!cin)return 3;
    nodes.push_back({-1,-1,-1});map<pair<int,int>,int>edges;
    for(auto row:ct){int v=0;vector<int>vs;for(int t=0;t<(int)row.size();t++){pair<int,int>e={v,row[t]};if(!edges.count(e)){edges[e]=nodes.size();nodes.push_back({v,row[t],t});}v=edges[e];vs.push_back(v);}bodyNodes.push_back(vs);}
    if(nodes.size()>512)return 4;
    mt19937_64 gen(seed);auto pick=[&](int bound){return int(gen()%bound);};
    vector<array<int,2>>pairs;for(int x=0;x<n;x++)for(int y=x+1;y<n;y++)pairs.push_back({x,y});
    Key current=root;map<string,Rec>records;string trueclass=canon(truth);uint64_t proposals=0,legals=0,complete=0,wrong=0,fromroot=0,changed[4]={},ok[4]={},wok[4]={};map<int,uint64_t>faildepth;
    vector<vector<int>>q;int bad=-1;auto u=actions(root);if(!legal(u)||!decode(u,q,bad)||q!=truth)return 5;
    auto record=[&](const Key&k,const vector<vector<int>>&q,const vector<vector<int>>&u){auto sig=canon(q);auto it=records.find(sig);if(it==records.end()){Rec z;z.representative=k;z.text=q;it=records.emplace(sig,z).first;}auto&rec=it->second;if(rec.physical.size()<64 && rec.physical.insert(phys(u)).second)rec.witnesses.push_back(k);};
    record(root,q,u);auto start=chrono::steady_clock::now();int distinct=0;
    while(proposals<maxproposals && distinct<target){
        if((proposals&4095)==0 && chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap)break;
        bool restart=pick(8)==0;Key candidate=restart?root:current;fromroot+=restart;
        int factors=2+pick(2);int slots[3];
        for(int j=0;j<factors;j++){
            int slot;bool exists;do{slot=pick(2*A);exists=false;for(int h=0;h<j;h++)exists|=slots[h]==slot;}while(exists);slots[j]=slot;
            int a=slot/2,b=2*(slot%2);array<int,2>old={candidate[a][b],candidate[a][b+1]};sort(old.begin(),old.end());array<int,2>z;do{z=pairs[pick(pairs.size())];}while(z==old);candidate[a][b]=z[0];candidate[a][b+1]=z[1];
        }
        proposals++;changed[factors]++;u=actions(candidate);if(!legal(u))continue;legals++;
        if(!decode(u,q,bad)){faildepth[bad]++;continue;}complete++;ok[factors]++;
        bool iswrong=canon(q)!=trueclass;wrong+=iswrong;wok[factors]+=iswrong;
        current=candidate;record(candidate,q,u);distinct=int(records.size())-1;
    }
    double seconds=chrono::duration<double>(chrono::steady_clock::now()-start).count();
    cout<<"{\"proposals\":"<<proposals<<",\"legal_proposals\":"<<legals<<",\"complete_moves\":"<<complete<<",\"complete_wrong_moves\":"<<wrong<<",\"root_proposals\":"<<fromroot<<",\"distinct_wrong_classes\":"<<distinct<<",\"seconds\":"<<seconds<<",\"stop\":\""<<(distinct>=target?"target":(proposals>=maxproposals?"proposal_cap":"time_cap"))<<"\",\"factor_counts\":["<<changed[2]<<','<<changed[3]<<"],\"factor_complete\":["<<ok[2]<<','<<ok[3]<<"],\"factor_wrong\":["<<wok[2]<<','<<wok[3]<<"],\"failed_at_depth\":{";
    bool first=true;for(auto [d,c]:faildepth){if(!first)cout<<',';first=false;cout<<'"'<<d<<"\":"<<c;}cout<<"},\"classes\":[";first=true;
    for(auto&[sig,rec]:records){if(!first)cout<<',';first=false;cout<<"{\"truth_class\":"<<(sig==trueclass?"true":"false")<<",\"plaintext\":";textjson(rec.text);cout<<",\"representative_pairs\":";keyjson(rec.representative);cout<<",\"witness_pairs\":[";for(int j=0;j<(int)rec.witnesses.size();j++){if(j)cout<<',';keyjson(rec.witnesses[j]);}cout<<"]}";}cout<<"]}\n";
}
