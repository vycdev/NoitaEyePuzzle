// Each placement fixes a binary mask on precisely its occupied span.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using Wide=unsigned __int128;
int sizeX,side;
int x[128],z[22],failure[128];
bool used[83];
struct Stats {
    int count=0,cycles=0,best=200,doublets=0;
    vector<int> first;
    map<int,int> hist;
    void add(int p,int n){
        count++;
        cycles=max(cycles,n/p);
        if(n>=2*p)doublets++;
        if(p<best){
            best=p;first=vector<int>(z,z+22);
        }
        hist[p]++;
    }
    void show(){
        cout<<count<<" "<<cycles<<" "<<best<<" "<<doublets;
        for(int i:first)cout<<" "<<i+1;
        for(auto [p,w]:hist)cout<<" "<<p<<" "<<w;
        cout<<endl;
    }
};
Stats allCases,edgeCases;
void check(){
    int n=z[21]-z[0]+1;
    Wide bits=0;
    for(int q:z)bits|=Wide(1)<<(q-z[0]);
    // Test only shifts at which the first selected cell meets a selected cell.
    int p=n;
    for(int i=1;i<22;i++){
        int offset=z[i]-z[0];
        if((bits>>offset)==(bits&((Wide(1)<<(n-offset))-1))){
            p=offset;break;
        }
    }
    failure[0]=0;
    auto b=[&](int i){return int(bits>>i)&1;};
    for(int i=1;i<n;i++){
        int k=failure[i-1];
        while(k&&b(k)!=b(i))k=failure[k-1];
        failure[i]=k+(b(k)==b(i));
    }
    assert(n-failure[n-1]==p);
    allCases.add(p,n);
    if(side==5?z[21]==sizeX-1:z[0]==0)edgeCases.add(p,n);
}
void visit(int i){
    if(i==22){check();return;}
    if(z[i]>=0){visit(i+1);return;}
    int end=i+1;
    while(end<22&&z[end]<0)end++;
    int limit=(end==22?sizeX:z[end])-(end-i);
    for(int q=z[i-1]+1;q<=limit;q++)if(!used[x[q]]){
        z[i]=q;used[x[q]]=true;
        visit(i+1);
        used[x[q]]=false;z[i]=-1;
    }
}
int main(){
    int cases;
    cin>>side>>sizeX>>cases;
    assert(sizeX<128);
    for(int i=0;i<sizeX;i++)cin>>x[i];
    for(int i=0;i<cases;i++){
        fill(used,used+83,false);
        for(int &q:z){cin>>q;if(q>=0)used[x[q]]=true;}
        visit(0);
    }
    allCases.show();edgeCases.show();
}
