// Threshold calibration. Input is synthetic. Count only ties for 135.
#include <cstdio>
#include <algorithm>
#include <array>
#include <cassert>
#include <vector>
using namespace std;
using K=array<int,6>;
int y[256][135];
using F=array<int,8>;
int main(){
    for(auto& row:y)for(int& x:row)if(scanf("%d",&x)!=1)return 1;
    K k;
    while(scanf("%d%d%d%d%d%d",&k[0],&k[1],&k[2],&k[3],&k[4],&k[5])==6){
        vector<pair<int,int>> pieces;
        int a=0;
        for(int b:k){
            pieces.emplace_back(b-a+1,b);
            a=b+1;
        }
        sort(pieces.begin(),pieces.end());
        int shift[8][135];
        for(int base=0;base<135;base+=26){
            int end=min(base+26,135);
            vector<int> source;
            for(auto p:pieces)
                for(int s=p.second;s>p.second-p.first;s--)if(base+s<end)source.push_back(base+s);
            assert(int(source.size())==end-base);
            for(int t=base;t<end;t++){
                for(int h=0;h<8;h++){
                    int clock=h%4>=2?t:h<4?base+end-1-t:source[t-base];
                    shift[h][t]=(h%2?1:-1)*k[clock%6]+83;
                }
            }
        }
        for(auto& row:y){
            int bits=0;
            for(int h=0;h<8;h++){
                bool valid=true;
                for(int t=0;t<135;t++)if((row[t]+shift[h][t])%83>=30){valid=false;break;}
                if(valid)bits|=1<<h;
            }
            putchar(bits);
        }
    }
}
