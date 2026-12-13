#include <iostream>
#include <vector>
#include <ctime>
#include <array>
#include <random>
#include <algorithm>
#include <cmath>
using namespace std;
using Chart=array<int,83>;
int main(){
    unsigned seed;int m;cin>>seed>>m;
    mt19937 gen(seed);
    vector<vector<int>> parts(m);
    for(auto &p:parts){
        int w;cin>>w;p.resize(w);for(int &v:p)cin>>v;
    }
    int step[16][3]={};
    for(int s=0;s<16;s++){
        step[s][0]=((s&10)?4:0)+((s&4)?1:0);
        step[s][1]=((s&5)?2:0)+((s&2)?8:0);
        step[s][2]=step[s][0]|step[s][1];
    }
    auto score=[&](const Chart&x){
        int loss=0;
        for(auto &p:parts){
            int s=15;
            for(int v:p){
                s=step[s][x[v]];
                if(!s){loss++;s=step[15][x[v]];}
            }
        }
        return loss;
    };
    double start=double(clock())/CLOCKS_PER_SEC;
    auto elapsed=[&](){return double(clock())/CLOCKS_PER_SEC-start;};
    Chart prev{};long long proposals=0;
    for(int k=26;k>=0;k--){
        bool hit=false;
        for(int trial=0;trial<100 && !hit;trial++){
            Chart x;
            if(k<26 && trial%3!=2){
                x=prev;
                int a;
                do a=gen()%83;while(x[a]!=2);
                x[a]=count(x.begin(),x.end(),0)>count(x.begin(),x.end(),1);
            }else{
                for(int j=0;j<83;j++)x[j]=j<k?2:j%2;
                shuffle(x.begin(),x.end(),gen);
            }
            int loss=score(x);
            for(int i=0;i<50000;i++){
                if((proposals&4095)==0 && elapsed()>=120)break;
                if(!loss){
                    prev=x;hit=true;
                    cout<<k<<" ";for(int z:x)cout<<"AB?"[z];cout<<endl;break;
                }
                proposals++;
                Chart y=x;
                int a=gen()%83;
                if(y[a]==2 || gen()%3){
                    int b=gen()%83;
                    if(y[a]==y[b])continue;
                    swap(y[a],y[b]);
                }else{
                    y[a]^=1;
                    if(count(y.begin(),y.end(),y[a])>41)continue;
                }
                int cost=score(y);
                double temp=1.6*exp(-3.2*i/50000.);
                if(cost<=loss || gen()/(1.+gen.max())<exp((loss-cost)/temp)){
                    x=y;loss=cost;
                }
            }
            if(elapsed()>=120)break;
        }
        if(!hit)break;
    }
    cout<<"end "<<proposals<<" "<<elapsed()<<endl;
}
