// Reverse traversal, direct enumeration of clean runs with an inductive bound.
// Price units 1/10000. No range tree or last-occurrence interval updates.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
int main(){
    ios::sync_with_stdio(false);
    int b,h,H,num;
    cin>>b>>h>>H;
    assert(0<b&&b<=10000&&h>=10000&&H>=0);
    int weight[900];
    for(int& v:weight) cin>>v;
    cin>>num;
    int peak=0;
    long long loops=0;
    for(int z=0;z<num;z++){
        int n;cin>>n;
        vector<int> x(n);
        for(int& v:x) cin>>v;
        int available[2]={},tag[2][900]={};
        for(int j=0;j+1<n;j++){
            int t=30*x[j]+x[j+1];
            if(!tag[j%2][t]++) available[j%2]+=10000-weight[t];
        }
        int seen[900];
        fill_n(seen,900,-1);
        // tail[i] must end immediately or start with an edit.
        vector<int> tail(n+1),opt(n+1);
        for(int i=n-1;i>=0;i--){
            int y=max(0,opt[i+1]-h);
            for(int j=i+1;j<=min(n,i+3);j++) y=max(y,opt[j]+10000-b-h);
            tail[i]=y;
            int value=0;
            for(int j=i;j+1<n;j+=2){
                if(available[i%2]+H-b*((j-i)/2+1)<=y) break;
                ++loops;
                int t=30*x[j]+x[j+1];
                if(seen[t]!=i){
                    seen[t]=i;
                    value+=10000-weight[t];
                }
                value-=b;
                y=max(y,value+tail[j+2]);
            }
            assert(y<=H);
            opt[i]=y;
            tail[i]=max(tail[i],y+10000-b-2*h);
            peak=max(peak,y);
        }
    }
    assert(peak==H);
    cout<<peak<<' '<<loops<<'\n';
}
