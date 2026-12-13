#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Line = vector<int>;
using Packet = vector<Line>;
constexpr int M=30*30*30*30;
unsigned char dic[M]={};
Packet read_packet(){
    Packet p;
    for(int n:{97,101,116,100,135,122,117,118,112}){
        Line w;
        for(int i=0;i<n;++i){
            int x;
            cin>>x;assert(cin && x>=0 && x<83);
            int v=(x+83-("ENDGAME"[(i%100)%7]-'A'))%83;
            w.push_back(min(29,v));
        }
        p.push_back(w);
    }
    return p;
}
Line order(const string& s){
    Line a;
    for(int j=0;j<10;j++){
        auto it=a.begin();
        while(it!=a.end() && s[*it%6]<=s[j%6])++it;
        a.insert(it,j);
    }
    return a;
}
array<int,2> counts(const Packet& p,const Line& rows,const Line& cols,int snake){
    array<int,2> hits{};
    for(auto& w:p){
        int code=0;
        for(int start=0;start<int(w.size());start+=100){
            int n=min(100,int(w.size())-start);
            int plain[100],t=start;
            for(int j=0;j<10;j++)
                for(int i=0;i<10;i++){
                    int u=10*rows[snake && j%2?9-i:i]+cols[j];
                    if(u<n)plain[u]=w[t++];
                }
            assert(t==start+n);
            for(int i=0;i<n;i++){
                code=(code*30+plain[i])%M;
                if(start+i<3)continue;
                hits[0]+=dic[code]&1;
                hits[1]+=dic[code]>>1;
            }
        }
    }
    return hits;
}
int evaluate(const Packet& p,const string& a,const string& b,bool print){
    auto r=order(a),c=order(b);
    int best=0;
    for(int i=0;i<2;i++){
        for(int j=0;j<2;j++)
            for(auto v:counts(p,r,c,j)){
                if(print)cout<<v<<" ";
                best=max(best,v);
            }
        swap(r,c);
    }
    if(print)cout<<"\n";
    return best;
}
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    for(int flag:{1,2}){
        int n,k;
        cin>>n;
        for(int i=0;i<n;i++){cin>>k;assert(k>=0 && k<M);dic[k]|=flag;}
    }
    Packet p=read_packet();
    string x="ALMNOR",y="DDEHIN";
    array<int,1019> hist{};
    int maxval=-1;
    string a,b;
    do{
        do{
            int v=evaluate(p,x,y,false);
            ++hist[v];
            if(v>maxval){a=x;b=y;maxval=v;}
        }while(next_permutation(y.begin(),y.end()));
    }while(next_permutation(x.begin(),x.end()));
    cout<<a<<" "<<b<<"\n";
    for(int v:hist)cout<<v<<" ";
    cout<<"\n";
    int n;
    while(cin>>n){
        p=read_packet();
        for(int i=0;i<n;i++){cin>>x>>y;evaluate(p,x,y,true);}
    }
}
