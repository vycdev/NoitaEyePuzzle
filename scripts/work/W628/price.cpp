// Solve a fractional relaxation by pricing legal single-slot schedules.
// Floating point proposes nonnegative weights. Independent exact checks in Python.
#include <iostream>
#include <vector>
#include <algorithm>
#include <cmath>
#include <random>
#include <iomanip>
using namespace std;
using mask=__uint128_t;
inline mask bit(int v){return mask(1)<<v;}
const int M=800;
int uses,n,cap,num,base[9],len[9],rankv[M],prevv[M],id[9][83];
mask overlap[M],blockedBy[9][83];
int bonus[83],sumBonus;
double inv[M][M],vals[M],y[M],direction[M],score[M],dp[M];
bool choosev[M];
struct Pattern{
    mask fixed;
    vector<int> group;
    mask blocked[9];
    double price(bool trace,vector<int>& column){
        double value=0;
        for(int v:group){
            value+=bonus[v]-score[uses+v+1];
            if(trace)column.push_back(uses+v+1);
        }
        for(int p=0;p<9;p++){
            int b=base[p],e=b+len[p];
            for(int v:group){
                int j=id[p][v];
                if(j){value+=score[j];if(trace)column.push_back(j);}
            }
            dp[b]=0;
            for(int j=b+1;j<=e;j++){
                double take=(blocked[p]&bit(rankv[j]))?-1:score[j]+dp[prevv[j]];
                choosev[j]=take>dp[j-1];
                dp[j]=max(take,dp[j-1]);
            }
            value+=dp[e];
            if(trace)for(int j=e;j>b;){
                if(choosev[j]){column.push_back(j);j=prevv[j];}else j--;
            }
        }
        return value;
    }
};
vector<Pattern> patterns;
double cost=1;
double price(vector<int>& col,int& sign,double& obj,bool check){
    double best=0;
    for(int i=uses+1;i<=n;i++){
        score[i]=check?max(0.,y[i]):y[i];
        if(!check && -y[i]>best){best=-y[i];col={i};sign=1;obj=0;}
    }
    for(int i=1;i<=uses;i++){
        score[i]=check?max(0.,-y[i]):-y[i];
        if(!check && y[i]>best){best=y[i];col={i};sign=-1;obj=0;}
        if(!check && -y[i]-cost>best){best=-y[i]-cost;col={i};sign=1;obj=-cost;}
    }
    if(!check && best>1e-7)return best;
    if(!check && -y[0]>best){best=-y[0];col={0};sign=1;obj=0;}
    int which=-1;
    for(int h=0;h<num;h++){
        double r=patterns[h].price(false,col)-(check?0:y[0]);
        if(r>best+1e-9){best=r;which=h;}
    }
    if(which!=-1){
        col={0}; sign=1; obj=0;for(int v:patterns[which].group)obj+=bonus[v];
        patterns[which].price(true,col);
    }
    return best;
}
int main(){
    cin>>cap>>num;
    for(int p=0;p<9;p++){
        cin>>len[p];base[p]=n;
        for(int j=1;j<=len[p];j++){
            n++;
            int v,r,m;cin>>v>>r>>m;rankv[n]=v;prevv[n]=base[p]+r;id[p][v]=n;
            while(m--){int w;cin>>w;overlap[n]|=bit(w);}
        }
    }
    for(int p=0;p<9;p++)for(int j=base[p]+1;j<=base[p]+len[p];j++){
        for(int v=0;v<83;v++)if(v==rankv[j] || overlap[j]&bit(v))blockedBy[p][v]|=bit(rankv[j]);
    }
    for(int& v:bonus){cin>>v;sumBonus+=v;}
    uses=n;n+=83;patterns.resize(num);
    for(auto& a:patterns){
        int m;cin>>m;
        while(m--){
            int v;cin>>v;a.group.push_back(v);a.fixed|=bit(v);
            for(int p=0;p<9;p++)a.blocked[p]|=blockedBy[p][v];
        }
    }
    mt19937 gen(628);
    for(int i=0;i<=n;i++){
        inv[i][i]=1;vals[i]=(i?1:cap)+1e-5*(gen()%10000)/10000.;
        y[i]=i && i<=uses?-1:0;
    }
    vector<int> basis[M];
    for(int i=1;i<=uses;i++)basis[i]={i};
    double best=-1e9;
    for(int t=0;t<150000;t++){
        int sign=1;double obj=0;vector<int> col;
        double rc=price(col,sign,obj,false);
        if(t%500==0 || rc<1e-7){
            double bound=sumBonus-cap*price(col,sign,obj,true);
            for(int j=1;j<=n;j++)bound+=j<=uses?score[j]:-score[j];
            cerr<<t<<" "<<bound<<" "<<rc<<endl;
            if(bound>best){
                best=bound;cout<<setprecision(12)<<t;
                for(int j=1;j<=n;j++)cout<<" "<<score[j];
                cout<<endl;
            }
            if(rc<1e-7){
                if(cost>=8)break;
                for(int i=0;i<=n;i++)if(basis[i].size()==1 && basis[i][0]>0 && basis[i][0]<=uses){
                    for(int j=0;j<=n;j++)y[j]-=7*inv[i][j];
                }
                cost=8;
                continue;
            }
            rc=price(col,sign,obj,false);
        }
        int r=-1;
        double ratio=1e100;
        for(int i=0;i<=n;i++){
            double z=0;
            for(int j:col)z+=inv[i][j];
            direction[i]=z*sign;
            if(direction[i]>1e-7 && vals[i]/direction[i]<ratio){
                r=i;ratio=vals[i]/direction[i];
            }
        }
        if(r<0)break;
        double mult=1/direction[r];
        basis[r]=sign==1?col:vector<int>{};
        vals[r]=ratio;
        for(int j=0;j<=n;j++){inv[r][j]*=mult;y[j]+=rc*inv[r][j];}
        for(int i=0;i<=n;i++)if(i!=r && abs(direction[i])>1e-11){
            vals[i]-=direction[i]*ratio;
            for(int j=0;j<=n;j++)inv[i][j]-=direction[i]*inv[r][j];
        }
    }

    for(int i=0;i<=n;i++)if(vals[i]>.0001 && basis[i].size()>1){
        cerr<<"slot "<<vals[i];
        for(int j:basis[i])if(j>uses)cerr<<" "<<j-uses-1;
        cerr<<endl;
    }
}
