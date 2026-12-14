#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;
using V=vector<int>;
using Clock=chrono::steady_clock;
const string arms="IFif";
const string names[]={"E1","W1","E2","W2","E3","W3","E4","W4","E5"};
struct Plant {int r,s,n,p,x;V y;};
struct Book {
    string lang;
    V vowel;
    vector<vector<string>> runs;
    Plant plants[4][24];
};
V panel[9];
Book books[2];
void load(){
    ifstream in("generated/work_W639/inputs");
    int n;
    for(auto &y:panel){in>>n;y.resize(n);for(int &x:y)in>>x;}
    for(auto &b:books){
        in>>b.lang>>n;b.vowel.resize(n);
        for(int &x:b.vowel)in>>x;
        b.runs.resize(50);
        for(auto &w:b.runs){in>>n;w.resize(n);for(string &s:w)in>>s;}
        for(auto &arm:b.plants)for(auto &p:arm){
            in>>p.r>>p.s>>p.n>>p.p>>p.x;
            p.y.resize(p.n);for(int &x:p.y)in>>x;
        }
    }
    string z;assert(in && !(in>>z));
}
struct Run {
    V c,init,fin,br,word;
    Run(const vector<string>& words){
        int k=0;
        for(auto &w:words){
            for(int j=0;j<int(w.size());j++){
                c.push_back(w[j]-65);init.push_back(w.front()-65);fin.push_back(w.back()-65);
                br.push_back(j==0);word.push_back(k);
            }
            k++;
        }
        br.push_back(1);
    }
    V edge(int a,const V &v) const {
        V e=a%2?fin:init;
        if(a>=2)for(int &x:e)x=v[x];
        return e;
    }
    V tokens(const V &e) const {
        V t;
        int last=-1,flag=0;
        for(int j=0;j<int(c.size());j++){
            int u=e[j]*32+c[j];
            flag=(u==last)?1-flag:0;
            t.push_back(u*2+flag);last=u;
        }
        return t;
    }
};
V prevdist(const V &t){
    V last(*max_element(t.begin(),t.end())+1,-1),d;
    int j=0;
    for(int x:t){d.push_back(last[x]<0?0:j-last[x]);last[x]=j++;}
    return d;
}
int match(const int* d,const V &q){
    int i=0;
    while(i<int(q.size()) && (d[i]>i?0:d[i])==q[i])++i;
    return i;
}
