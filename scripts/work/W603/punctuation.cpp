// Punctuation minima under independent shifts per clock pair.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using U=unsigned __int128;
constexpr U all=(U(1)<<83)-1;
U letter[83],allowed[83];
int palette[83];

struct Group {
    U can=all,plain=all;
    int n=0,v[25];
    void add(int x){
        can&=allowed[x];
        plain&=letter[x];
        v[n++]=x;
    }
};
using Window=array<Group,25>;

int brute(const int *v,int n){
    int best=99;
    for(int k=0;k<83;k++){
        int p=0;
        for(int i=0;i<n;i++)p+=palette[(v[i]+k)%83];
        best=min(best,p);
    }
    return best;
}

// Enumerate feasible translations by set bits. Independently collect
// attainable costs by taking a disjoint union of two predecessor masks.
int both(const int *v,int n,U feasible){
    if(!feasible)return 99;
    int best=n;
    U pending=feasible;
    while(pending){
        int shift=(uint64_t)pending?__builtin_ctzll(pending):64+__builtin_ctzll(pending>>64);
        int cost=0;
        for(int i=0;i<n;i++)cost+=((v[i]-shift+83)%83>=30);
        best=min(best,cost);
        pending&=pending-1;
    }
    U dp[76];
    dp[0]=all;
    for(int i=0;i<n;i++){
        U free=letter[v[i]], paid=allowed[v[i]]^free;
        dp[i+1]=dp[i]&paid;
        for(int j=i;j>0;j--)dp[j]=(dp[j]&free)|(dp[j-1]&paid);
        dp[0]&=free;
    }
    int check=0;
    while(check<=n&&!dp[check])check++;
    assert(check==best);
    return best;
}

int cost(const Window &a,const Window &b,const Window &c){
    U can[25];
    for(int j=0;j<25;j++){
        can[j]=a[j].can & b[j].can & c[j].can;
        if(!can[j])return 99;
    }
    int loss=0;
    for(int j=0;j<25;j++){
        auto &x=a[j];auto &y=b[j];auto &z=c[j];
        if(x.plain&y.plain&z.plain)continue;
        int n=x.n+y.n+z.n, v[75];
        copy_n(x.v,x.n,v);
        copy_n(y.v,y.n,v+x.n);
        copy_n(z.v,z.n,v+x.n+y.n);
        loss+=both(v,n,can[j]);
    }
    return loss;
}

void controls(){
    int fail=0;
    for(int i=0;i<83;i++)for(int j=0;j<83;j++)for(int k=0;k<83;k++){
        int v[]={0,i,j,k};
        int want=brute(v,4);
        fail+=want==99;
        assert(both(v,4,allowed[0]&allowed[i]&allowed[j]&allowed[k])==want);
    }
    // Four observations may always fit. Exhaust 7- and 25-cell progressions too.
    for(int n:{7,25})for(int step=0;step<83;step++){
        int v[25];U ok=all;
        for(int i=0;i<n;i++){
            v[i]=i*step%83;
            ok&=allowed[v[i]];
        }
        int want=brute(v,n);
        fail+=want==99;
        assert(both(v,n,ok)==want);
    }
    assert(fail);
    cout<<"controls "<<fail<<endl;
}

int main(){
    fill(palette,palette+83,99);
    for(int j=0;j<41;j++){
        int v;cin>>v;
        assert(cin && (j>=30||v==j));
        palette[v]=int(j>=30);
        for(int x=0;x<83;x++){
            U bit=U(1)<<((x-v+83)%83);
            allowed[x]|=bit;
            if(j<30)letter[x]|=bit;
        }
    }
    controls();
    for(int test=0;test<30;test++){
        int panels=test<24?3:9;
        vector<vector<Window>> bank(panels);
        for(auto &row:bank){
            int n;cin>>n;assert(cin && n>=25 && n<=135);
            vector<int> bin(n),wire(n);
            for(int i=0;i<n;i++){
                cin>>bin[i]>>wire[i];
                assert(cin && bin[i]>=0 && bin[i]<25 && wire[i]>=0 && wire[i]<83);
            }
            for(int start=0;start+25<=n;start++){
                Window w;
                bool ok=true;
                for(int i=start;i<start+25;i++){
                    w[bin[i]].add(wire[i]);
                    if(!w[bin[i]].can)ok=false;
                }
                if(ok)row.push_back(w);
            }
        }
        long long hist[76]={};
        for(int i=0;i<panels;i++)for(int j=i+1;j<panels;j++)for(int k=j+1;k<panels;k++){
            for(auto &a:bank[i])for(auto &b:bank[j])for(auto &c:bank[k]){
                int p=cost(a,b,c);
                if(test<24){
                    assert(p<99 && p<=(test<12?0:15));
                    int full=0;
                    for(int h=0;h<25;h++){
                        int v[75],n=0;
                        for(auto w:{&a,&b,&c})for(int at=0;at<(*w)[h].n;at++)
                            v[n++]=(*w)[h].v[at];
                        full+=brute(v,n);
                    }
                    assert(full==p);
                }
                if(p<99)hist[p]++;
            }
        }
        if(test>=24){
            for(auto x:hist)cout<<x<<" ";
            cout<<endl;
        }
    }
}
