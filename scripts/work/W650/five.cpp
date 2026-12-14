#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using M=unsigned __int128;
using Row=array<M,14>;
const int ix[]={3,1,7,5,8,0,6,2,4};
long long nodes,leaves,cut,cap=500000000;
int n[9],c[9][135],limit,threshold=30;
vector<Row> pool[9];
int pop(M m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
void build(int i,bool alt){
    int q=n[i]/10,r=n[i]%10;
    auto& p=pool[i];p.clear();
    if(alt){
        array<int,10> block={};
        block[0]=-q;
        fill(block.begin()+1,block.end()-r,q);
        fill(block.end()-r,block.end(),q+1);
        do{
            int pos=n[i];Row a={};
            for(int j=9;j>=0;j--){
                pos-=abs(block[j]);
                for(int d=0;d<block[j];d++)
                    a[d]|=M(1)<<(82-c[i][pos+d]);
            }
            assert(pos==0);
            p.push_back(a);
        }while(next_permutation(block.begin(),block.end()));
    }else{
        for(int w=0;w<10;w++)for(int s=0;s<1024;s++)
            if(!(s>>w&1)&&__builtin_popcount(s)==r){
                int pos=0;Row a={};
                for(int j=0;j<10;j++)for(int d=0;d<q+((s>>j)&1);d++,pos++)
                    if(j!=w)a[d]|=M(1)<<c[i][pos];
                assert(pos==n[i]);p.push_back(a);
            }
    }
}
enum Status{impossible,possible,unknown};
Status dfs(int stage,const Row& prev,int skip){
    if(nodes>=cap)return unknown;
    nodes++;
    for(auto& row:pool[stage]){
        bool good=true;
        int forced=skip;
        Row curr;
        for(int d=0;d<14;d++){
            curr[d]=prev[d]|row[d];
            if(forced!=d&&pop(curr[d])>threshold){
                if(forced<0)forced=d;
                else {good=false;break;}
            }
        }
        if(!good){cut++;continue;}
        if(stage==limit-1){leaves++;return possible;}
        Status s=dfs(stage+1,curr,forced);
        if(s!=impossible)return s;
    }
    return impossible;
}
// Independent search uses the second-largest cardinality and a
// different ordering of both panels and depths.
Status audit(int layer,Row parent){
    if(nodes>=cap)return unknown;
    nodes++;
    for(auto& blocks:pool[layer]){
        Row u;
        int hi=0,lo=0;
        for(int k=0;k<14;k++){
            int d=(5*k+2)%14;
            u[d]=blocks[d]|parent[d];
            int x=pop(u[d]);
            lo=max(lo,min(hi,x));hi=max(hi,x);
            if(lo>threshold)break;
        }
        if(lo>threshold){cut++;continue;}
        if(layer+1==limit){leaves++;return possible;}
        Status value=audit(layer+1,u);
        if(value!=impossible)return value;
    }
    return impossible;
}
int main(){
    for(int test=0;test<2;test++){
        for(int j=0;j<9;j++){
            int length;cin>>length;
            int k=find(ix,ix+9,j)-ix;
            n[k]=length;
            for(int t=0;t<length;t++)cin>>c[k][t];
        }
        for(limit=5;limit<=9;limit++){
            Status status=unknown;
            for(int alt=0;alt<2;alt++){
                for(int i=0;i<limit;i++)build(i,alt);
                nodes=leaves=cut=0;
                if(alt){swap(pool[1],pool[2]);swap(pool[3],pool[4]);}
                auto s=alt?audit(0,{}):dfs(0,{},-1);
                cout<<test<<" "<<limit<<" "<<alt<<" "<<s<<" "<<nodes<<" "<<cut<<" "<<leaves<<endl;
                if(alt && s!=unknown && status!=unknown)assert(s==status);
                if(!alt||s==unknown)status=s;
            }
            if(test){assert(status==possible);break;}
            if(status!=possible)break;
        }
    }
}
