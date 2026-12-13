// Bound a pair's score advantage allowing arbitrary source windows.
// Costs are negative natural logs in millionths with directed integer rounding.
#include <iostream>
#include <array>
#include <vector>
#include <string>
#include <algorithm>
#include <ctime>
#include <cmath>
using namespace std;
constexpr int N=29*29*29*29;
constexpr int lengths[]={98,101,102,113,117,118,119,123,136};
int cost[2][N],maxlog[2],f[64][41][82],g[64][41][82];
int main(int argc,char **argv){
    auto start=clock();
    int lang=atoi(argv[1]);
    for(int l=0;l<2;l++){
        maxlog[l]=21000000;
        for(int i=0;i<N;i++){cin>>cost[l][i];maxlog[l]=min(maxlog[l],cost[l][i]);}
    }
    for(int k=0;k<64;++k) for(int t=0;t<41;++t)
        for(int x=0;x<82;++x) {
            int a=k/8+1,b=k%8+1,u=(x/2+a*(1+x%2)+t)%41;
            int v=x%2^((b*u+t)%41%2),z=2*((u+b*v+a)%41)+v;
            f[k][t][x]=z; g[k][t][z]=x;
        }
    vector<string> rows;
    string s;
    vector<vector<long long>> truecost;
    while(cin>>s){
        for(char &x:s)x-=65;
        rows.push_back(s);
        vector<long long> prefix(s.size()+1);
        for(int i=3;i<s.size();++i)
            prefix[i+1]=prefix[i]+cost[lang][((s[i-3]*29+s[i-2])*29+s[i-1])*29+s[i]]+1;
        truecost.push_back(move(prefix));
    }
    long long checked=0, refine=0, ge=0,worst=-10000000000LL;
    int example[7]={};
    for(int p=0;p<64;++p)for(int q=0;q<64;++q)if(p!=q){
        unsigned char map[136][29];
        for(int t=1;t<=135;++t)for(int x=0;x<29;++x)
            map[t][x]=g[q][t%41][f[p][t%41][x]];
        long long margin[29][2][9];
        for(auto &a:margin)for(auto &b:a)fill(b,b+9,-1000000LL);
        bool has=false;
        for(int j=0;j<rows.size();++j){
            auto &r=rows[j];auto &c=truecost[j];
            for(int i=0;i+98<=r.size();++i){
                ++checked;
                int len=min(136,int(r.size())-i),bad=0,last=-10;
                unsigned char data[136];
                bool done=false;
                // Even perfect terms cannot offset enough forced penalties.
                for(int t=1;t<len;++t){
                    int y=data[t]=map[t][r[i+t]];
                    if(y>=29)last=t;
                    if(t>=4 && t-last<=3){
                        bad++;
                        if(bad*20723265LL>c[i+len]-c[i+3]+1000000LL){
                            if(t<98) {done=true;break;}
                        }
                    }
                }
                if(done) continue;
                ++refine;
                for(int l=0;l<2;++l){
                    long long alt=0;
                    int context=0,ix=0,prev=-10;
                    for(int t=1;t<len;++t){
                        int y=data[t];
                        if(y>=(l?29:26))prev=t;
                        context=(context%24389)*29+y;
                        if(t<4)continue;
                        alt+=t-prev<=3?20723265:cost[l][context];
                        if(t+1!=lengths[ix])continue;
                        long long d=c[i+t+1]-c[i+3]-alt;
                        if(d>worst){
                            worst=d;int w[]={p,q,j,i,t+1,l,r[i]};
                            copy(w,w+7,example);
                        }
                        if(d>=-10000){++ge;has=true;}
                        auto &m=margin[(int)r[i]][l][ix++];
                        m=max(m,d);
                    }
                }
            }
        }
        if(has) for(int h=0;h<29;++h)for(int l=0;l<2;++l){
            long long sum=0;
            for(auto x:margin[h][l])sum+=x;
            if(sum>=-10000) cout<<"U "<<p<<" "<<q<<" "<<h<<" "<<l<<" "<<sum<<"\n";
        }
    }
    cout<<"END "<<checked<<" "<<refine<<" "<<ge<<" "<<worst;
    for(int x:example)cout<<" "<<x;
    cout<<" "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
