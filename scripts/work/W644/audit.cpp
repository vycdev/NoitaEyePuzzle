// Reverse interval scan. Re-evaluate only equations with modified arguments.
// Each projection enumerates a rank and tests intersection of the other two sets.
#include <cstdint>
#include <iostream>
#include <algorithm>
#include <cassert>
#include <fstream>
#include <chrono>
using namespace std;
using Mask=uint32_t;
constexpr Mask full=(1u<<30)-1;
inline Mask rev(Mask x){return __builtin_bitreverse32(x)>>2;}
inline Mask projection(Mask a,Mask b,Mask c,int z){
    // b + c = z - a (mod 83). A pair sum is at most 58.
    uint64_t flipped=uint64_t(rev(c))<<29;
    Mask out=0;
    for(;a;a&=a-1){
        int i=__builtin_ctz(a);
        int target=z-i;
        if(target<0)target+=83;
        if(target<=58 && ((flipped>>(58-target))&b)) out|=1u<<i;
    }
    return out;
}
struct Equation {int p,q,z;};
struct Audit {
    int y[136],n;
    Equation eq[136];
    int events[136][14],cnt[136];
    Mask sets[136];
    bool dirty[136];
    int tasks[136],top,left,right,s;
    void put(int t){
        if(t<=right && min(eq[t].p,eq[t].q)>=left && !dirty[t]){
            tasks[top++]=t;
            dirty[t]=true;
        }
    }
    void update(int i,Mask m,int t){
        if(m==sets[i])return;
        sets[i]=m;
        for(int j=0;j<cnt[i];++j)
            if(events[i][j]!=t)put(events[i][j]);
    }
    bool check(int t){
        auto [p,q,z]=eq[t];
        Mask a=sets[t],b=sets[p],c=sets[q];
        Mask x=0,u=0,v=0;
        if(p==q){
            for(Mask i=b;i;i&=i-1){
                int j=__builtin_ctz(i), k=(z+83-(1+s)*j)%83;
                if(k<30 && (a>>k&1)){x|=1u<<k;u|=1u<<j;}
            }
        }else{
            if(s==-1){c=rev(c);z=(z+29)%83;}
            x=projection(a,b,c,z);
            if(!x)return false;
            u=(a==b ? x : projection(b,a,c,z));
            v=(c==b ? u : c==a ? x : projection(c,b,a,z));
            update(q,s==-1 ? rev(v) : v,t);
        }
        if(!x)return false;
        update(p,u,t);
        update(t,x,t);
        return true;
    }
    int length(int r,bool plain){
        right=r;top=0;
        fill(dirty,dirty+r+1,false);
        for(left=r;left>=0;--left){
            sets[left]=full;
            for(int j=0;j<cnt[left];++j){
                int t=events[left][j];
                if(plain)put(t);
                else if(t<=right && min(eq[t].p,eq[t].q)==left){
                    int diff=eq[t].z-y[eq[t].p]-s*y[eq[t].q];
                    if((diff+166)%83>29)return r-left;
                }
            }
            while(top){
                int i=tasks[--top];dirty[i]=false;
                if(!check(i))return r-left;
            }
        }
        return r+1;
    }
    void run(int a[],int b[],int mode,istream& receipt){
        s=mode==0?1:-1;
        fill(cnt,cnt+n,0);
        for(int t=0;t<n;t++){
            int p=t-a[t%5],q=t-b[t%5];
            if(mode==2)swap(p,q);
            eq[t]={p,q,y[t]};
            if(min(p,q)<0)continue;
            for(int j:{p,q,t}) events[j][cnt[j]++]=t;
        }
        for(bool plain:{true,false}){
            int k=0,high=0,end=n-1;
            for(int r=n-1;r>=0;--r){
                int len=length(r,plain);
                if(len<=r && r==end){k++;end-=len+1;}
                high=max(high,len);
            }
            int count,mx;
            receipt>>count>>mx;
            assert(receipt && count==k && mx==min(high,60));
        }
    }
};
#ifndef AS_LIBRARY
int main(){
    auto start=chrono::steady_clock::now();
    ifstream table("generated/work_W644/table.txt");
    Audit g[9];
    for(auto& panel:g){
        cin>>panel.n;
        for(int j=0;j<panel.n;++j)cin>>panel.y[j];
    }
    assert(cin);
    int a[]={8,8,8,8,8},b[]={6,6,6,6,6};
    int count=0;
    for(int i=0;i<61;i++){
        if(i==1){int A[]={4,5,8,8,10};copy(A,A+5,a);}
        fill(b,b+5,6);
        for(int j=0;j<121;j++){
            if(j==1){int B[]={1,5,6,9,12};copy(B,B+5,b);}
            for(int mode=0;mode<3;mode++){
                for(auto& panel:g)panel.run(a,b,mode,table);
                ++count;
            }
            next_permutation(b,b+5);
        }
        next_permutation(a,a+5);
    }
    int extra;
    assert(!(table>>extra));
    cout<<count<<" rows fully matched in "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" seconds\n";
}
#endif
