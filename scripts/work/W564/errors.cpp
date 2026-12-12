// No repaired texts. Projection onto at most two changed wire ranks per panel.
// Delta zero allowed. Infeasibility remains valid if edits must preserve no doubles.
#include <array>
#include <cassert>
#include <iostream>
#include <algorithm>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
using Row=vector<int>;
const Bits ALL=(Bits(1)<<83)-1;
int mod(int x){return (x%83+83)%83;}
struct Bank{
    bool member[83]={};
    Bits allow[83][83]={},other[83][83]={};
    Bank(){
        int n;cin>>n;
        while(n--){int v;cin>>v;member[v]=true;}
        for(int w=0;w<83;w++)for(int x=0;x<83;x++){
            for(int d=0;d<83;d++){
                if(member[(x+w*d)%83])allow[w][x]|=Bits(1)<<d;
            }
        }
        // Invert the multiplier and scan only targets in the bank.
        for(int w=0;w<83;w++){
            int inv=1;
            if(w)while((w*inv)%83!=1)inv++;
            for(int x=0;x<83;x++){
                if(!w)other[w][x]=member[x]?ALL:0;
                else for(int y=0;y<83;y++)if(member[y])other[w][x]|=Bits(1)<<mod((y-x)*inv);
                assert(other[w][x]==allow[w][x]);
            }
        }
    }
};
int low(Bits z){
    auto lo=static_cast<unsigned long long>(z);
    return lo?__builtin_ctzll(lo):64+__builtin_ctzll(static_cast<unsigned long long>(z>>64));
}
struct Case{
    int n;
    Row p,h;
    int g[135][135]={};
    Case(){
        int pp,a,b;
        cin>>n>>pp>>a>>b;assert(cin&&n<=135);
        Row c(n);
        p.resize(n);h.resize(n);
        for(int &z:c)cin>>z;
        for(int &z:p)cin>>z;
        for(int &z:h)cin>>z;
        // Direct substitution on basis differences and observed input
        for(int i=0;i<n;i++){
            int v=c[i];
            g[i][i]=1;
            for(int lag:{4,33}){
                int s=(lag==4?a:b);
                v-=s*(i<lag?24:(pp?p:c)[i-lag]);
                if(i<lag)continue;
                for(int j=0;j<=i-lag;j++){
                    int z=pp?g[i-lag][j]:int(j==i-lag);
                    g[i][j]=mod(g[i][j]-s*z);
                }
            }
            assert(p[i]==mod(v));
            for(int j=0;j<=i;j++)assert(g[i][j]==h[i-j]);
        }
    }
    int first(int begin,int end,const Bank &bank)const{
        assert(end-begin<=83);
        Bits need=0,cover[135]={};
        for(int i=begin;i<end;i++)if(!bank.member[p[i]]){
            Bits bit=Bits(1)<<(i-begin);
            need|=bit;
            for(int j=0;j<=i;j++)if(h[i-j])cover[j]|=bit;
        }
        if(!need)return 0;
        for(int j=0;j<end;j++)if(cover[j]==need){
            Bits ok=ALL;
            for(int i=max(begin,j);i<end&&ok;i++)ok&=bank.allow[h[i-j]][p[i]];
            if(ok)return 1;
        }
        for(int j=0;j<end;j++)for(int k=j+1;k<end;k++){
            if((cover[j]|cover[k])!=need)continue;
            Bits u=ALL,v=ALL;
            int both[83],sz=0;
            for(int i=max(j,begin);i<end&&u&&v;i++){
                int a=h[i-j],b=i<k?0:h[i-k];
                if(!b)u&=bank.allow[a][p[i]];
                else if(!a)v&=bank.allow[b][p[i]];
                else both[sz++]=i;
            }
            if(!u||!v)continue;
            for(;u;u&=u-1){
                int d=low(u);
                Bits e=v;
                for(int r=0;r<sz&&e;r++){
                    int i=both[r];
                    e&=bank.allow[h[i-k]][(p[i]+d*h[i-j])%83];
                }
                if(e)return 2;
            }
        }
        return 3;
    }
    int reverse(int begin,int end,const Bank &bank)const{
        // Every pair includes an ancestor of the last violation.
        // Use the larger index as the enumerated variable.
        int last=end-1;
        while(last>=begin&&bank.member[p[last]])last--;
        if(last<begin)return 0;
        for(int k=last;k>=0;k--)if(g[last][k]){
            Bits m=ALL;
            for(int i=end-1;i>=begin&&m;i--)m&=bank.other[g[i][k]][p[i]];
            if(m)return 1;
        }
        Row bad;
        for(int i=last;i>=begin;i--)if(!bank.member[p[i]])bad.push_back(i);
        for(int k=end-1;k>0;k--)for(int j=k-1;j>=0;j--){
            bool alive=true;
            for(int i:bad)if(!g[i][k]&&!g[i][j]){alive=false;break;}
            if(!alive)continue;
            Bits possible=ALL;
            for(int i=end-1;i>=begin&&possible;i--)if(!g[i][j])
                possible&=bank.other[g[i][k]][p[i]];
            for(;possible;possible&=possible-1){
                int y=low(possible);
                Bits x=ALL;
                for(int i=end-1;i>=begin&&x;i--)
                    x&=bank.other[g[i][j]][(p[i]+g[i][k]*y)%83];
                if(x)return 2;
            }
        }
        return 3;
    }
};
int main(){
    Bank banks[2];
    int tiny,plants,actual;cin>>tiny>>plants>>actual;
    for(int q=0;q<tiny+plants+actual;q++){
        Case x;
        for(auto &bank:banks){
            if(q<tiny){
                int lo,expected;cin>>lo>>expected;
                assert(x.first(lo,x.n,bank)==expected && x.reverse(lo,x.n,bank)==expected);
                continue;
            }
            int full=3;
            for(int t=0;t+66<=x.n;t++){
                int val=x.first(t,t+66,bank);
                assert(val==x.reverse(t,t+66,bank));
                full=min(full,val);
            }
            int late=x.first(66,x.n,bank);
            assert(late==x.reverse(66,x.n,bank));
            if(q<tiny+plants)assert(full<=2 && late<=2);
            else cout<<full<<" "<<late<<" ";
        }
        if(q>=tiny+plants)cout<<"\n";
    }
}
