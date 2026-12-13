#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using P=array<unsigned char,82>;
struct Rule{
    signed char cell[82][82];
    P size;
};
Rule rules[64][64];
int main(){
    clock_t start=clock();
    int alphabet;cin>>alphabet;
    P f[64],c[64],id;
    iota(id.begin(),id.end(),0);
    int m=0;
    for(int a:{2,3,5,7,9,11,13,17}) for(int b=1;b<=8;b++){
        c[m]=id;
        for(int x=0;x<82;x++){
            int y=(x*a+b)%82;
            f[m][x]=y;
            if(x<alphabet){
                int old=c[m][x];
                for(auto &k:c[m]) if(k==old) k=c[m][y];
            }
        }
        m++;
    }
    for(int i=0;i<64;i++) for(int j=0;j<i;j++){
        auto &r=rules[i][j];
        for(auto &row:r.cell) fill(row,row+82,-1);
        for(int x=0;x<82;x++){
            int u=c[i][x],v=c[j][x];
            if(r.cell[u][v]<0) r.cell[u][v]=x;
            ++r.size[(int)r.cell[u][v]];
        }
    }
    long long pass[136]={},den[136]={};
    int rune,n,best=0;
    while(cin>>rune>>n){
        vector<int> t(n);
        for(auto &x:t) cin>>x;
        for(int s=0;s<n;s++){
            int end=min(135,n-s);
            den[end]+=2016;
            unsigned char label[64][135];
            for(int i=0;i<64;i++){
                P deck=id;
                for(int l=0;l<end;l++){
                    int x=t[s+l];
                    label[i][l]=deck[x];
                    swap(deck[x],deck[f[i][x]]);
                }
                for(int j=0;j<i;j++){
                    auto &r=rules[i][j];
                    P left={},right={},cap=r.size;
                    int l=0;
                    for(;l<end;l++){
                        int u=label[i][l],v=label[j][l];
                        if(left[u]){
                            if(left[u]!=v+1) break;
                        } else {
                            if(right[v]) break;
                            int g=r.cell[c[i][u]][c[j][v]];
                            if(g<0 || !cap[g]) break;
                            --cap[g];left[u]=v+1;right[v]=u+1;
                        }
                    }
                    pass[l]++;
                    if(l>best && l<end){
                        best=l;
                        cout<<"peak "<<l<<" "<<rune<<" "<<s<<" "<<i<<" "<<j<<"\n";
                    }
                }
            }
        }
        cerr<<rune<<" "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
    }
    for(int k=134;k>=0;k--){pass[k]+=pass[k+1];den[k]+=den[k+1];}
    for(int k=1;k<=135;k++) cout<<k<<" "<<pass[k]<<" "<<den[k]<<"\n";
    cout<<"cpu "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
