#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
using M=unsigned __int128;
using State=array<M,14>;
const int order_[2][9]={{3,1,7,5,8,2,6,0,4},{3,1,8,0,7,6,5,4,2}};
int n[9],c[9][135],v[9][135],h[9],attempts,assigned_[9],fixed_[10][9];
vector<int> candidate[9];
double elapsed_[2];
Clock::time_point begin_;
M allow_[83];
void build(int i,int p,int b,bool alt){
    h[i]=(n[i]+9-p)/10;
    set<int> offsets;
    if(i==3)offsets.insert(b);
    else if(!alt){
        int q=n[i]/10,r=n[i]%10;
        int longs=r-(p<r);
        for(int a=0;a<=longs;a++)for(int s=0;s<=9-longs;s++)offsets.insert(a*(q+1)+s*q);
    }else{
        // Suffixes of independently selected subsets, built by convolution.
        offsets.insert(n[i]-h[i]);
        for(int j=0;j<10;j++)if(p!=j){
            auto y=offsets;
            for(int t:y)offsets.insert(t-int((n[i]-1-j)/10+1));
        }
    }
    candidate[i].assign(offsets.begin(),offsets.end());
}
bool gaps(int len){
    for(int d=0;d<14;d++){
        int x[9],m=0;
        for(int j=0;j<len;j++){
            int i=order_[1][j];
            if(h[i]>d){
                int y=v[i][assigned_[i]+d],s=m++;
                while(s&&x[s-1]>y){x[s]=x[s-1];--s;}
                x[s]=y;
            }
        }
        // A 45-site interval can span at most 44 successive edges.
        if(m>1&&x[m-1]-x[0]>44){
            bool fits=false;
            for(int t=1;t<m;t++)if(x[t]-x[t-1]>=39){fits=true;break;}
            if(!fits)return false;
        }
    }
    return true;
}
int walk(int level,const State& u,bool alt){
    if(level==9)return 1;
    int i=order_[alt][level];
    for(int t:candidate[i]){
        if(attempts==20000000)return -1;
        if(!(attempts++%65536)&&elapsed_[alt]+chrono::duration<double>(Clock::now()-begin_).count()>1200)return -1;
        if(alt){
            assigned_[i]=t;
            if(gaps(level+1)){
                int r=walk(level+1,u,true);if(r)return r;
            }
        }else{
            State s=u;
            bool ok=true;
            for(int d=0;d<h[i];d++){
                s[d]&=allow_[v[i][t+d]];
                if(!s[d]){ok=false;break;}
            }
            if(ok){int r=walk(level+1,s,false);if(r)return r;}
        }
    }
    return 0;
}
int main(){
    for(int x=0;x<83;x++)for(int d=0;d<45;d++)allow_[x]|=M(1)<<((x+d)%83);
    State root;root.fill((M(1)<<83)-1);
    for(int plant=1;plant>=0;plant--){
        for(int i=0;i<9;i++){
            cin>>n[i];for(int t=0;t<n[i];t++)cin>>c[i][t];
            if(plant)for(int j=0;j<10;j++)cin>>fixed_[j][i];
        }
        assert(n[3]==100);
        for(int a=1;a<=41;a++){
            for(int i=0;i<9;i++)for(int t=0;t<n[i];t++)v[i][t]=(a*c[i][t])%83;
            if(plant){
                if(a!=31)continue;
                for(int p=0;p<10;p++){
                    for(int i=0;i<9;i++){
                        assigned_[i]=fixed_[p][i];
                        for(int alt=0;alt<2;alt++){
                            build(i,p,fixed_[p][3],alt);
                            assert(binary_search(candidate[i].begin(),candidate[i].end(),assigned_[i]));
                        }
                        candidate[i]={assigned_[i]};
                    }
                    for(int alt=0;alt<2;alt++){
                        begin_=Clock::now();attempts=0;
                        assert(walk(0,root,alt)==1);
                    }
                }
                continue;
            }
            if(max(elapsed_[0],elapsed_[1])>1200)break;
            bool excluded=false;
            for(int b=90;b>=0&&!excluded;b-=10){
                bool feasible=false,cap=false;
                for(int p:{0,1,2,5,6,7,8}){
                    int result[2],tries[2];
                    for(int alt=0;alt<2;alt++){
                        begin_=Clock::now();attempts=0;
                        for(int i=0;i<9;i++)build(i,p,b,alt);
                        result[alt]=walk(0,root,alt);
                        elapsed_[alt]+=chrono::duration<double>(Clock::now()-begin_).count();
                        tries[alt]=attempts;
                    }
                    cout<<a<<" "<<b<<" "<<p<<" "<<result[0]<<" "<<result[1]<<" "<<tries[0]<<" "<<tries[1]<<endl;
                    if(result[0]==-1||result[1]==-1)cap=true;
                    else assert(result[0]==result[1]);
                    if(result[0]==1||result[1]==1){feasible=true;break;}
                }
                excluded=!cap&&!feasible;
            }
        }
    }
    cerr<<"seconds "<<elapsed_[0]<<" "<<elapsed_[1]<<endl;
}
