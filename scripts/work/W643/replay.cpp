#include <iostream>
#include <vector>
#include <cassert>
#include <algorithm>
using namespace std;
constexpr int P=83;
int root[P],inv[P];
struct Back{
    int a=1,b=0,c=0,d=1;
    void append(int k){
        int l=(a+b*k)%P,r=(c+d*k)%P;
        a=b;b=l;c=d;d=r;
    }
    void collide(Back m,int *counts) const {
        int A=(a*m.c-c*m.a+P*P)%P;
        int B=(a*m.d+b*m.c-c*m.b-d*m.a+2*P*P)%P;
        int C=(b*m.d-d*m.b+P*P)%P;
        if(!A){
            counts[P]++;
            if(B)counts[(P-C)*inv[B]%P]++;
            else if(!C)for(int y=0;y<P;y++)counts[y]++;
        }else{
            int s=root[(B*B-4*A*C+4*P*P)%P];
            if(s<0)return;
            int k=inv[2*A%P];
            counts[(P+s-B)*k%P]++;
            if(s)counts[(2*P-s-B)*k%P]++;
        }
    }
    int start(int y) const{
        int u=y==P?a:a*y+b,v=y==P?c:(c*y+d)%P;
        return v?u*inv[v]%P:P;
    }
};
int main(){
    fill(root,root+P,-1);
    for(int i=0;i<P;i++){
        root[i*i%P]=i;
        for(int j=1;j<P;j++)if(i*j%P==1)inv[i]=j;
    }
    int eye;
    while(cin>>eye){
        vector<int>w[9];
        for(auto &s:w){int n;cin>>n;s.resize(n);for(int &x:s)cin>>x;}
        int hist[9]={},best=0;
        vector<int> witness;
        for(int a=1;a<P;a++)for(int b=0;b<P;b++){
            Back q[9];int counts[84]={};
            for(int j=0;j<9;j++){
                for(int x:w[j])q[j].append(P-(a*x+b)%P);
                if(j)q[j].collide(q[0],counts);
            }
            for(int y=0;y<=P;y++){
                int k=counts[y];hist[k]++;
                if(k>best){best=k;witness.clear();}
                if(k==8||(eye&&k==best)){
                    witness.insert(witness.end(),{a,b,q[0].start(y),y});
                }
            }
        }
        for(int n:hist)cout<<n<<" ";
        for(int n:witness)cout<<n<<" ";
        cout<<"\n";
    }
}
