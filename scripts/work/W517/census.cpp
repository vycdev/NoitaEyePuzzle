// Development only. Dense language scores, independent body and pooled optima.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <iostream>
#include <ctime>
using namespace std;
using Order = array<int,6>;
constexpr int lens[]={98,102,117,101,136,123,118,119,113};
constexpr int N=29*29*29;
double quad[N*29][2];
Order keys[720];
int route[720][9][136], src[9][136], wire[9][136];
double value[720][10];
int links[720][10];
double points[720][9][29][2];
int main(int argc,char **argv){
    bool pairs=argc>1;
    Order p{0,1,2,3,4,5};
    int u=0;
    do{
        keys[u]=p;
        for(int b=0;b<9;b++){
            int t=0;
            for(int c:p) for(int j=c+1;j<lens[b];j+=6)
                route[u][b][++t]=j;
            assert(t==lens[b]-1);
        }
        ++u;
    }while(next_permutation(p.begin(),p.end()));
    assert(u==720);
    for(int l=0;l<2;l++){
        int n,ctx[N]={},size=26+3*l;
        cin>>n;
        for(int i=0;i<n;i++){
            int a,b,c,d,k;
            cin>>a>>b>>c>>d>>k;
            int pre=(29*a+b)*29+c;
            ctx[pre]+=k;
            quad[29*pre+d][l]=k;
        }
        for(int i=0;i<N*29;i++){
            int m=0;
            for(int j=i;j;j/=29)m=max(m,j%29);
            quad[i][l]=log(m>=size ? 1e-9 : (quad[i][l]+1)/(ctx[i/29]+size));
        }
    }
    for(int k=0;k<4;k++){
        for(int b=0;b<9;b++)for(int j=0;j<lens[b];j++)cin>>src[b][j];
        assert(cin);
        for(int a=0;a<720;a++){
            bool seen[83]={};
            seen[66]=true;
            for(int b=0;b<9;b++){
                int prev=66;
                for(int t=1;t<lens[b];t++){
                    int x=wire[b][t]=src[b][route[a][b][t]];
                    int r=(x+17*t)%82;
                    prev=r+(r>=prev);
                    seen[prev]=true;
                }
            }
            for(int c=0;c<720;c++){
                double pool[29][2]={};
                links[c][9]=0;
                for(int b=0;b<9;b++){
                    int x[136],id[136],n=lens[b];
                    for(int t=1;t<n;t++){
                        int j=route[c][b][t];
                        x[j]=wire[b][t];
                        id[j]=route[a][b][t];
                    }
                    int tri=(x[1]*29+x[2])*29+x[3],run=1,total=0;
                    double e=0,f=0;
                    for(int j=2;j<n;j++){
                        run=(id[j]==id[j-1]+1)?run+1:1;
                        total+=(run>=4);
                        if(j>=4){
                            int q=((x[j-3]*29+x[j-2])*29+x[j-1])*29+x[j];
                            e+=quad[q][0];
                            f+=quad[q][1];
                        }
                    }
                    links[c][b]=total;
                    links[c][9]+=total;
                    double best=-1e9;
                    for(int h=0;h<29;h++){
                        auto &op=quad[h*N+tri];
                        double en=e+op[0],fi=f+op[1];
                        if(pairs){
                            points[c][b][h][0]=en;
                            points[c][b][h][1]=fi;
                        }
                        pool[h][0]+=en;
                        pool[h][1]+=fi;
                        best=max(best,max(en,fi));
                    }
                    value[c][b]=best;
                }
                double best=-1e9;
                for(auto& row:pool)best=max(best,max(row[0],row[1]));
                value[c][9]=best;
            }
            cout.precision(17);
            cout<<k<<" "<<a<<" "<<count(seen,seen+83,true);
            if(pairs){
                for(int i=0;i<9;i++)for(int j=0;j<i;j++){
                    int rival=-1,structural=-1,keep=-1;
                    double truth=0,other=-1e9;
                    for(int c=0;c<720;c++){
                        double top=-1e9;
                        for(int h=0;h<29;h++)for(int l=0;l<2;l++)
                            top=max(top,points[c][i][h][l]+points[c][j][h][l]);
                        if(c==a){truth=top;continue;}
                        if(top>other){other=top;rival=c;}
                        if(links[c][i]+links[c][j]>keep){
                            keep=links[c][i]+links[c][j];
                            structural=c;
                        }
                    }
                    cout<<" "<<rival<<" "<<truth-other<<" "<<structural<<" "<<keep;
                }
            }else for(int b=0;b<10;b++){
                int rival=a?0:1,structural=rival;
                for(int c=0;c<720;c++)if(c!=a){
                    if(value[c][b]>value[rival][b])rival=c;
                    if(links[c][b]>links[structural][b])structural=c;
                }
                cout<<" "<<rival<<" "<<value[a][b]-value[rival][b]<<" "<<structural<<" "<<links[structural][b];
            }
            cout<<"\n";
            if(a%100==0)cout.flush();
        }
        cerr<<k<<" "<<double(clock())/CLOCKS_PER_SEC<<" CPU seconds cumulative\n";
    }
}
