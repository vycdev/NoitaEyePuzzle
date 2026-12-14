// Backward value function. First attach the observation penalties to each
// transformed pair, then spread over y and finally x. Chart deletion by list.
#include <algorithm>
#include <cassert>
#include <ctime>
#include <cstring>
#include <iostream>
#include <vector>
using namespace std;
using Cost=unsigned char;
int pool[83][82],indexof[83][83];
struct Matrix{Cost f[82][2][82];};
Matrix nextcost,horizontal;
int solve(const vector<int>& w,int a,int b,int letters){
    int n=w.size(),blocks=(n-1)/2;
    memset(&nextcost,0,sizeof(Matrix));
    if(n%2==0){
        int shift=(17*(n-1))%82;
        for(int v=0;v<82;v++) for(int branch=0;branch<2;branch++){
            int p=(v+17*(n-2))%82+branch;
            int idx=indexof[p][w.back()];
            for(int u=0;u<82;u++)
                nextcost.f[v][branch][u]=(idx<0 || (idx+820-shift-u-a*v)%82>=letters);
        }
    }
    for(int j=blocks;j>=1;j--){
        memset(&horizontal,200,sizeof(horizontal));
        int clock=(17*(2*j-1))%82;
        for(int Q=0;Q<82;Q++){
            Cost boundary[82],right[82],left[82];
            for(int P=0;P<82;P++){
                int r=(P+a*Q)%82, s=(b*P+(1+a*b)*Q)%82;
                int f=(r+clock)%82,g=(s+clock+17)%82;
                boundary[P]=f;
                for(int last:{0,82}){
                    int one=pool[last][f],two=pool[one][g];
                    (last?right:left)[P]=nextcost.f[s][two-g][r]+(one!=w[2*j-1])+(two!=w[2*j]);
                }
            }
            for(int v=Q+83-letters;v<=Q+82;v++){
                int h=v%82;
                for(int branch=0;branch<2;branch++){
                    Cost previous=j==1?66:(h+clock+65)%82+branch;
                    Cost* best=horizontal.f[h][branch];
                    for(int i=0;i<82;i++)
                        best[i]=min(best[i],previous>boundary[i]?right[i]:left[i]);
                }
            }
        }
        // Cyclic minima over P=u+x via two overlapping power-of-two spans.
        for(int v=0;v<82;v++)for(int k=0;k<2;k++){
            Cost buf[164];
            memcpy(buf,horizontal.f[v][k],82);
            memcpy(buf+82,buf,82);
            int size=1;
            while(2*size<=letters){
                for(int i=0;i<=164-2*size;i++) buf[i]=min(buf[i],buf[i+size]);
                size*=2;
            }
            for(int u=0;u<82;u++) nextcost.f[v][k][u]=min(buf[u],buf[u+letters-size]);
        }
    }
    return nextcost.f[0][0][0];
}
int main(){
    for(int p=0;p<=82;p++){
        int i=0;
        for(int r=0;r<=82;r++){
            if(p==r) indexof[p][r]=-1;
            else {indexof[p][r]=i;pool[p][i++]=r;}
        }
    }
    int a,b,size,n,num=0;
    while(cin>>a>>b>>size>>n){
        vector<int> w(n);
        for(auto& x:w) cin>>x;
        cout<<solve(w,a,b,size)<<'\n';
        if(++num%256==0) cerr<<num<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
        if(clock()>1200.0*CLOCKS_PER_SEC) return 2;
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<endl;
}
