#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <ctime>
#include <iostream>
#include <iomanip>
#include <string>
#include <vector>
using namespace std;
struct Cell {int run,pos;};
struct State {
    unsigned char tape[48]={},counts[12]={};
    int g=0,b=0;
    double e=0;
};
double delta[12][90];
signed char change[1<<19];
vector<Cell> sites[83];
int order_by_size[83];
array<int,6> path,best,perfect;
long long visits,eligible,better,tied,nperfect;
int maxg,limit;
double base,high;
bool band(int d){return d>=3 && d<=9;}
void init(){
    // Inserting a hit breaks one old gap and creates up to two new gaps.
    for(int mask=0;mask<(1<<19);mask++){
        int l=1,r=1;
        while(l<=9 && !(mask&(1<<(9-l))))l++;
        while(r<=9 && !(mask&(1<<(9+r))))r++;
        change[mask]=int(band(l))+band(r)-band(l+r);
    }
}
long double choose(int n,int k){
    if(n<k || k<0)return 0;
    long double x=1;
    for(int i=1;i<=k;i++)x=x*(n+1-i)/i;
    return x;
}
void setup(int j,int n){
    long double prev=0;
    for(int k=1;k<=n;k++){
        long double cur=0;
        for(int d=3;d<=9;d++)cur+=(n-d)*choose(n-d-1,k-2)/choose(n,k);
        delta[j][k-1]=cur-prev;
        prev=cur;
    }
}
void add(State& s,int x){
    for(auto c:sites[x]){
        int k=s.counts[c.run]++;
        s.g+=(k!=0);
        s.e+=delta[c.run][k];
        unsigned u;
        int j=c.pos-9;
        memcpy(&u,s.tape+(j>>3),sizeof u);
        s.b+=change[(u>>(j&7))&((1<<19)-1)];
        s.tape[c.pos>>3]|=1<<(c.pos&7);
    }
}
void visit(int depth,int start,const State& cur){
    for(int i=start;i<=limit-6+depth;i++){
        State s=cur;
        path[depth]=order_by_size[i];
        add(s,path[depth]);
        if(depth<5){visit(depth+1,i+1,s);continue;}
        ++visits;
        if(s.g<6)continue;
        ++eligible;
        double v=(s.b-s.e)/s.g;
        if(v>base+1e-13)++better;
        if(abs(v-base)<=1e-13)++tied;
        if(v>high+1e-13){high=v;best=path;}
        if(s.b==s.g){
            if(s.g>maxg){maxg=s.g;nperfect=0;perfect=path;}
            if(s.g==maxg)++nperfect;
        }
    }
}
int main(int argc,char**argv){
    unsigned endianness=1;
    if(*reinterpret_cast<unsigned char*>(&endianness)!=1)return 2;
    limit=argc>1?stoi(argv[1]):83;
    init();
    string name;
    int id,reps;
    while(cin>>name>>id>>reps){
        for(auto& row:sites)row.clear();
        int dummy;
        for(int j=0;j<32;j++)cin>>dummy;
        int run=0,basepos=10;
        for(int i=0;i<9;i++){
            int n,m;cin>>n;
            vector<int> row(n);
            for(auto& x:row)cin>>x;
            cin>>m;
            while(m--){
                int l,r;cin>>l>>r;
                if(i>=4)continue;
                if(basepos+r-l>350 || r-l>=90 || run>=12)return 3;
                setup(run,r-l);
                for(int j=l;j<r;j++)sites[row[j]].push_back({run,basepos+j-l});
                basepos+=r-l+10;
                ++run;
            }
        }
        if(name!="forcedP")continue;
        for(int i=0;i<limit;i++)order_by_size[i]=i;
        stable_sort(order_by_size,order_by_size+limit,[](int i,int j){return sites[i].size()>sites[j].size();});
        visits=eligible=better=tied=nperfect=0;
        maxg=0;high=-2;
        State plant;
        for(int i=0;i<6;i++)add(plant,i);
        if(plant.g!=25 || plant.b!=25)return 4;
        base=(plant.b-plant.e)/plant.g;
        visit(0,0,State{});
        cout<<setprecision(16)<<id<<" "<<visits<<" "<<eligible<<" "<<better<<" "<<tied<<" "<<base<<" "<<high;
        for(int x:best)cout<<" "<<x;
        cout<<" "<<maxg<<" "<<nperfect;
        for(int x:perfect)cout<<" "<<x;
        cout<<endl;
        if(double(clock())/CLOCKS_PER_SEC>=1800)return 5;
    }
}
