// Independent W2 check: enumerate entire directed trails, no cut or live order.
// Input vertices pre-numbered 0..31, internal singleton chains suppressed.
#include <cstdint>
#include <cassert>
#include <iostream>
using namespace std;
using U=uint64_t;
U exits[32],counts[300][300];
int dst[64],N,path[64],lastuse[32],l[24],r[24];
void visit(U freeEdges,int d){
    if(freeEdges){
        U choices=freeEdges&exits[path[d]];
        while(choices){
            U e=choices&-choices;
            choices^=e;
            path[d+1]=dst[__builtin_ctzll(e)];
            visit(freeEdges^e,d+1);
        }
        return;
    }
    assert(d+1==N);
    for(auto &x:lastuse)x=-1;
    int k=0;
    for(int i=0;i<N;++i){
        int &u=lastuse[path[i]];
        if(u>=0){
            assert(k<24);
            l[k]=u;
            r[k++]=i;
        }
        u=i;
    }
    int n=0,c=0;
    for(int a=0;a<k;++a)for(int b=a+1;b<k;++b){
        // r[a]<r[b].  Tied starts are impossible.
        n+=l[b]<l[a];
        c+=l[a]<l[b] && l[b]<r[a];
    }
    ++counts[n][c];
}
int main(){
    cin>>N;
    assert(N==45);
    for(int i=0;i<N;++i){
        cin>>path[i];assert(path[i]>=0&&path[i]<32);
        if(i){dst[i-1]=path[i];exits[path[i-1]]|=U(1)<<(i-1);}
    }
    visit((U(1)<<(N-1))-1,0);
    for(int i=0;i<300;++i)for(int j=0;j<300;++j)
        if(counts[i][j])cout<<i<<" "<<j<<" "<<counts[i][j]<<"\n";
}
