// No inversion. Consume the stream explicitly from every input start and repeat
// the deal with an independent swap-pop comparison.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <ctime>
#include <vector>
#include <algorithm>
using L=long long;
constexpr L p=2147483647;
int step(int x){
    int q=x/127773;
    int y=16807*(x-q*127773)-2836*q;
    return y>0?y:y+p;
}
int main(){
    clock_t start=clock();
    int target,first,nstarts,k,pol,r,f,m,s;
    L tests=0,outside=0,calls=0,rows=0,forced=0,leading=0;
    int longest=0;
    while(scanf("%d%d%d%d%d%d%d%d%d",&target,&first,&nstarts,&k,&pol,&r,&f,&m,&s)==9){
        // Begin at the furthest start plus one draw, advancing one step at a time.
        for(int index=0,seed=first;index<=nstarts+1;++index,seed=step(seed)){
            int x=seed;
            int n=82+int(pol!=0);
            unsigned char seen[83]{};
            for(int j=0;j<k;j++){
                int mark=j+1,held=pol==1?0:pol==2?82:pol==3?j:82-j;
                if(pol)seen[held]=mark;
                int count=0,length=0,sum=0;
                do {
                    ++length;
                    assert(length<=4096);
                    x=step(x);
                    L value=L(n-r)*x;
                    int bucket=value/p;
                    bucket+=r && 2*(value%p)>p;
                    if(seen[bucket]==mark){
                        leading+=(count==0);
                        continue;
                    }
                    seen[bucket]=mark; ++count;sum+=bucket;
                }while(count<82-f);
                int expected=n*(n-1)/2-(pol?held:0);
                if(f) {
                    int missing=expected-sum;
                    assert(missing>=0 && missing<n && seen[missing]!=mark);
                    seen[missing]=mark;
                    ++forced;sum+=missing;
                }
                assert(sum==expected);
                ++rows;calls+=length;
                longest=std::max(longest,length);
            }
            int perm[82];
            for(int i=0;i<m;i++)perm[i]=i;
            for(int i=m-1;i>=1-s;--i){
                x=step(x);
                int j=(2*L(i)*x+p)/(2*p);
                std::swap(perm[j],perm[i]);
            }
            bool hit=index>0 && index<=nstarts;
            assert(hit==(x==target));
            if(!hit){++outside;continue;}
            ++tests;
            bool used[82]{};
            for(int i=0;i<m;i++){assert(!used[perm[i]]);used[perm[i]]=true;}
            int pool[83],deck[83];
            for(int i=0;i<83;i++)pool[i]=deck[i]=i;
            L y=target;
            for(int i=82;i>=74;--i){
                x=step(x);
                y=y*16807%p;
                assert(y==x);
                int j=(2*L(i)*x+p)/(2*p);
                int t=pool[j];
                pool[j]=pool[i];
                int ref=(i*y+p/2)/p;
                std::swap(deck[i],deck[ref]);
                assert(t==deck[i]);
            }
        }
        assert(double(clock()-start)/CLOCKS_PER_SEC<1500);
    }
    printf("%lld %lld %lld %lld %lld %lld %d %.5f\n",tests,outside,calls,rows,forced,leading,longest,double(clock()-start)/CLOCKS_PER_SEC);
}
