#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
constexpr int scale=4096,neg=-100000000,nmax=135;
using I=vector<int>;
using D=array<int,4>;
struct Rotor{
    int n;
    I x,v;
    Rotor(I y,int a):n(y.size()),x(n),v(n){
        assert(n<=nmax);
        for(int i=0;i<n;i++){
            int r=y[i];
            x[i]=(r>=80?20:(a?r%20:r/4));
            v[i]=a?r/20:r%4;
        }
    }
    int dual(const I& p,I& demand,mt19937 &g){
        int score=accumulate(p.begin(),p.end(),0);
        fill(demand.begin(),demand.end(),0);
        for(int i=0;i<n;i++)if(x[i]==20&&scale>p[i]){
            score+=scale-p[i];demand[i]++;
        }
        for(int j=0;j<20;j++){
            D f={0,neg,neg,neg};
            unsigned char action[nmax]{};
            unsigned r=g();
            for(int i=0;i<n;i++){
                D h=f;
                for(int s=0;s<4;s++){
                    int t=(s+1)&3;
                    int z=f[s]-p[i]+(x[i]==j&&v[i]==s?scale:0);
                    if(z>h[t]||(z==h[t]&&p[i]>0&&((r>>(i%32))&1))){
                        h[t]=z;action[i]|=1<<t;
                    }
                }
                f=h;
            }
            int u=max_element(f.begin(),f.end())-f.begin();
            score+=f[u];
            for(int i=n-1;i>=0;i--)if(action[i]&(1<<u)){
                demand[i]++;u=(u+3)%4;
            }
            assert(u==0);
        }
        return score;
    }
    // Process interval jobs by increasing deadline, always take earliest free slot.
    bool feasible(const I& keep)const{
        int last[20]={},phase[20]={};
        bool used[nmax]={};
        for(int i=0;i<n;i++)if(keep[i]){
            used[i]=true;
            int j=x[i];
            if(j==20)continue;
            int missing=(4+v[i]-phase[j])%4;
            int k=last[j];
            while(missing--){
                while(k<i&&used[k])k++;
                if(k>=i)return false;
                used[k++]=true;
            }
            last[j]=i+1;phase[j]=(v[i]+1)%4;
        }
        return true;
    }
    void optimize(int steps,unsigned seed){
        mt19937 gen(seed);
        I order(n),p(n),q(n),bestp(n),best(n),dem(n);
        iota(order.begin(),order.end(),0);
        int high=n*scale,low=0;
        for(int h=0;h<steps&&low<high/scale;h++){
            int score=dual(p,dem,gen);
            if(score<high){high=score;bestp=p;}
            int d=max(1,int(0.65*scale/pow(h+3,0.65)));
            for(int i=0;i<n;i++)p[i]=clamp(p[i]+d*(dem[i]-1),0,scale);
            I keep(n);
            shuffle(order.begin(),order.end(),gen);
            if(h==0)iota(order.begin(),order.end(),0);
            if(h%5==1){
                // First keep matches that need no advance from an available state.
                int state[20]={};
                for(int i=0;i<n;i++)if(x[i]==20||v[i]==state[x[i]]){
                    keep[i]=1;
                    if(x[i]<20)state[x[i]]=(v[i]+1)%4;
                }
            }else if(h%5>=2){
                keep=best;
                int u=gen()%n,len=2+gen()%max(2,n/3);
                for(int j=0;j<len;j++){
                    int i=(h%5==2?order[j%n]:(j+u)%n);
                    keep[i]=0;
                }
            }
            for(int i:order)if(!keep[i]){
                keep[i]=1;
                if(!feasible(keep))keep[i]=0;
            }
            int now=accumulate(keep.begin(),keep.end(),0);
            if(now>low||(now==low&&gen()%2)){
                best=keep;low=now;
            }
            assert(low<=high/scale);
        }
        assert(feasible(best));
        cout<<n-high/scale<<" "<<n-low<<" "<<high<<" ";
        for(int z:best)cout<<z;
        for(int z:bestp)cout<<" "<<z;
        cout<<"\n";
    }
};
#ifndef ROTOR_INCLUDE
int main(){
    int n,a,steps;unsigned seed;
    while(cin>>n>>a>>steps>>seed){
        I y(n);for(int &r:y)cin>>r;
        Rotor z(y,a);
        if(!steps){
            for(int mask=0;mask<(1<<n);mask++){
                I keep(n);
                for(int i=0;i<n;i++)keep[i]=mask>>i&1;
                cout<<z.feasible(keep);
            }
            cout<<"\n";
        }else z.optimize(steps,seed);
    }
    return 0;
}
#endif
