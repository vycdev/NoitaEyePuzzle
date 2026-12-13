#include <algorithm>
#include <cassert>
#include <iostream>
#include <ctime>
using namespace std;
constexpr int impossible=-10000;
struct Line {int score[2][83];};
int main(){
    int n,m,H,B;
    while(cin>>n>>m>>H>>B){
        Line buf[2][51];
        Line *cur=buf[0],*nextline=buf[1];
        for(int i=0;i<=B;i++)for(auto& x:cur[i].score)fill(x,x+m,impossible);
        cur[0].score[0][H]=0;
        int u=H;
        for(int i=1;i<=n;i++){
            int y;cin>>y;
            if(y<0){ // new fixed prefix
                for(int d=0;d<=B;d++){
                    int best=impossible;
                    for(auto& x:cur[d].score){
                        best=max(best,*max_element(x,x+m));fill(x,x+m,impossible);
                    }
                    cur[d].score[0][-y-1]=best;
                }
                u=-y-1;
                continue;
            }
            int r=y-(y>u);
            for(int d=0;d<=B;d++){
                // Free output: best predecessor except the wire value emitted.
                for(int err=0;err<=1;err++){
                    int first=impossible,second=impossible,arg=-1;
                    if(d>=err)for(int w=0;w<m;w++){
                        int z=cur[d-err].score[1][w];
                        if(err)z=max(z,cur[d-err].score[0][w]);
                        if(z>first){second=first;first=z;arg=w;}
                        else second=max(second,z);
                    }
                    for(int v=0;v<m;v++)nextline[d].score[err][v]=(v==arg?second:first);
                }
                for(int w=0;w<m;w++){
                    int v=r+(r>=w);
                    int& z=nextline[d].score[0][v];
                    z=max(z,cur[d].score[0][w]);
                }
                for(auto& x:nextline[d].score)for(int v=0;v<m;v++)if(x[v]>=0)x[v]+=v!=y;
            }
            swap(cur,nextline);u=y;
        }
        int best=0;
        for(int d=0;d<=B;d++){
            for(auto& x:cur[d].score)best=max(best,*max_element(x,x+m));
            cout<<best<<" ";
        }
        cout<<"\n";
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
