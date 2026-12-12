// Reference implementation. Quotient out arbitrary shared forcing against E3.
#include <iostream>
#include <cassert>
#include <array>
using namespace std;
using Bits=unsigned __int128;
using Panel=array<int,135>;
using Packet=array<Panel,9>;
Bits mask[3][83][83];
int length[9], width[135];
int order[135][9];
int mod(int v){return (v%83+83)%83;}
void build(){
    for(int h=0;h<3;h++){
        int n;cin>>n;
        for(int j=0;j<n;j++){
            int y;cin>>y;
            for(int s=1;s<=82;s++)for(int x=0;x<83;x++)
                mask[h][s][x]|=Bits(1)<<mod(y-s*x);
        }
    }
    for(int j=0;j<9;j++){
        cin>>length[j];
        if(j!=4)for(int t=0;t<length[j];t++)order[t][width[t]++]=j;
    }
    assert(length[4]==135);
}
Packet read(){
    Packet c={};
    for(int j=0;j<9;j++)for(int t=0;t<length[j];t++)cin>>c[j][t];
    assert(cin);
    for(int j=0;j<9;j++)if(j!=4)for(int t=0;t<length[j];t++)c[j][t]=mod(c[j][t]-c[4][t]);
    c[4].fill(0);
    return c;
}
struct Matrix{
    unsigned char cols[135][8];
    void generate(const Packet& x,int u,int v,int mode,int a,int b){
        for(int j=0;j<9;j++)if(j!=4){
            Panel p;
            const int *s=(mode&2)?p.data():x[j].data();
            const int *l=(mode&1)?p.data():x[j].data();
            for(int k=0;k<length[j];k++){
                int z=x[j][k];
                if(k>=u)z-=a*s[k-u];
                if(k>=v)z-=b*l[k-v];
                p[k]=mod(z);
                cols[k][j-(j>4)]=p[k];
            }
        }
    }
    bool fits(int begin,int end,int scale,int bank) const {
        const auto *m=mask[bank][scale];
        for(int t=begin;t<end;t++){
            Bits ok=m[0];
            // Only 9 panels share clocks 0..96. Account for shorter ones.
            if(t<97){
                for(int j=0;j<8;j++)ok &= m[cols[t][j]];
            }else{
                for(int i=0;i<width[t];i++){
                    int j=order[t][i];ok &= m[cols[t][j-(j>4)]];
                }
            }
            if(!ok)return false;
        }
        return true;
    }
};
#ifndef MIX
int main(){
    build();
    auto x=read();
    Matrix mat;
    for(int u=1;u<=39;u++)for(int v=u+1;v<=40;v++)for(int mode=0;mode<4;mode++){
        int aa,bb,ss;cin>>aa>>bb>>ss;
        auto y=read();
        mat.generate(y,u,v,mode,aa,bb);
        for(int h=0;h<3;h++)assert(mat.fits(0,135,ss,h));
        int totals[3][2]={};
        for(int a=0;a<83;a++)for(int b=0;b<83;b++){
            mat.generate(x,u,v,mode,a,b);
            for(int scale=1;scale<=82;scale++){
                for(int h=2;h>=0;--h){
                    if(!mat.fits(66,135,scale,h))break;
                    totals[h][1]++;
                    totals[h][0]+=mat.fits(0,66,scale,h);
                }
            }
        }
        for(auto &z:totals)cout<<z[0]<<' '<<z[1]<<' ';
        cout<<'\n'<<flush;
    }
}
#endif
