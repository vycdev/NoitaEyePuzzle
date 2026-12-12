#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using V=vector<int>;
using Book=vector<vector<V>>;
using Clock=chrono::steady_clock;
const string D="generated/work_W557/",O="results/work/W557/";
const auto starttime=Clock::now();
double elapsed(){return chrono::duration<double>(Clock::now()-starttime).count();}
Book book(50);
vector<vector<V>> wire(1000,vector<V>(9));
int abc,head,nw=0;
void load(){
    ifstream f(D+"book"),w(D+"wire");
    f>>abc>>head;
    for(auto &r:book){
        int n; f>>n; nw+=n; r.resize(n);
        for(auto &a:r){int m; f>>m; a.resize(m); for(int &x:a) f>>x;}
    }
    for(auto &packet:wire)for(auto &a:packet){
        int n; w>>n; a.resize(n); int prev=head;
        for(int &x:a){w>>x;assert(x!=prev&&x>=0&&x<83);prev=x;}
    }
    assert(f&&w&&abc==20&&nw==68189);
}
int harmony(const V&w){
    int b=0;
    for(int x:w){
        if(x==0||x==3||x==4)b|=1;
        if(x>=5&&x<8)b|=2;
    }
    return b%3;
}
V encode(const vector<V>&run,const unsigned char*cl=nullptr,bool blind=false){
    V z;int i=0;
    for(auto &w:run){
        int c=blind?0:(cl?cl[i]:harmony(w));i++;
        for(int x:w){
            int t=x+(x>=8?abc*c:0);
            z.push_back(t+(!z.empty()&&z.back()==t?60:0));
        }
    }
    return z;
}
int uniqueN(const V&z){return set<int>(z.begin(),z.end()).size();}
V firsts(const int*x,int n){
    V v(n); int m[128]={};
    for(int i=0;i<n;i++){if(!m[x[i]])m[x[i]]=i+1; v[i]=m[x[i]]-1;}
    return v;
}
pair<int,int> conflict(const int*x,const V&y){
    for(int j=1;j<int(y.size());j++)for(int i=0;i<j;i++)
        if((x[i]==x[j])!=(y[i]==y[j]))return {j,i};
    return {int(y.size()),255};
}
