#include <vector>
#define STOCKS
#include "shared.cpp"
namespace replay {
#include "replay_shared.cpp"
}
int group[9],ng,pool[5];
bool alt;
void visit(int k,int a,uint64_t code){
    for(int x=a;x<83;x++){
        pool[k]=x;
        bool good=true;
        for(int j=0;j<ng;j++){
            int flag=alt?replay::check(pool,k+1,group[j]):test(pool,k+1,group[j]);
            if(flag!=2){good=false;break;}
        }
        if(!good)continue;
        uint64_t row=(code<<7)|(x+1);
        fwrite(&row,8,1,stdout);
        if(k<4)visit(k+1,x+1,row);
    }
}
int main(int argc,char**argv){
    alt=argc>1;
    if(alt)replay::input_replay_shared();else input_shared();
    scanf("%d",&ng);
    for(int i=0;i<ng;i++)scanf("%d",&group[i]);
    visit(0,0,0);
}
