// Ignore the opening for absolute sites; preserve any subset of its seen flags.
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;
using M=__uint128_t;
M bit(int i){return M(1)<<i;}
int pc(M m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
int length_,cap,table[4],type[128],previous_[128];
long long cases=0,passed=0;
int least=84;
vector<M> output;
struct Hit{int a;M between;int d;};
vector<Hit> hits;
void emit(M mask,long long copies){
    cases+=copies;
    int count=pc(mask);
    least=min(least,count);
    if(count<=cap){
        passed+=copies;
        output.push_back(mask);
    }
}
// First traversal: branch only if an uncertain flag changes the current action.
void walk(int t,int s,M back,long long ways){
    while(t<length_){
        int v=table[2*s+(type[t]==1)];
        if(type[t]==2){
            int w=table[2*s+1];
            if(w==v)ways*=2;
            else walk(t+1,w%2,w>=2?back|bit(t):back,ways);
        }
        if(v>=2)back|=bit(t);
        s=v%2;
        ++t;
    }
    M mask=0;
    for(Hit e:hits){
        int b=pc(back&e.between);
        mask|=bit(back&bit(e.a)?82-b:e.d-b);
    }
    emit(mask,ways);
}
// Second traversal: enumerate actual retained label flags by sorted label.
// Last-use timestamps are stored separately for both ends.
void replay(int retained,int *flag){
    M piles[2]={},mask=0;
    int state=1;
    for(int t=0;t<length_;++t){
        int a=previous_[t];
        if(a>=0){
            int end=(piles[1]&bit(a))!=0;
            int d=pc(piles[end]>>(a+1));
            mask|=bit(end?82-d:d);
            piles[end]^=bit(a);
        }
        int v=table[2*state+(a>=0||bool(retained&flag[t]))];
        piles[v/2]|=bit(t);
        state=v&1;
    }
    emit(mask,1);
}
int main(int argc,char**argv){
    assert(argc==5);
    int rev=atoi(argv[1]),cut=atoi(argv[2]);
    cap=atoi(argv[3]);
    int n;cin>>n;
    length_=n-cut;assert(length_>0&&length_<128);
    vector<int> row(n);
    for(auto &x:row)cin>>x;
    set<int> header(row.begin(),row.begin()+cut);
    set<int> suffix(row.begin()+cut,row.end());
    map<int,int> flags;
    int q=0;
    for(int x:header)if(suffix.count(x))flags[x]=1<<q++;
    int flag[128]={};
    for(int t=0;t<length_;++t){
        int g=row[cut+t],a=-1;
        if(!rev){
            set<int> seen;
            M gap=0;
            for(int j=t-1;j>=0;--j){
                if(row[cut+j]==g){a=j;break;}
                if(seen.insert(row[cut+j]).second)gap|=bit(j);
            }
            if(a>=0)hits.push_back({a,gap,pc(gap)});
            type[t]=a>=0?1:header.count(g)?2:0;
        }else{
            for(int j=0;j<t;++j)if(row[cut+j]==g)a=j;
            previous_[t]=a;
            flag[t]=flags[g];
        }
    }
    auto begin=chrono::steady_clock::now();
    for(int code=0;code<256;++code){
        for(int j=0;j<4;++j)table[j]=code>>(2*j)&3;
        if(!rev)walk(0,0,0,1);
        else for(int i=0;i<1<<q;++i)replay(i,flag);
    }
    assert(cases==256ll<<q);
    sort(output.begin(),output.end());
    output.erase(unique(output.begin(),output.end()),output.end());
    FILE*f=fopen(argv[4],"wb");assert(f);
    assert(fwrite(output.data(),16,output.size(),f)==output.size());fclose(f);
    cout<<q<<" "<<cases<<" "<<passed<<" "<<least<<" "<<output.size()<<" "<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
}
