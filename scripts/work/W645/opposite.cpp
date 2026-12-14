// Reverse feasibility by skipping singletons. Reachable endpoints after k
// unconstrained tokens form an interval: the minimum is k vowels, the maximum
// takes whole runs. Every extra cut adds exactly one token.
#include <algorithm>
#include <cassert>
#include <chrono>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
using Row=vector<int>;
struct Tape{
    string text;
    Row end;
    Tape(const vector<string> &runs,bool rev){
        for(int i=0;i<(int)runs.size();++i){
            string w=runs[rev?runs.size()-1-i:i];
            if(rev) reverse(w.begin(),w.end());
            text+=w;
            end.resize(text.size(),text.size());
        }
    }
};
vector<Tape> sides[2];
vector<Row> eyes;

void input(){
    int n,m;
    cin>>n>>m;
    string s;
    getline(cin,s);
    for(auto &v:sides) v.clear();
    for(int i=0;i<n;++i){
        getline(cin,s);
        istringstream f(s);
        vector<string> runs;
        while(f>>s) runs.push_back(s);
        for(int d:{0,1}) sides[d].emplace_back(runs,d);
    }
    eyes.assign(m,{});
    for(auto &y:eyes){
        getline(cin,s);
        istringstream f(s);
        int i;
        while(f>>i) y.push_back(i);
    }
}
struct Decision{
    int total,limit,depth=0;
    Row gap,id;
    int pos[256]={},width[256]={};
    const Tape *t=nullptr;
    long long nodes=0;
    bool dfs(int i,int p){
        ++nodes;
        if(i==depth) return p+gap[i]<=limit;
        int stop=p;
        for(int k=0;k<gap[i] && stop<limit;++k) stop=t->end[stop];
        int u=id[i];
        for(int a=p+gap[i];a<=stop && a<limit;++a){
            if(width[u]){
                if(a+width[u]<=t->end[a] && !t->text.compare(a,width[u],t->text,pos[u],width[u])
                        && dfs(i+1,a+width[u])) return true;
            }else{
                pos[u]=a;
                for(int b=t->end[a];b>a;--b){
                    width[u]=b-a;
                    if(dfs(i+1,b)) return true;
                }
                width[u]=0;
            }
        }
        return false;
    }
    bool exists(Row y,int d){
        total=y.size();
        if(d) reverse(y.begin(),y.end());
        int prev=-1;
        for(int i=0;i<total;++i){
            if(count(y.begin(),y.end(),y[i])==1) continue;
            gap.push_back(i-prev-1);
            id.push_back(y[i]);
            ++depth;
            prev=i;
        }
        gap.push_back(total-prev-1);
        for(auto &r:sides[d]){
            t=&r;
            limit=t->text.size();
            for(int p=0;p+total<=limit;++p)
                if(dfs(0,p)) return true;
        }
        return false;
    }
};

Row segment(const Row &y,int d,int n){
    return d?Row(y.end()-n,y.end()):Row(y.begin(),y.begin()+n);
}
#ifndef LIB_W645
int main(){
    int a,b,count=0;
    while(cin>>a>>b && a>=0){
        input();
        for(int d:{0,1}) for(int i=1;i<=(int)eyes[0].size();++i)
            assert(Decision().exists(segment(eyes[0],d,i),1-d)==(i<=(d?b:a)));
        ++count;
    }
    assert(count==144);
    input();
    auto begin=chrono::steady_clock::now();
    for(auto y:eyes) for(int d:{0,1}){
        int h;
        cin>>h;
        Decision yes,no;
        assert(yes.exists(segment(y,d,h),1-d));
        assert(h==(int)y.size() || !no.exists(segment(y,d,h+1),1-d));
        cout<<h<<" "<<yes.nodes<<" "<<no.nodes<<endl;
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
}
#endif
