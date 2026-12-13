#include <cassert>
#include <algorithm>
#include <iostream>
#include <ctime>
#include <vector>
#include <unordered_set>
#include <map>
using namespace std;
using Bits=unsigned long long;
struct Node {Bits state;int next,x;};
Bits bit(int i){return Bits(1)<<i;}
void restricted(int a,int b){
    int u[40],d=0;
    for(int x=1;x<82;x+=2)if(x!=41)u[d++]=x;
    Bits all=0;
    for(int p=0;p<82;p++)all|=bit((a*p+b)%40);
    Bits pre[82][40]={};
    map<Bits,int> possible;
    for(int z=1;z<82;z++)if(z!=41){
        Bits image=0;
        for(int i=0;i<40;i++)if(all&bit(i)){
            int p=0;
            while((p*u[i])%82!=z)p++;
            int t=(a*p+b)%40;
            pre[z][t]|=bit(i);
            image|=bit(t);
        }
        possible[image]=z;
    }
    vector<Node> q;
    unordered_set<Bits> visited;
    for(int i=0;i<40;i++)if(all&bit(i)){q.push_back({bit(i),-1,0});visited.insert(bit(i));}
    int begin=0;
    for(int len=1;len<=12;len++){
        int end=q.size();
        for(int j=begin;j<end;j++){
            Bits state=q[j].state;
            for(auto [s,ch]:possible)if((s&state)==s){
                cout<<len<<" "<<q.size()<<" "<<ch;
                for(int l=j;q[l].next!=-1;l=q[l].next)cout<<" "<<q[l].x;
                cout<<"\n";return;
            }
        }
        if(len==12)break;
        for(int j=begin;j<end;j++){
            Bits state=q[j].state;
            for(int z=1;z<82;z++)if(z!=41){
                Bits v=0;
                for(Bits mask=state;mask;mask&=mask-1)v|=pre[z][__builtin_ctzll(mask)];
                if(v==0)continue;
                for(auto [s,ch]:possible){
                    Bits w=s&v;
                    if(w && visited.insert(w).second)q.push_back({w,j,z});
                    if(q.size()>=2000000){cout<<-1<<" "<<q.size()<<"\n";return;}
                }
            }
        }
        begin=end;
    }
    cout<<-1<<" "<<q.size()<<"\n";
}
int main(){
    int a,b;
    while(cin>>a>>b)restricted(a,b);
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
