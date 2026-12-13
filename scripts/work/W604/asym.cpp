// Fixed opener subset. Exhaust closer subsets against residual panel counts.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cassert>
#include <iostream>
#include <chrono>
using namespace std;
using B=__uint128_t;
inline B bit(int x){return B(1)<<x;}
inline int countset(B m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
inline int first(B m){return uint64_t(m)?__builtin_ctzll(m):64+__builtin_ctzll(m>>64);}
struct Panel {
    vector<int> row;
    B canFollow[83]={}; // first close after this opener
    B canFinish[83]={}; // last close after this opener
    B nn[7]={}; // >=k
    int f[83]={};
    int capacity(B m)const{
        int u=0;
        for(int i=1;i<=6 && nn[i];i++)u+=countset(m&nn[i]);
        return u;
    }
} panel[9];
B allowed[83];
int n,k,method;
long long visits=0,passed=0,subtrees=0,counts=0,solutions=0,bySize[10]={};
auto startTime=chrono::steady_clock::now();
bool stopped=false;
double runtime(){return chrono::duration<double>(chrono::steady_clock::now()-startTime).count();}
struct Limits {
    B follow[9]={},finish[9];
    int target[9]={};
    Limits(){for(auto &a:finish)a=~B(0);}
};

void write(B m){
    for(;m;m&=m-1)cout<<first(m)<<",";
    cout<<" ";
}

void match(B a,B b,B free,const int *need){
    subtrees++;
    int few=10000,idx=-1;
    for(int j=0;j<9;j++){
        if(need[j]<0)return;
        if(need[j]<6)free&=~panel[j].nn[need[j]+1];
    }
    for(int j=0;j<9;j++)if(need[j]){
        auto &p=panel[j];
        int sum=p.capacity(free);
        if(sum<need[j])return;
        int score=method?countset(p.nn[1]&free):sum-need[j];
        if(score<few){few=score;idx=j;}
    }
    if(idx==-1){
        counts++;
        for(auto &p:panel){
            int bal=0;
            for(int x:p.row){
                bal+=int(bool(bit(x)&a))-int(bool(bit(x)&b));
                if(bal<0)return;
            }
            assert(!bal);
        }
        solutions++;
        write(a);write(b);cout<<"\n";
        return;
    }
    B options=free&panel[idx].nn[1];
    if(!method && few==0){
        int next[9];
        for(int j=0;j<9;j++)next[j]=need[j]-panel[j].capacity(options);
        match(a,b|options,free&~options,next);
        return;
    }
    // First selected rank in the chosen equation. Earlier alternatives
    // are excluded from later siblings, not from their own subtrees.
    while(options){
        int x=first(options);
        options&=options-1;
        free&=~bit(x);
        int next[9];
        for(int j=0;j<9;j++)next[j]=need[j]-panel[j].f[x];
        match(a,b|bit(x),free,next);
    }
}
void enumerate(B a,B avail,int at,int depth,const Limits &s){
    for(int x=at;x<n;x++){
        if(stopped)return;
        visits++;
        if(!(visits%1000000)){
            if(runtime()>900){stopped=true;return;}
            if(visits%50000000==0)cerr<<"sets "<<visits<<" seconds "<<runtime()<<" trees "<<subtrees<<"\n";
        }
        B current=a|bit(x);
        B free=avail&allowed[x];
        Limits next;
        int used=0;
        bool possible=true;
        for(int j=0;j<9;j++){
            auto &p=panel[j];
            next.target[j]=s.target[j]+p.f[x];
            next.follow[j]=s.follow[j]|p.canFollow[x];
            next.finish[j]=s.finish[j]&p.canFinish[x];
            if(next.target[j]){
                used++;
                if(!(free&next.finish[j])){possible=false;break;}
            }
        }
        // Adding more openers cannot enlarge the closing universe or
        // move the last opener earlier. This cut applies to descendants.
        if(!possible)continue;
        if(depth<k)enumerate(current,free,x+1,depth+1,next);
        if(used<3)continue;
        B cand=free;
        for(int j=0;j<9;j++){
            if(next.target[j]) cand&=next.follow[j];
            else cand&=~panel[j].nn[1];
        }
        if(!cand)continue;
        for(int j=0;j<9;j++){
            if(next.target[j] && !(cand&next.finish[j])){possible=false;break;}
        }
        if(!possible)continue;
        passed++;bySize[depth]++;
        match(current,0,cand,next.target);
    }
}
int main(int argc,char **argv){
    method=atoi(argv[1]);
    cin>>n>>k;
    B all=bit(n)-1;
    for(int x=0;x<n;x++)allowed[x]=all&~bit(x);
    B seen=0;
    for(auto &p:panel){
        int len;cin>>len;
        p.row.resize(len);
        int prev=-1;
        for(int &x:p.row){
            cin>>x;seen|=bit(x);
            p.f[x]++;
            if(prev!=-1)allowed[prev]&=~bit(x);
            prev=x;
        }
        for(int x=0;x<n;x++){
            assert(p.f[x]<=6);
            for(int j=1;j<=p.f[x];j++)p.nn[j]|=bit(x);
            if(!p.f[x]){p.canFinish[x]=all;continue;}
            B earlier=0,later=0;
            for(int v:p.row){if(v==x)break;earlier|=bit(v);}
            for(int i=len-1;i>=0 && p.row[i]!=x;i--)later|=bit(p.row[i]);
            p.canFollow[x]=all&~earlier;
            p.canFinish[x]=later;
        }
    }
    assert(seen==all);
    startTime=chrono::steady_clock::now();
    enumerate(0,all,0,1,Limits());
    cout<<"stats "<<visits<<" "<<passed<<" "<<subtrees<<" "<<counts<<" "<<solutions<<" "<<runtime()<<" "<<stopped;
    for(int i=1;i<=k;i++)cout<<" "<<bySize[i];
    cout<<"\n";
}
