// Count minima at physical seams with additional relaxation at word cuts.
// Every rank has a stack of text indices. The next letter can increase the
// largest equal group by at most one. Unknown separators never enter stacks.
#include <algorithm>
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
const int INF=10000;
using U=unsigned long long;
struct Stop{};
struct Opt{
    int cost=INF;
    U ways=0;
    void add(int v,U k){
        if(v<cost){cost=v;ways=0;}
        if(v==cost)ways+=k;
    }
};
struct Solve{
    string s;
    int m,n,cap;
    vector<int> v,prev,stop,lettercount;
    vector<vector<int>> lb;
    vector<Opt> states;
    long long nodes=0;
    Clock::time_point start=Clock::now();
    int text[1100],peak[1100];
    int append(int p,int i,int begin){
        text[p]=i;
        int a=prev[p];
        while(a>=begin && text[a]<0)a=prev[a];
        if(a<begin){peak[p]=1;return 0;}
        int freq=1;
        for(int b=a;b>=begin;b=prev[b])freq+=(text[b]>=0 && s[text[b]]==s[i]);
        peak[p]=max(peak[a],freq);
        return peak[p]==peak[a];
    }
    int bound(int i,int p,int begin){
        int cost=0;
        while(true){
            if(i==m)return cost;
            if(p==n || p+lettercount[i]>n)return INF;
            if(p==stop[begin] || (p>begin && lb[i][p]>=0))return cost+lb[i][p];
            if(s[i]=='_'){
                int a=bound(i+1,p,begin);
                if(!a)return cost;
                text[p]=-1;
                return cost+min(a,bound(i+1,p+1,begin));
            }
            cost+=append(p,i,begin);
            ++i;++p;
        }
    }
    Opt ans;
    void visit(int i,int p,int cost,U ways,int begin){
        if((++nodes%1000000)==0 && Clock::now()-start>chrono::seconds(900))throw Stop();
        while(cost<=cap){
            if(i==m){ans.add(cost,ways);cap=ans.cost;return;}
            if(p+lettercount[i]>n)return;
            if(lb[i][p]>=0 && cost+lb[i][p]>cap)return;
            if(p==stop[begin]){
                states[i].add(cost,ways);
                return;
            }
            if(s[i]=='_'){
                visit(i+1,p,cost,ways,begin);
                text[p]=-1;
                ++p;++i;
            }else{
                cost+=append(p,i,begin);
                ++i;++p;
            }
        }
    }
    void run(int k){
        m=s.size();n=0;
        vector<int> cuts{0};
        for(int j=0;j<k;j++){
            int len;cin>>len;n+=len;
            int last[83];fill(last,last+83,-1);
            for(int i=0;i<len;i++){
                int x;cin>>x;
                prev.push_back(last[x]);last[x]=v.size();
                v.push_back(x);stop.push_back(n);
            }
            cuts.push_back(n);
        }
        assert(n<1100);
        lettercount.resize(m+1);
        for(int i=m-1;i>=0;i--)lettercount[i]=lettercount[i+1]+(s[i]!='_');
        lb.assign(m+1,vector<int>(n+1,-1));
        // Tabulate backwards, relaxing across seams and every 11th space.
        for(int p=n;p>=0;p--){
            int q=0;
            for(int i=m-1;i>=0;i--){
                if(s[i]=='_')++q;
                if(p==n || !p || stop[p-1]==p || i==0 || (s[i]=='_' && q%11==0))
                    lb[i][p]=bound(i,p,p);
            }
        }
        states.resize(m+1);
        for(int j=0;j<k;j++){
            auto old=states;
            fill(states.begin(),states.end(),Opt{});
            int a=cuts[j],b=cuts[j+1];
            for(int i=1;i<m;i++)if(old[i].ways)visit(i,a,old[i].cost,old[i].ways,a);
            for(int p=a;p<b;p++)visit(0,p,0,1,p);
        }
    }
};
int main(){
    while(true){
        Solve q;int k;
        if(!(cin>>q.cap>>q.s>>k))break;
        try{q.run(k);}catch(Stop&){q.ans.cost=-1;}
        cout<<q.ans.cost<<" "<<q.ans.ways<<" "<<q.nodes<<endl;
    }
}
