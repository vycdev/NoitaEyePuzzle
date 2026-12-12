// Apply inverse denominator once per pair of plaintext coefficients.
// The numerator commutes with it modulo z^135.
#define MIX
#include "sweep.cpp"
using U=unsigned long long;
Packet inverse(const Packet &x,int d,int e){
    Packet y=x;
    for(int j=0;j<9;j++)for(int k=4;k<length[j];k++)
        y[j][k]=mod(x[j][k]-d*y[j][k-4]-(k<33?0:e*y[j][k-33]));
    return y;
}
int main(){
    build();
    auto x=read();
    Matrix mat;
    for(int k=0;k<96;k++){
        int a,b,d,e,s;cin>>a>>b>>d>>e>>s;
        auto y=inverse(read(),d,e);
        mat.generate(y,4,33,0,a,b);
        for(int bank=0;bank<3;bank++)assert(mat.fits(0,135,s,bank));
    }
    U totals[3][2]={},subset[3][2]={};
    for(int d=0;d<83;d++){
        for(int e=0;e<83;e++){
            auto y=inverse(x,d,e);
            for(int a=0;a<83;a++)for(int b=0;b<83;b++){
                mat.generate(y,4,33,0,a,b);
                for(int s=1;s<83;s++){
                    for(int h=2;h>=0;--h){
                        if(!mat.fits(66,135,s,h))break;
                        bool early=mat.fits(0,66,s,h);
                        totals[h][1]++;
                        totals[h][0]+=early;
                        if(a*d==0 && b*e==0){
                            subset[h][1]++;
                            subset[h][0]+=early;
                        }
                    }
                }
            }
        }
        cout<<"done "<<d+1<<endl;
    }
    for(auto &row:totals)cout<<row[0]<<' '<<row[1]<<' ';
    for(auto &row:subset)cout<<row[0]<<' '<<row[1]<<' ';
    cout<<endl;
}
