// Index the product of the actual deck permutations, without aliasing states.
// Key indices 2 and 39. The right-hand components are all single transpositions.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using P=array<int,82>;
using Bits=unsigned long long;
struct Action{int mask,want,delta,x;};
int main(){
    clock_t start=clock();
    int f[29],g[29],mask[82]={},want[82]={},other[82]={};
    int m=0;
    for(int &x:f) cin>>x;
    for(int &x:g) cin>>x;
    for(int i=0;i<29;i++) if(g[i]>=0){
        int j=g[i];assert(!mask[i]&&!mask[j]&&i!=j);
        mask[i]=mask[j]=1<<m++;
        want[j]=mask[j];other[j]=i;other[i]=j;
    }
    assert(m==12);
    P id;
    iota(id.begin(),id.end(),0);
    vector<vector<int>> groups;
    for(int i=0;i<29;i++) if(f[i]>=0 && find(f,f+29,i)==f+29){
        vector<int> v;
        for(int x=i;x>=0;x=x<29?f[x]:-1) v.push_back(x);
        groups.push_back(v);
    }
    P unit={},base={},slot={};
    int left=1;
    vector<vector<vector<int>>> perms;
    for(auto v:groups){
        sort(v.begin(),v.end());
        for(int x:v){unit[x]=left;base[x]=perms.size();assert(mask[x]);}
        vector<vector<int>> a;
        do{a.push_back(v);}while(next_permutation(v.begin(),v.end()));
        left*=a.size();
        perms.push_back(a);
    }
    assert(left==110592);
    int total=left<<12;
    vector<array<Action,14>> moves(left);
    vector<int> equal(left,-1);
    auto unpack=[&](int l){
        P p=id;
        for(auto &a:perms){
            auto &u=a[0];auto &v=a[l%a.size()];
            for(size_t j=0;j<u.size();j++) p[u[j]]=v[j];
            l/=a.size();
        }
        return p;
    };
    for(int l=0;l<left;l++){
        auto p=unpack(l);
        int r=0;
        for(int i=0;i<82;i++) if(p[i]!=i){
            if(!mask[i] || p[i]!=other[i]){r=-1;break;}
            r|=mask[i];
        }
        equal[l]=r;
        int n=0;
        for(int x=0;x<29;x++) if(f[x]>=0){
            int z=p[x];
            auto &a=perms[base[x]];
            auto &u=a[0];
            int old=l/unit[x]%a.size();
            auto v=a[old];
            swap(v[find(u.begin(),u.end(),x)-u.begin()],v[find(u.begin(),u.end(),f[x])-u.begin()]);
            int delta=unit[x]*(int(find(a.begin(),a.end(),v)-a.begin())-old);
            moves[l][n++]={mask[z],want[z],delta,x};
        }
        assert(n==14);
    }
    assert(count_if(equal.begin(),equal.end(),[](int r){return r>=0;})==2);
    vector<unsigned char> parent(total,255);
    vector<Bits> cur(total/64),next(total/64);
    cur[0]=1;parent[0]=254;
    int count=1;
    for(int depth=1;;depth++){
        int added=0;
        for(int i=0;i<total/64;i++){
            Bits w=cur[i];
            cur[i]=0;
            while(w){
                int k=i*64+__builtin_ctzll(w);w&=w-1;
                int l=k>>12,r=k&4095;
                for(auto a:moves[l]) if((r&a.mask)==a.want){
                    int t=l+a.delta,b=r^a.mask;
                    int h=(t<<12)+b;
                    if(equal[t]==b){
                        if(!k) continue;
                        vector<int> path={a.x};
                        while(k){
                            int x=parent[k];path.push_back(x);
                            int q=k>>12,s=k&4095;
                            auto p=unpack(q);
                            int z=p[f[x]];
                            for(auto u:moves[q]) if(u.x==x){
                                k=((q+u.delta)<<12)+(s^mask[z]);
                                break;
                            }
                        }
                        assert(int(path.size())==depth);
                        cout<<"hit "<<count+added<<" "<<double(clock()-start)/CLOCKS_PER_SEC;
                        for(auto it=path.rbegin();it!=path.rend();it++) cout<<" "<<*it;
                        cout<<endl;
                        return 0;
                    }
                    if(parent[h]==255){
                        parent[h]=a.x;
                        next[h/64]|=1ULL<<(h%64);
                        added++;
                    }
                }
            }
        }
        cur.swap(next);
        count+=added;
        if(!added || double(clock()-start)/CLOCKS_PER_SEC>895){
            cout<<(added?"cap ":"empty ")<<count<<" "<<double(clock()-start)/CLOCKS_PER_SEC<<endl;
            break;
        }
    }
}
