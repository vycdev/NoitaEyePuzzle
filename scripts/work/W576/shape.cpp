// Enumerate distinct vertex strings directly. No contraction or edge IDs.
#include <iostream>
#include <cassert>
#include <map>
#include <string>
#include <ctime>
#include <cstdint>
using namespace std;
namespace {
constexpr int N=128;
int n,word[N],after,freq[N],adj[N][N],deg[N],mult[N][N],op[N],signs[N],at[N],h;
bool use_gaps,emit;
map<string,uint64_t> projected;
char current[N];
uint64_t nodes,hist[N*N];
double begin_at,cap;
double seconds(){return double(clock())/CLOCKS_PER_SEC;}
bool stop;
int role(int v){return freq[v]!=2 || v==after ? 0 : (op[v] ? -1 : 1);}
void visit(int v,int depth,int k,int r,uint64_t live){
    if(((++nodes)&((1<<20)-1))==0 && seconds()-begin_at>=cap)stop=true;
    if(stop)return;
    int a=role(v);
    if((use_gaps && a!=at[depth]) || (a && signs[k]!=a))return;
    if(a && emit)current[k]=v;
    if(a==1){
        op[v]=++k;
        live|=uint64_t(1)<<(k-1);
    }else if(a==-1){
        ++k;
        auto bit=uint64_t(1)<<(op[v]-1);
        assert(bit&live);
        r+=__builtin_popcountll(live&(bit-1));
        live^=bit;
    }
    if(depth==n-1){
        assert(!live && v==word[n-1] && k==h);
        ++hist[r];
        if(emit)++projected[string(current,h)];
    }else{
        for(int i=0;i<deg[v];i++){
            int w=adj[v][i];
            if(!mult[v][w])continue;
            mult[v][w]--;
            visit(w,depth+1,k,r,live);
            mult[v][w]++;
        }
    }
    if(a==1)op[v]=0;
}
}
int main(int argc,char** argv){
    emit=argc>1;
    cin>>n>>after>>use_gaps>>cap;
    assert(1<=n && n<N);
    for(int i=0;i<n;i++){
        int v;cin>>v;
        assert(0<=v && v<N);
        word[i]=v;
        freq[v]++;
        if(i){
            int w=word[i-1];
            if(!mult[w][v]++)adj[w][deg[w]++]=v;
        }
    }
    int total=0,balance=0;
    for(int i=0;i<n;i++){
        int v=word[i],a=role(v);
        at[i]=a;
        if(!a)continue;
        signs[h++]=a;
        if(a==1)op[v]=1;
        if(a==-1)total+=balance-1;
        balance+=a;
    }
    assert(h<=64 && !balance);
    for(auto &x:op)x=0;
    begin_at=seconds();
    visit(word[0],0,0,0,0);
    cout<<stop<<" "<<nodes<<" "<<seconds()-begin_at<<" "<<total<<"\n";
    if(emit){
        for(const auto &z:projected){
            cout<<z.second;
            for(char c:z.first)cout<<" "<<int(c);
            cout<<"\n";
        }
        return 0;
    }
    for(int i=0;i<=total;i++)if(hist[i])cout<<i<<" "<<total-i<<" "<<hist[i]<<"\n";
}
