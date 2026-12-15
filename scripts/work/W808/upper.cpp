#include "affine.h"
using FourScores=array<Wide,4>;

FourScores evaluate(const Nine& rows,const Packed& pack,const Bases& B,bool check){
    FourScores values;
    for(int b:{0,1})for(int d:{0,1}){
        Bits plus;
        for(int i=d?0:1;i<(d?41:83);i+=d?1:2){
            auto& bit=pack.glyph[B[b][i]];
            for(int j=0;j<NW;j++)plus.v[j]|=bit.v[j];
        }
        values[2*b+d]=pack.score(plus);
    }
    if(check){
        auto v=direct(rows,B);
        for(int z=0;z<4;z++){
            Wide x=0;
            for(auto& row:v[z])x+=Wide(row[0]*row[3]-row[1]*row[2])*(DEN/row[0]);
            assert(values[z]==x);
        }
    }
    return values;
}

void upper(const Nine& rows,const Bases& B,Stream& seed){
    Packed pack(rows);
    auto s=evaluate(rows,pack,B,true);
    auto best=*max_element(s.begin(),s.end());
    for(auto x:s){number(x);cout<<" ";}
    for(int arm:{0,1}){
        Stream stream(seed.gen());
        int n=0,hits=0;
        while(n<1999 && hits<20){
            auto pi=stream.random(arm?83:74);
            Bases P;
            for(int b:{0,1})for(int j=0;j<83;j++)
                P[b][j]=arm?pi[B[b][j]]:B[b][pi[j]];
            // The common pi on deck labels is a common inverse relabelling on rows.
            auto values=evaluate(rows,pack,P,n==0);
            hits+=*max_element(values.begin(),values.end())>=best;
            n++;
        }
        cout<<n<<" "<<hits<<" ";
    }
    cout<<"\n";
}
int main(int argc,char** argv){
    assert(argc==5);
    int A=stoi(argv[1]),fixed=stoi(argv[2]);
    Stream mapping(stoull(argv[3])),seed(stoull(argv[4]));
    Bases B;read_exact(B);
    int count[8]{};
    for(int j=0;j<600;j++){
        Draw a;
        a.read(A);
        for(int q=0;q<2;q++){
            a.load(q);
            for(int f:{1,3})for(int b:{0,1}){
                int cell=4*q+f-1+b;
                int &i=count[cell];
                if(i==500)continue;
                Rule rule=choose(b,f,i,fixed);
                if(!rule.legal(a,B))continue;
                auto pi=rule.mapping(a,B,mapping);
                auto rows=rule.simulate(a,B,pi);
                cout<<cell<<" ";
                upper(rows,B,seed);
                i++;
            }
        }
    }
    for(int n:count)assert(n==500);
}
