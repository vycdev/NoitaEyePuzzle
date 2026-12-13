// Second E3 enumeration. Place repeated letters in source type order, then
// enumerate every singleton assignment without caching or multiplying counts.
#include <iostream>
#include <vector>
#include <string>
#include <cassert>
#include <algorithm>
#include <chrono>
#include <set>
using namespace std;
string t="SEeKTHEeNDTELEPORTYOURrEWARD";
int x[256],n,a[28],freq[83],minG=999,minI=999,minS=999,minM=999;
bool used[83]{},seen[28][256]{},boundary[28]{};
long long nodes=0,counted=0,late=0,raw=0,good=0;
vector<int> order;
auto start=chrono::steady_clock::now();
void singles(int i,int gaps,int inside,int largest){
    if(i==28){
        counted++;late+=a[0]>=24;
        minS=min(minS,a[27]-a[0]+1);
        minM=min(minM,largest);
        minG=min(minG,gaps);minI=min(minI,inside);
        for(int j=0;j<28;j++)seen[j][a[j]]=true;
        return;
    }
    int u=i?a[i-1]+1:1;
    if(a[i]){
        int d=a[i]-u;
        singles(i+1,gaps+(d>0),inside+(d>0&&!boundary[i]),max(largest,d));
        return;
    }
    int v=i+1;
    while(!a[v])v++;
    for(int k=u;k<=a[v]-(v-i);k++)if(!used[x[k]]){
        int d=i?k-u:0;
        used[x[k]]=true;a[i]=k;
        singles(i+1,gaps+(d>0),inside+(d>0&&!boundary[i]),max(largest,d));
        a[i]=0;used[x[k]]=false;
    }
}
void repeats(int z){
    if((++nodes&65535)==0 && chrono::steady_clock::now()-start>chrono::seconds(600))exit(2);
    if(z==int(order.size())){
        raw++;
        long long old=counted;
        singles(0,0,0,0);
        if(counted>old){
            good++;
            cout<<"t";
            for(int i:{19,21,23,26,27})cout<<" "<<a[i];
            cout<<" "<<counted-old<<"\n";
        }
        return;
    }
    int i=order[z],lo=i+1,hi=n-28+i;
    for(int j=0;j<28;j++)if(a[j]){
        if(j<i)lo=max(lo,a[j]+i-j);
        else hi=min(hi,a[j]+i-j);
    }
    int first=t.find(t[i]),d=count(t.begin(),t.end(),t[i]);
    for(int k=lo;k<=hi;k++){
        if(first==i?(used[x[k]]||freq[x[k]]<d):(x[k]!=x[a[first]]))continue;
        if(first==i)used[x[k]]=true;
        a[i]=k;
        repeats(z+1);
        a[i]=0;
        if(first==i)used[x[k]]=false;
    }
}
int main(){
    cin>>n;assert(n<256);
    for(int j=0;j<n;j++){cin>>x[j];if(j)freq[x[j]]++;}
    for(int i:{4,7,10,18,22})boundary[i]=true;
    for(char c:string("EeTDOR"))for(int i=0;i<28;i++)if(t[i]==c)order.push_back(i);
    repeats(0);
    cout<<"r "<<raw<<" "<<good<<" "<<counted<<" "<<late<<" "<<minG<<" "<<minI<<" "<<minS<<" "<<minM<<"\n";
    for(int j=0;j<28;j++){
        cout<<"s";for(int k=1;k<n;k++)if(seen[j][k])cout<<" "<<k;
        cout<<"\n";
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" seconds\n";
}
