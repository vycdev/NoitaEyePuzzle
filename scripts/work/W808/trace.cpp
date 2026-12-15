#include "practice.h"
using Trace=array<array<uint16_t,5>,6>; // H same, clean same, touched same J, clean different, J different
void trace(const Draw& a,const Nine& rows,Rule rule,const Bases& B){
    auto &k=a.k;
    auto pos=inverse(B[rule.b]);
    Trace hist{};
    // Back-project each post-move exchange endpoint to a candidate start site
    // under uninterrupted motion. Test membership in these masks below.
    bool mask[30][25][83]{};
    for(int u=0;u<a.A;u++)for(int x=0;x<N;x++)if(k.swaps[u][x]!=x){
        int y=x,z=x;
        for(int h=0;h<=12;h++){
            mask[u][12+h][y]=mask[u][12-h][z]=true;
            y=k.S[y];z=k.inv[z];
        }
    }
    for(int p=0;p<9;p++){
        auto &r=rows[p];
        auto &tx=a.text[p];
        for(int i=51;i<=L[p];i++){
            int h=0,site=k.read[tx[i]];
            bool touch=false,hit=false;
            for(int j=i+1;j<=min(i+12,L[p]);j++){
                bool plus=rule.up(pos[r[j-1]]);
                h+=plus?1:-1;
                int u=tx[j-1],dest=plus?k.inv[site]:k.S[site];
                site=k.swaps[u][dest];
                touch|=dest!=site;
                hit|=mask[u][12+h][k.read[tx[i]]];
                assert(hit==touch);
                bool same=tx[i]==tx[j];
                assert((site==k.read[tx[j]])==(r[i]==r[j]));
                if(h)continue;
                assert(touch || (r[i]==r[j])==same);
                auto& v=hist[(j-i)/2-1];
                v[0]+=same;
                v[1]+=same&&!touch;
                v[2]+=same&&touch&&r[i]==r[j];
                v[3]+=!same&&!touch;
                v[4]+=!same&&r[i]==r[j];
            }
        }
    }
    if(fwrite(&hist,sizeof(hist),1,stdout)!=1)abort();
}

int main(int argc,char** argv){
    assert(argc==3);
    int A=stoi(argv[1]);
    Stream stream(stoull(argv[2]));
    Bases B;read_exact(B);
    int count[8]{};
    for(int j=0;j<5450;j++){
        Draw a;
        a.read(A);
        for(int q=0;q<2;q++){
            a.load(q);
            for(int f:{1,3})for(int b:{0,1}){
                int cell=4*q+f-1+b;
                int &i=count[cell];
                if(i==4999)continue;
                Rule rule=choose(b,f,i,false);
                if(!rule.legal(a,B))continue;
                auto pi=rule.mapping(a,B,stream);
                auto rows=rule.simulate(a,B,pi);
                putchar(cell);
                trace(a,rows,rule,B);
                i++;
            }
        }
    }
    for(int n:count)assert(n==4999);
}
