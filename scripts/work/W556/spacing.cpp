// Exact lower bound for disjoint homophones with free spaces and panel-local ranks.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
constexpr int INF=10000;
struct Hist{
    int freq[26]={}, peak=0, size=0;
    int add(int x){
        ++size;
        if(++freq[x]>peak){++peak; return 0;}
        return 1;
    }
    void pop(int x){
        --size;
        if(freq[x]--==peak && find(freq,freq+26,peak)==freq+26)--peak;
    }
};
struct Stack{
    // Alternative: scan actual letters sharing a rank, no frequency table.
    vector<int> letters;
    vector<int> savings{0};
    int add(int x){
        letters.push_back(x);
        int k=count(letters.begin(),letters.end(),x),old=savings.back();
        savings.push_back(max(k,old));
        return k<=old;
    }
    void pop(int){letters.pop_back();savings.pop_back();}
};
struct Limit{};
template<class Counter> struct Solver {
    int m,n,width;
    vector<string> words;
    vector<int> v;
    vector<Counter> groups;
    vector<int> need;
    vector<vector<int>> lb;
    int optimum=INF,begin=-1,stop=-1;
    uint64_t ties=0,nodes=0,example=0;
    Solver(vector<string> text,vector<int> data,int width):
      m(text.size()),n(data.size()),width(width),words(text),v(data),groups(1000),need(m+1),lb(m+1,vector<int>(n+2,INF)){
        for(int i=m-1;i>=0;--i)need[i]=need[i+1]+words[i].size();
        fill(lb[m].begin(),lb[m].begin()+n+1,0);
    }
    int push(int i,int p){
        int cost=0;
        for(char c:words[i])cost+=groups[v[p++]].add(c-'A');
        return cost;
    }
    void undo(int i,int p){
        for(int j=int(words[i].size())-1;j>=0;--j)groups[v[p+j]].pop(words[i][j]-'A');
    }
    // Compute minimum across one block, charging the already bounded tail separately.
    int block(int i,int p,int end){
        if(p+need[i]>n)return INF;
        if(i==end)return lb[i][p];
        int c=push(i,p);
        int q=p+words[i].size();
        int a=block(i+1,q,end);
        if(a && i+1<m)a=min(a,block(i+1,q+1,end));
        undo(i,p);
        return c+a;
    }
    void visit(int i,int p,int cost,int start,uint64_t mask){
        if(++nodes>2000000000ULL)throw Limit();
        if(p+need[i]>n || cost+lb[i][p]>optimum)return;
        if(i==m){
            if(cost<optimum){optimum=cost;ties=0;begin=start;stop=p;example=mask;}
            ++ties;
            return;
        }
        cost+=push(i,p);
        int q=p+words[i].size();
        if(cost<=optimum){
            visit(i+1,q,cost,start,mask);
            if(i+1<m)visit(i+1,q+1,cost,start,mask|(1ULL<<i));
        }
        undo(i,p);
    }
    void solve(){
        for(int i=m-1;i>=0;--i){
            for(int p=0;p<=n-need[i];p++)lb[i][p]=block(i,p,min(m,i+width));
        }
        vector<int> order;
        for(int p=0;p<=n-need[0];++p)order.push_back(p);
        stable_sort(order.begin(),order.end(),[&](int a,int b){return lb[0][a]<lb[0][b];});
        try{for(int p:order)visit(0,p,0,p,0);}catch(Limit&){optimum=-1;}
        cout<<optimum<<" "<<ties<<" "<<nodes<<" "<<begin<<" "<<stop<<" "<<example<<endl;
    }
};
int main(){
    int rev,n,m;
    while(cin>>rev>>n>>m){
        vector<int> v(n);
        vector<string> w(m);
        for(int& x:v)cin>>x;
        for(string& x:w)cin>>x;
        if(rev){
            reverse(v.begin(),v.end());reverse(w.begin(),w.end());
            for(auto& x:w)reverse(x.begin(),x.end());
            Solver<Stack>(w,v,8).solve();
        }else Solver<Hist>(w,v,10).solve();
    }
}
