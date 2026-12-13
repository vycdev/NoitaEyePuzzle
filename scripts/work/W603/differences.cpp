// Necessary bounds only, never choose any key or produce plaintext.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using U=unsigned __int128;
constexpr U all=(U(1)<<83)-1;
constexpr int infinity=99;
int penalty[83];
U freebit[83],paidbit[83];
using Costs=array<U,7>;
struct Group{
    int n=0,v[25];
    U plain=all,valid=all;
    void add(int x){
        v[n++]=x;
        plain&=freebit[x];
        valid&=freebit[x]|paidbit[x];
    }
};
using Win=array<Group,25>;
using Domain=array<Costs,25>;
using Scores=array<int,25>;

int bit(U x){return (uint64_t)x?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
int first(const Costs &c){
    for(int k=0;k<7;k++)if(c[k])return k;
    return infinity;
}
U delta(U a,U b){
    if(!a||!b)return 0;
    if(a==all||b==all)return all;
    U result=0;
    while(a && result!=all){
        int i=bit(a);
        result|=((b>>i)|(b<<(83-i)))&all;
        a&=a-1;
    }
    return result;
}

// Sum of local minima by difference, using disjoint cost masks.
int edge(const Domain &data,int a,int b,bool rev){
    Costs reachable{};
    reachable[0]=all;
    for(int j=0;j<5;j++){
        const auto &x=data[rev?5*j+a:5*a+j];
        const auto &y=data[rev?5*j+b:5*b+j];
        Costs joint{},next{};
        U earlier=0;
        for(int cost=0;cost<=6 && earlier!=all;cost++){
            for(int i=0;i<=cost;i++)joint[cost]|=delta(x[i],y[cost-i]);
            joint[cost]&=~earlier;
            earlier|=joint[cost];
        }
        for(int p=0;p<=6;p++)if(reachable[p])
            for(int c=0;c+p<=6;c++)next[c+p]|=reachable[p]&joint[c];
        if(first(next)>6)return infinity;
        reachable=next;
    }
    return first(reachable);
}

using Choices=array<vector<pair<int,int>>,25>;
// Direct Cartesian differences and integer costs for an independent check.
int reference(const Choices &c,int a,int b,bool rev){
    int total[83]={};
    for(int j=4;j>=0;j--){
        int best[83];
        fill(best,best+83,infinity);
        auto &x=c[rev?5*j+a:5*a+j];
        auto &y=c[rev?5*j+b:5*b+j];
        for(auto [u,pu]:x)for(auto [v,pv]:y){
            int d=(v-u+83)%83;
            best[d]=min(best[d],pu+pv);
        }
        for(int k=0;k<83;k++)total[k]+=best[k];
    }
    int ans=*min_element(total,total+83);
    return ans<=6?ans:infinity;
}

int bound(const Domain &d,const Scores &independent,const Choices &c){
    int result=0;
    for(int rev=0;rev<2;rev++){
        int one[5]={},two[5][5]={};
        for(int i=0;i<25;i++)one[rev?i%5:i/5]+=independent[i];
        for(int i=0;i<5;i++)for(int j=i+1;j<5;j++){
            int cost=edge(d,i,j,rev);
            assert(cost==reference(c,i,j,rev));
            assert(cost>=one[i]+one[j]);
            two[i][j]=two[j][i]=cost;
            int k=cost;
            for(int h=0;h<5;h++)if(h!=i && h!=j)k+=one[h];
            if(k>6)return infinity;
            result=max(result,k);
        }
        for(int i=0;i<5;i++)for(int j=i+1;j<5;j++){
            int rest[3],pos=0;
            for(int h=0;h<5;h++)if(h!=i && h!=j)rest[pos++]=h;
            int triangle=0;
            for(int h=0;h<3;h++){
                int k=two[rest[(h+1)%3]][rest[(h+2)%3]];
                triangle+=k;
                result=max(result,two[i][j]+k+one[rest[h]]);
            }
            result=max(result,two[i][j]+(triangle+1)/2);
        }
    }
    return result;
}

// A budget <=6 can be padded to exactly 6. Check all 210 weak compositions,
// without using the pair/triangle covering formula or its rejection order.
bool allocationPossible(const Choices &c){
    for(bool rev:{true,false}){
        int minimum[5]={},joint[5][5]={};
        for(int i=0;i<5;i++){
            for(int j=0;j<5;j++){
                int cell=99;
                for(auto v:c[rev?5*j+i:5*i+j])cell=min(cell,v.second);
                minimum[i]+=cell;
            }
            for(int j=0;j<i;j++)joint[i][j]=reference(c,i,j,rev);
        }
        bool found=false;
        for(int i=0;i<=6;i++)for(int j=0;j<=6-i;j++)
            for(int k=0;k<=6-i-j;k++)for(int h=0;h<=6-i-j-k;h++){
                int parts[5]={i,j,k,h,6-i-j-k-h};
                bool ok=true;
                for(int u=0;u<5;u++){
                    if(parts[u]<minimum[u])ok=false;
                    for(int v=0;v<u;v++)if(parts[u]+parts[v]<joint[u][v])ok=false;
                }
                found|=ok;
            }
        if(!found)return false;
    }
    return true;
}

pair<int,int> screen(const Win &x,const Win &y,const Win &z){
    int lo=0;
    for(int i=0;i<25;i++){
        if(!(x[i].valid&y[i].valid&z[i].valid))return {99,99};
        if(!(x[i].plain&y[i].plain&z[i].plain) && ++lo>6)return {99,99};
    }
    Domain d{};
    Scores independent{};
    int sum=0;
    for(int i=0;i<25;i++){
        d[i][0]=all;
        for(auto g:{&x[i],&y[i],&z[i]})for(int h=0;h<g->n;h++){
            int v=g->v[h];
            for(int p=6;p>0;p--)d[i][p]=(d[i][p]&freebit[v])|(d[i][p-1]&paidbit[v]);
            d[i][0]&=freebit[v];
        }
        sum+=(independent[i]=first(d[i]));
        if(sum>6)return {99,99};
    }
    Choices c;
    for(int i=0;i<25;i++){
        Costs audit{};
        for(int k=0;k<83;k++){
            int p=0;
            for(auto g:{&z[i],&y[i],&x[i]})for(int h=0;h<g->n;h++)
                p+=penalty[(g->v[h]+83-k)%83];
            if(p<=6){
                audit[p]|=U(1)<<k;
                c[i].emplace_back(k,p);
            }
        }
        assert(d[i]==audit);
    }
    int answer=bound(d,independent,c);
    if(answer>6)assert(!allocationPossible(c));
    return {sum,answer};
}

void check(){
    // All 32x32 subsets on five points including an 82/0 seam.
    int labels[]={0,1,39,81,82};
    for(int a=0;a<32;a++)for(int b=0;b<32;b++){
        U x=0,y=0,want=0;
        for(int i=0;i<5;i++)if(a>>i&1)x|=U(1)<<labels[i];
        for(int j=0;j<5;j++)if(b>>j&1)y|=U(1)<<labels[j];
        for(int i:labels)for(int j:labels)if((x>>i&1)&&(y>>j&1))
            want|=U(1)<<((j+83-i)%83);
        assert(delta(x,y)==want);
    }
    // Exhaust all 2^10 binary phase-offset plants and bound against each witness.
    for(int mask=0;mask<1024;mask++){
        Domain d{}; Scores lo{}; Choices c;
        int planted=0;
        for(int h=0;h<25;h++){
            int u=(mask>>(h/5))&1, v=(mask>>(5+h%5))&1;
            int target=u+v;
            lo[h]=99;
            for(int k=0;k<3;k++){
                int p=(k==target)?int((mask+h)%7==0):1+(h+k)%3;
                if(k==target)planted+=p;
                d[h][p]|=U(1)<<k;
                c[h].emplace_back(k,p);
                lo[h]=min(lo[h],p);
            }
        }
        assert(bound(d,lo,c)<=planted);
    }
}

int main(){
    fill(penalty,penalty+83,99);
    for(int j=0;j<41;j++){
        int v;cin>>v;
        penalty[v]=int(j>=30);
        for(int x=0;x<83;x++)(j>=30?paidbit[x]:freebit[x])|=U(1)<<((x-v+83)%83);
    }
    check();
    for(int test=0;test<30;test++){
        vector<vector<Win>> bank(test<24?3:9);
        for(auto &panel:bank){
            int n;cin>>n;assert(cin && n>=25 && n<=135);
            vector<int> bin(n),wire(n);
            for(int i=0;i<n;i++)cin>>bin[i]>>wire[i];
            for(int start=0;start+25<=n;start++){
                Win w;bool valid=true;
                for(int i=start;i<start+25;i++){
                    w[bin[i]].add(wire[i]);
                    if(!w[bin[i]].valid)valid=false;
                }
                if(valid)panel.push_back(w);
            }
            if(test<24)assert(panel.size()==1);
        }
        int hist[7][8]={};
        for(int i=0;i<int(bank.size());i++)for(int j=i+1;j<int(bank.size());j++)
            for(int k=j+1;k<int(bank.size());k++)for(auto &a:bank[i])
                for(auto &b:bank[j])for(auto &c:bank[k]){
                    auto [lo,hi]=screen(a,b,c);
                    if(test<24)assert(hi<=(test<12?0:6));
                    if(lo<=6)hist[lo][min(hi,7)]++;
                }
        if(test>=24){
            for(auto &r:hist)for(int n:r)cout<<n<<" ";
            cout<<endl;
        }
    }
}
