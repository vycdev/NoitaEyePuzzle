// Anonymous exact coverage bounds. Input from packets.py, costs only.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Pair = array<int,2>;
using Rows = vector<vector<int>>;
int mod(int x){return (x+83)%83;}
#ifdef PUNCT
bool allowed[83];
struct Events{
    int diff[84]={},n=0;
    void add(int start,bool reflected){
        n++;
        // Base intervals are offsets relative to the zero-seed residual.
        for(auto ab: {Pair{0,31},Pair{36,38},Pair{41,43},Pair{55,56},Pair{60,60}}){
            int a=mod(start+(reflected?ab[0]:-ab[1]));
            int b=mod(start+(reflected?ab[1]:-ab[0]));
            diff[a]++;diff[b+1]--;
            if(b<a)diff[0]++;
        }
    }
    int cost()const{
        if(n<2)return 0;
        int now=0,best=0;
        for(int i=0;i<83;i++){now+=diff[i];best=max(best,now);}
        return n-best;
    }
};
#else
struct Events {
    int diff[84]={},n=0;
    void add(int start){
        n++;
        diff[start]++;
        if(start+30<=83) diff[start+30]--;
        else {diff[0]++; diff[start-53]--;}
    }
    int cost() const {
        if(n<=1) return 0;
        int now=0,best=0;
        for(int x=0;x<83;x++){now+=diff[x];best=max(best,now);}
        return n-best;
    }
};
#endif
// P = z + (-1)^(floor(i/9)+1) seed; z = wire - previous z.
Pair cost(const Rows& rows,int p,int mask){
    Events C[9],P[9];
    int known=0;
    for(auto &row:rows){
        int i=0,last[9]={},z[9]={};
        for(int t=0;t<int(row.size());t++) if(mask & (1<<(t%p))){
            int k=i%9,x=row[t];
#ifdef PUNCT
            if(i<9)C[k].add(x,false);
            else known+=!allowed[mod(x-last[k])];
            last[k]=x;
            z[k]=mod(x-z[k]);
            P[k].add(i/9%2?mod(-z[k]):z[k],i/9%2);
#else
            if(i<9) C[k].add(mod(x-29));
            else known+=mod(x-last[k])>=30;
            last[k]=x;
            z[k]=mod(x-z[k]);
            P[k].add(i/9%2 ? mod(-z[k]):mod(z[k]-29));
#endif
            i++;
        }
    }
    int b=0;
    for(int k=0;k<9;k++){known+=C[k].cost();b+=P[k].cost();}
    return {known,b};
}
// Independent replay. Convert each constraint to one point in a circular
// width-30 window. Scan in sorted order or use all possible initial ranks.
#ifdef PUNCT
int missed(int *x,int n,bool /* always enumerate in this bank */){
    if(n<=1)return 0;
    int best=0;
    for(int s=0;s<83;s++){
        int ok=0;
        for(int j=0;j<n;j++){
            int y=x[j]<0 ? s+83+x[j]+1 : x[j]+83-s;
            ok+=allowed[y>=83?y-83:y];
        }
        best=max(best,ok);
        if(best==n)return 0;
    }
    return n-best;
}
#else
int missed(int *x,int n,bool brute){
    if(n<=1)return 0;
    int best=0;
    if(brute){
        for(int a=0;a<83;a++){
            int ok=0;
            for(int j=0;j<n;j++)ok+=mod(x[j]-a)<30;
            best=max(best,ok);
        }
    } else {
        sort(x,x+n);
        int right=0;
        for(int j=0;j<n;j++){
            while(right<j+n && (right<n?x[right]:x[right-n]+83)<x[j]+30) right++;
            best=max(best,right-j);
        }
    }
    return n-best;
}
#endif
Pair replay(const Rows& rows,int p,int mask,bool brute){
    int idx[140],n=0;
    for(int base=0;base<135;base+=p)
        for(int bits=mask;bits;bits&=bits-1){
            int t=base+__builtin_ctz(bits);
            if(t<135)idx[n++]=t;
        }
    int C=0,P=0;
    for(int k=0;k<9 && k<n;k++){
        int a[9],b[144],u=0,v=0;
        for(auto &row:rows){
            int alt=0,sign=1;
            for(int j=k;j<n && idx[j]<int(row.size());j+=9){
                int x=row[idx[j]];
                if(j==k)a[u++]=x;
#ifdef PUNCT
                else C+=!allowed[(x+83-row[idx[j-9]])%83];
                alt+=sign*x;
                int value=(alt+83*20)%83;
                b[v++]=sign==1?value:-1-value;
#else
                else C+=!(x>=row[idx[j-9]] ? x-row[idx[j-9]]<30 : x+83-row[idx[j-9]]<30);
                alt+=sign*x;
                b[v++]=(alt+(sign==1?0:29)+83*20)%83;
#endif
                sign=-sign;
            }
        }
        C+=missed(a,u,brute); P+=missed(b,v,brute);
    }
    return {C,P};
}
Pair plus2(Pair x,Pair y){return {x[0]+y[0],x[1]+y[1]};}
void take(Pair &x,Pair y){for(int j=0;j<2;j++)x[j]=min(x[j],y[j]);}
// Partition by removing the block containing the lowest set bit.
struct DP {
    vector<Pair> w;
    vector<vector<Pair>> memo;
    DP(int n):w(n),memo(6,vector<Pair>(n,{-1,-1})){}
    Pair solve(int m,int k){
        if(!m || k==1)return w[m];
        auto &ans=memo[k][m];
        if(ans[0]<0){
            ans=w[m];
            int rest=m&(m-1);
            for(int s=rest;s;s=(s-1)&rest)
                take(ans,plus2(w[m^s],solve(s,k-1)));
        }
        return ans;
    }
    // Bottom-up on the low p-1 bits after removing the highest block.
    Pair check(int n){
        vector<Pair> prev=w;
        for(int k=2;k<=4;k++){
            vector<Pair> next=w;
            for(int m=1;m<(n>>(5-k));m++){
                int rest=m^(1<<(31-__builtin_clz(m)));
                for(int s=rest;s;s=(s-1)&rest)
                    take(next[m],plus2(prev[s],w[m-s]));
            }
            prev.swap(next);
        }
        Pair ans=w[n-1];
        for(int s=1;s<n/2;s++)take(ans,plus2(prev[s],w[n-1-s]));
        return ans;
    }
    Pair brute(int p,int t,array<int,5>& lanes){
        if(t==p){
            Pair a={};
            for(int m:lanes)a=plus2(a,w[m]);
            return a;
        }
        Pair ans={9999,9999};
        for(auto &m:lanes){m+=1<<t;take(ans,brute(p,t+1,lanes));m-=1<<t;}
        return ans;
    }
};
Pair printed(const Rows& rows,string d){
    Pair sum={};
    for(int j=0;j<5;j++){
        int m=0;
        for(int t=0;t<int(d.size());t++)if(d[t]%5==j)m|=1<<t;
        auto w=cost(rows,d.size(),m);
        assert(w==replay(rows,d.size(),m,true));
        sum=plus2(sum,w);
    }
    return sum;
}
int main(){
#ifdef PUNCT
    for(int i=0;i<30;i++)allowed[i]=true;
    for(char c:string("!\"'(),-.:;?"))allowed[30+c-33-(c>'Z'?26:0)]=true;
    assert(count(allowed,allowed+83,true)==41);
#endif
    auto start=chrono::steady_clock::now();
    string tag,d,f;
    int r,h;
    long long checked=0;
    while(cin>>tag>>r>>h>>d>>f){
        Rows rows(r);
        int total=0;
        for(auto &row:rows){
            int n;cin>>n;row.resize(n);total+=n;
            for(int &x:row)cin>>x;
        }
        if(!h){assert(printed(rows,d)[f=="P"]==0);continue;}
        cout<<tag<<" "<<total;
        for(string driver:{"book_s_a","tripping_extreme"})
            for(int rev=0;rev<2;rev++){
                auto w=printed(rows,driver);
                cout<<" "<<w[0]<<" "<<w[1];
                reverse(driver.begin(),driver.end());
            }
        for(int p=1;p<=h;p++){
            int n=1<<p;
            DP dp(n);
            for(int m=1;m<n;m++){
                dp.w[m]=cost(rows,p,m);
                assert(dp.w[m]==replay(rows,p,m,p<=6 || m%4093==0));
                checked++;
            }
            Pair ans=dp.solve(n-1,5);
            assert(ans==dp.check(n));
            array<int,5> lanes={};
            if(p<=6)assert(ans==dp.brute(p,0,lanes));
#ifndef PUNCT
            if(tag=="conflict")assert(ans[0]>=9 && ans[1]>=9);
#endif
            cout<<" "<<ans[0]<<" "<<ans[1];
        }
        cout<<endl;
    }
    cerr<<checked<<" costs "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" seconds\n";
}
