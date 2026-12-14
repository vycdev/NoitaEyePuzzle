// Enumerate vowel spans with previous-occurrence constraints. No chart.
#include <algorithm>
#include <cassert>
#include <chrono>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
using Row=vector<int>;
using Book=vector<vector<string>>;
Book book;
vector<Row> eyes;

void read_input(){
    int n,m;
    cin>>n>>m;
    string s;
    getline(cin,s);
    book.assign(n,{});
    eyes.assign(m,{});
    for(auto &r:book){
        getline(cin,s);
        istringstream f(s);
        while(f>>s) r.push_back(s);
    }
    for(auto &y:eyes){
        getline(cin,s);
        istringstream f(s);
        int i;
        while(f>>i) y.push_back(i);
    }
}

struct Paths {
    Row prev, path, witness, room, digits;
    int best=0, runo=0, start=0, here=0, origin=0;
    long long visits=0;
    void walk(int p,int j) {
        ++visits;
        if(j>best) {
            best=j;
            witness.assign(path.begin(),path.begin()+j);
            runo=here;
            start=origin;
        }
        if(p==(int)digits.size() || j==(int)path.size()) return;
        int want=prev[j]<0?0:path[prev[j]], val=0;
        for(int k=0;k<room[p];++k) {
            val=val*10+digits[p+k];
            if(want && val!=want) continue;
            path[j]=val;
            walk(p+k+1,j+1);
            if(want) return;
        }
    }
    Paths(Row y,bool back) {
        if(back) reverse(y.begin(),y.end());
        path.resize(y.size());
        for(int j=0;j<(int)y.size();++j){
            int k=j-1;
            while(k>=0 && y[k]!=y[j]) --k;
            prev.push_back(k);
        }
        for(auto r:book){
            ++here;
            room.clear();
            digits.clear();
            if(back) reverse(r.begin(),r.end());
            for(auto &s:r){
                if(back) reverse(s.begin(),s.end());
                assert(s.size()<=9);
                for(int i=0;i<(int)s.size();++i){
                    digits.push_back(s[i]-'0');
                    room.push_back(s.size()-i);
                }
            }
            for(origin=0;origin<(int)digits.size();++origin) walk(origin,0);
        }
    }
};

int main(){
    int a,b,count=0;
    while(cin>>a>>b && a>=0){
        read_input();
        assert(Paths(eyes[0],false).best==a && Paths(eyes[0],true).best==b);
        ++count;
    }
    assert(count==144);
    read_input();
    auto begin=chrono::steady_clock::now();
    for(auto y:eyes) for(bool back:{false,true}){
        Paths p(y,back);
        cout<<back<<" "<<p.best<<" "<<p.visits<<" "<<p.runo<<" "<<p.start;
        for(int v:p.witness) cout<<" "<<v;
        cout<<endl;
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
}
