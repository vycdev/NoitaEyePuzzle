// Complete subset census up to size five. Combination ranks in colex order.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <algorithm>
#include <vector>
#include <iostream>
using namespace std;
int chooseN[84][6],cost[9][83][83],pool[6];
vector<unsigned char> flags[6];
long long totals[6][8],minimal[6][3][2];
uint64_t example_code[6][3][2];
bool alternate;
int rankof(int k,int skip=-1){
    int q=0,r=0;
    for(int j=0;j<k;j++)if(j!=skip)r+=chooseN[pool[j]][++q];
    return r;
}
bool spread(int k){
    // w(x,y)=max_t N_x(t)-N_y(t)-2. Starts must satisfy s_y>=s_x+w.
    for(int b=0;b<9;b++){
        if(alternate){
            // Smaller sets have all passed. A remaining violating simple
            // cycle must use every sign, with the smallest taken first.
            int seq[5]={0,1,2,3,4};
            do{
                int sum=cost[b][pool[seq[k-1]]][pool[0]];
                for(int i=1;i<k;i++)sum+=cost[b][pool[seq[i-1]]][pool[seq[i]]];
                if(sum>0)return false;
            }while(next_permutation(seq+1,seq+k));
        }else{
            int a[5]={};
            for(int step=0;step<k;step++){
                bool changed=false;
                for(int i=0;i<k;i++)for(int j=0;j<k;j++){
                    int v=a[i]+cost[b][pool[i]][pool[j]];
                    if(v>a[j]){
                        if(v>2)return false;
                        a[j]=v;changed=true;
                    }
                }
                if(!changed)break;
                if(step==k-1)return false;
            }
        }
    }
    return true;
}
void visit(int from,int pos,int k,uint64_t code){
    if(pos<k){
        for(int i=from;i<=83-k+pos;i++){
            pool[pos]=i;
            visit(i+1,pos+1,k,(code<<7)|(i+1));
        }
        return;
    }
    auto &f=flags[k][rankof(k)];
    int sub=7;
    if(k>1)for(int j=0;j<k;j++)sub&=flags[k-1][rankof(k,j)];
    if(k==1||((sub&4)&&spread(k)))f|=4;
    assert((f&sub)==f);
    assert(!(f&1)||(f&2));
    assert(!(f&2)||(f&4));
    totals[k][f]++;
    for(int arm=0;arm<3;arm++)if((sub>>arm&1)&&!(f>>arm&1)){
        int h=(f>>2)&1;
        minimal[k][arm][h]++;
        if(!example_code[k][arm][h])example_code[k][arm][h]=code;
    }
}
int main(int argc,char **argv){
    alternate=argc>3;
    for(int i=0;i<=83;i++){
        chooseN[i][0]=1;
        for(int j=1;j<=min(i,5);j++)chooseN[i][j]=chooseN[i-1][j-1]+chooseN[i-1][j];
    }
    for(int k=1;k<=5;k++)flags[k].assign(chooseN[83][k],0);
    for(int i=0;i<2;i++){
        FILE *f=fopen(argv[i+1],"rb");assert(f);
        uint64_t c;
        while(fread(&c,8,1,f)){
            int k=0;
            while(c){pool[k++]=(c&127)-1;c>>=7;}
            reverse(pool,pool+k);
            auto &flag=flags[k][rankof(k)];
            assert(!(flag>>i&1));flag|=1<<i;
        }
        fclose(f);
    }
    for(int b=0;b<9;b++){
        int n,seq[140],counts[83]={};cin>>n;
        for(int i=0;i<n;i++)cin>>seq[i];
        if(!alternate){
            for(int i=0;i<n;i++){
                int x=seq[i];
                counts[x]++;
                for(int y=0;y<83;y++)cost[b][x][y]=max(cost[b][x][y],counts[x]-counts[y]);
            }
        }else{
            for(int x=0;x<83;x++)for(int y=0;y<83;y++){
                int delta=0;
                for(int i=0;i<n;i++){
                    delta+=(seq[i]==x)-(seq[i]==y);
                    cost[b][x][y]=max(cost[b][x][y],delta);
                }
            }
        }
        for(int x=0;x<83;x++)for(int y=0;y<83;y++)cost[b][x][y]-=2;
    }
    for(int k=1;k<=5;k++){
        visit(0,0,k,0);
        cout<<k;
        for(auto t:totals[k])cout<<" "<<t;
        for(int a=0;a<3;a++)for(int h=0;h<2;h++)cout<<" "<<minimal[k][a][h]<<" "<<example_code[k][a][h];
        cout<<endl;
    }
}
