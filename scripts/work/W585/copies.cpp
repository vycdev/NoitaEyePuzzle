// Compare the two legs as aligned source strings. Never search a relabelling.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;
using Order=array<int,6>;
int inv[10],start_[2],wire[2][136],n;
struct Choice {int p,q;};
Choice direct_[9][226];

void measure(const Order &order,int b){
    int path[2][11][35];
    for(int leg:{0,1}){
        int start=start_[leg],actual=0;
        for(int i=0;i<start;i++){
            int d=order[i%6],c=wire[leg][i];
            auto v=direct_[d][82+b*i+actual-c];
            actual=v.q;
        }
        for(int x=0;x<=10;x++){
            int h=x==10?actual:x;
            for(int j=0;j<n;j++){
                int t=start+j,c=wire[leg][t],d=order[t%6];
                int p=(c+166-h-b*t)*inv[d]%83;
                Choice brute=direct_[d][82+h+b*t-c];
                assert(brute.p==p && brute.q==(p*d+b*t+h)/83);
                h=brute.q;
                path[leg][x][j]=p;
            }
        }
    }
    int fixed=0,run=0,matches=0,best=0,prefix=0;
    for(int x=0;x<11;x++) for(int y=0;y<11;y++){
        if((x==10)!=(y==10)) continue;
        int a=0,c=0,longest=0,first=n;
        for(int j=0;j<n;j++){
            if(path[0][x][j]==path[1][y][j]){
                a++;
                c++;
                longest=max(longest,c);
            }else{
                first=min(first,j);
                c=0;
            }
        }
        if(x==10){
            fixed=a; run=longest;
        }else{
            matches=max(matches,a); best=max(best,longest); prefix=max(prefix,first);
        }
    }
    assert(fixed<=matches && run<=best);
    cout<<fixed<<' '<<run<<' '<<matches<<' '<<best<<' '<<prefix<<'\n';
}

int main(){
    for(int d:{1,2,4,5,7,8}){
        int m=1;
        while(d*m%83!=1) m++;
        inv[d]=m;
        for(int y=-82;y<=143;y++){
            int count=0;
            for(int p=0;p<83;p++) if((p*d+y)%83==0){
                direct_[d][82+y]={p,(p*d+y)/83};
                count++;
            }
            assert(count==1);
        }
    }
    int mode;
    while(cin>>mode>>n){
        assert(n<35);
        for(int leg:{0,1}){
            cin>>start_[leg];
            for(int j=0;j<n+start_[leg];j++) cin>>wire[leg][j];
        }
        if(mode<0){
            for(int b:{0,1}){
                Order order={1,2,4,5,7,8};
                do{measure(order,b);}while(next_permutation(order.begin(),order.end()));
            }
        }else measure(Order{1,4,2,8,5,7},mode);
    }
}
