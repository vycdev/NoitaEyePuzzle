#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
using Group=array<Mask,4>;
using Cost=array<int,9>;
const int depth[]={1,6,3,7};
int n[9],c[9][135],ix[]={3,1,5,7,8,0};
vector<Group> sets[6];
int cnt[4][83],support_[4];
Cost best;
long long trials;
int size_(Mask a){
    return __builtin_popcountll(a)+__builtin_popcountll(a>>64);
}
void consider(int a,int b,int x,int y,int z,int w){
    Cost r={a,b,max(a,b),max(0,a-30)+max(0,b-30),max(0,a-45)+max(0,b-45),
            max({x,y,z,w}),0,0,a+b};
    for(int h:{x,y,z,w}){
        r[6]+=max(0,h-30);r[7]+=max(0,h-45);
    }
    for(int j=0;j<9;j++)best[j]=min(best[j],r[j]);
    trials++;
}
void merge_sets(int i,int limit,Group u){
    if(i==limit){
        consider(size_(u[0]|u[1]),size_(u[2]|u[3]),size_(u[0]),size_(u[1]),size_(u[2]),size_(u[3]));
        return;
    }
    for(auto g:sets[i]){
        for(int j=0;j<4;j++)g[j]|=u[j];
        merge_sets(i+1,limit,g);
    }
}
void counters(int i){
    if(i<0){
        int a=0,b=0;
        for(int r=0;r<83;r++){
            a+=(cnt[0][r]+cnt[1][r]>0);
            b+=(cnt[2][r]+cnt[3][r]>0);
        }
        consider(a,b,support_[0],support_[1],support_[2],support_[3]);
        return;
    }
    int j=ix[i];
    int h[10],cells[4][10];
    for(int x=0;x<10;x++)h[x]=(n[j]+9-x)/10;
    do{
        int pos=n[j];
        for(int x=9;x>=0;x--){
            pos-=h[x];
            for(int d=0;d<4;d++){
                int v=c[j][pos+depth[d]];
                cells[d][x]=v;
                if(++cnt[d][v]==1)support_[d]++;
            }
        }
        assert(pos==0);
        counters(i-1);
        for(int d=0;d<4;d++)for(int x=0;x<10;x++)
            if(--cnt[d][cells[d][x]]==0)support_[d]--;
    }while(prev_permutation(h,h+10));
}
int main(){
    for(int packet=0;packet<2;packet++){
        for(int j=0;j<9;j++){
            cin>>n[j];assert(n[j]>=90&&n[j]<=135);
            for(int t=0;t<n[j];t++)cin>>c[j][t];
        }
        for(int i=0;i<6;i++){
            int j=ix[i];sets[i].clear();
            for(int s=0;s<1024;s++)if(__builtin_popcount(s)==n[j]%10){
                Group g={};int pos=0;
                for(int x=0;x<10;x++){
                    for(int d=0;d<4;d++)g[d]|=Mask(1)<<c[j][pos+depth[d]];
                    pos+=n[j]/10+((s>>x)&1);
                }
                sets[i].push_back(g);
            }
        }
        for(int limit=5;limit<=6;limit++){
            best.fill(500);trials=0;merge_sets(0,limit,{});
            auto res=best;auto num=trials;
            best.fill(500);trials=0;counters(limit-1);
            assert(res==best&&num==trials);
            for(int a:res)cout<<a<<" ";
            cout<<num<<endl;
            if(packet||best[2]>45)break;
        }
    }
}
