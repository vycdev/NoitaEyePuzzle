// Second decision procedure. Unit steps, all four local transitions.
// Lower bound every suffix independently, by occupancy layer counts.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#include <cstdint>
using namespace std;
struct Decision {
    int t[32],x[64],n,m;
    int lower[32][64]={};
    uint64_t visits=0;
    int a[32],b[32];
    void bounds(){
        int A[32]={},hist[83]={};
        for(int i=n-1;i>=0;i--){
            A[++hist[t[i]]]++;
            for(int j=m;j>=0;j--){
                int seen[83]={},B[64]={},joint=0;
                lower[i][j]=n-i;
                for(int l=1;l<=m-j;l++){
                    int layer=++seen[x[j+l-1]];
                    if(layer<=n-i && ++B[layer]<=A[layer])joint++;
                    lower[i][j]=min(lower[i][j],max(n-i,l)-joint);
                }
            }
        }
    }
    bool search(int i,int j,int d,int used,int state){
        visits++;
        if(lower[i][j]>d)return false;
        if(i==n||j==m)return used>0;
        bool ok=true;
        for(int k=used-1;k>=0;k--){
            if((t[a[k]]==t[i])!=(x[b[k]]==x[j])){ok=false;break;}
        }
        if(ok){
            a[used]=i;b[used]=j;
            if(search(i+1,j+1,d,used+1,0))return true;
        }
        // Between consecutive retained pairs commute all one-sided
        // steps ahead of all wildcard diagonals. Opposite one-sided
        // steps can be replaced by a single diagonal.
        if(!d)return false;
        if(search(i+1,j+1,d-1,used,3))return true;
        if((!state||state==1)&&search(i+1,j,d-1,used,1))return true;
        return (!state||state==2)&&search(i,j+1,d-1,used,2);
    }
};
int main(){
    int cap;
    while(cin>>cap){
        Decision w;
        cin>>w.n;
        for(int i=0;i<w.n;i++)cin>>w.t[i];
        cin>>w.m;
        for(int j=0;j<w.m;j++)cin>>w.x[j];
        w.bounds();
        int val=w.lower[0][0];
        while(val<=cap&&!w.search(0,0,val,0,0))val++;
        cout<<w.lower[0][0]<<" "<<val<<" "<<w.visits<<endl;
    }
}
