// Second computation. Propagate both contributions forward from each event.
// Test columns from the last fully overlapping clock towards earlier clocks.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <algorithm>
using namespace std;
using Wide=unsigned __int128;
const Wide limit=(Wide(1)<<83)-1;
Wide masks[83][83][3];
int sizes[9];
int get(){
    int x;
    int success=scanf("%d",&x);
    assert(success==1);
    return x;
}
struct Inputs{
    int values[9][135]={};
    Inputs(){
        for(int j=0;j<9;j++)
            for(int t=0;t<sizes[j];t++)values[j][t]=get();
    }
};
struct Scan{
    uint8_t rows[135][9];
    void scatter(const Inputs& c,int d,int e,int kind,int a,int b){
        for(int j=0;j<9;j++){
            int y[175]={};
            for(int k=0;k<sizes[j];k++){
                int z=c.values[j][k];
                int x=(y[k]+z+83*166)%83;
                rows[k][j]=x;
                y[k+d]-=a*(kind>=2?x:z);
                y[k+e]-=b*(kind%2?x:z);
            }
        }
    }
    bool check(int scale,int bank,bool late){
        const auto *r=masks[scale];
        for(int k=late?96:65;k>=(late?66:0);k--){
            const auto v=rows[k];
            Wide h=r[v[0]][bank]&r[v[1]][bank]&r[v[2]][bank]&r[v[3]][bank]&r[v[4]][bank];
            if(!(h&r[v[5]][bank]&r[v[6]][bank]&r[v[7]][bank]&r[v[8]][bank]))return false;
        }
        if(late)for(int k=134;k>=97;k--){
            Wide h=limit;
            for(int j=8;j>=0;j--)if(k<sizes[j])h&=r[rows[k][j]][bank];
            if(!h)return false;
        }
        return true;
    }
};
void setup(){
    for(int h=0;h<3;h++){
        Wide m=0;
        int n=get();
        while(n--)m|=Wide(1)<<get();
        for(int u=1;u<83;u++)for(int x=0;x<83;x++){
            int z=u*x%83;
            masks[u][x][h]=((m>>z)|(m<<(83-z)))&limit;
        }
    }
    for(int &n:sizes)n=get();
    assert(*min_element(sizes,sizes+9)==97);
}
#ifndef MIX
int main(){
    setup();
    Inputs eye;
    Scan scan;
    for(int d=1;d<40;d++)for(int e=d+1;e<41;e++)for(int kind=0;kind<4;kind++){
        int a0=get(),b0=get(),s0=get();
        Inputs pos;
        scan.scatter(pos,d,e,kind,a0,b0);
        assert(scan.check(s0,0,true)&&scan.check(s0,0,false));
        int totals[6]={};
        for(int b=82;b>=0;b--)for(int a=82;a>=0;a--){
            scan.scatter(eye,d,e,kind,a,b);
            for(int u=82;u>0;u--){
                if(!scan.check(u,2,true))continue;
                totals[5]++;
                totals[4]+=scan.check(u,2,false);
                for(int h=0;h<2;h++)if(scan.check(u,h,true)){
                    totals[2*h+1]++;
                    totals[2*h]+=scan.check(u,h,false);
                }
            }
        }
        for(int v:totals)printf("%d ",v);
        puts("");
        fflush(stdout);
    }
}
#endif
