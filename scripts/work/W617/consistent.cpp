#define CONSISTENT
#include "variable.cpp"
#include <set>
#include <numeric>

template<int L>
using Slice=array<Mask,L>;
template<int L>
using States=array<Slice<L>,(1<<L)>;

// mask positions from old to new. A retained singleton wire is encoded
// by its position, with a sentinel in the slots array.
template<int L>
States<L> start(int width){
    States<L> s{};
    for(int m=0;m<(1<<L);m++)
        for(int i=0;i<L;i++)s[m][i]=(m>>i)&1?((1u<<width)-1):1;
    return s;
}

template<int L>
int propagate(const Row& y,int b,int c,int width=30,int mod=83){
    auto s=start<L>(width);
    constexpr int M=1<<L;
    for(int t=L;t<(int)y.size();t++){
        States<L> next{};
        int sum=(y[t]+c)%mod;
        array<Mask,L> wire{};
        for(int i=0;i<L;i++){
            int v=(y[t]+b+mod-y[t-L+i])%mod;
            if(v<width)wire[i]=1u<<v;
        }
        bool live=false;
        for(int m=0;m<M;m++){
            if(!s[m][0])continue;
            Mask p=0,z=0;
            for(int i=0;i<L;i++){
                if((m>>i)&1)p|=s[m][i];
                else z|=wire[i];
            }
            if(mod==83)z|=reflect(p,sum);
            else for(int i=0;i<width;i++){
                int x=(sum-i+mod)%mod;
                if(x<width&&((p>>i)&1))z|=1u<<x;
            }
            if(!z)continue;
            live=true;
            for(int k:{0,1}){
                auto& out=next[(m>>1)+k*M/2];
                for(int i=1;i<L;i++)out[i-1]|=s[m][i];
                out[L-1]|=k?z:1;
            }
        }
        // Independent local verification: for each successor mask,
        // enumerate the two compatible prior masks and each possible read.
        for(int newmask=0;newmask<M;newmask++){
            Slice<L> expected{};
            for(int bit=0;bit<2;bit++){
                int parent=(newmask*2+bit)%M;
                auto& before=s[parent];
                if(!before[L-1])continue;
                Mask possible=0;
                for(int j=0;j<L;j++){
                    if((parent>>j)&1){
                        for(Mask xs=before[j];xs;xs&=xs-1){
                            int x=(y[t]+c+mod-__builtin_ctz(xs))%mod;
                            if(x<width)possible|=1u<<x;
                        }
                    }else{
                        int x=(y[t]+mod-y[t-L+j]+b)%mod;
                        if(x<width)possible|=1u<<x;
                    }
                }
                if(possible){
                    for(int i=0;i<L-1;i++)expected[i]|=before[i+1];
                    expected[L-1]|=(newmask>=M/2)?possible:1;
                }
            }
            assert(next[newmask]==expected);
        }
        if(!live)return t;
        s=next;
    }
    return -1;
}

void exhaustive(){
    // Identity numbering. Two slots and values in Z/5, source {0,1}.
    int survivors=0,conflict=0;
    for(int code=0;code<15625;code++){
        int k=code;
        Row row(6);
        for(auto& x:row){x=k%5;k/=5;}
        set<pair<int,int>> q;
        for(int x:{0,1,row[0]})for(int y:{0,1,row[1]})q.insert({x,y});
        bool relaxed=true;
        vector<set<int>> domains(2,set<int>{0,1});
        for(int t=2;t<6;t++){
            set<pair<int,int>> step;
            for(auto [u,v]:q)for(int w:{u,v}){
                int z=(5+row[t]-w)%5;
                if(z<=1){step.insert({v,z});step.insert({v,row[t]});}
            }
            q=step;
            set<int> allowed;
            for(int j=t-2;j<t;j++){
                auto vals=domains[j];
                vals.insert(row[j]);
                for(int h:vals){
                    int z=(5+row[t]-h)%5;
                    if(z<2)allowed.insert(z);
                }
            }
            domains.push_back(allowed);
            relaxed&=!allowed.empty();
        }
        int fail=propagate<2>(row,0,0,2,5);
        if(!q.empty()){survivors++;assert(fail<0);}
        if(relaxed&&fail>=0){
            assert(q.empty());
            if(!conflict){for(int v:row)cerr<<v;cerr<<" ";}
            conflict++;
        }
    }
    cerr<<"tiny "<<survivors<<" "<<conflict<<endl;
    assert(conflict);
}

int main(){
    check();exhaustive();
    int n,m;
    while(cin>>n>>m){
        Packet raw(n);
        for(auto& p:raw){int k;cin>>k;p.resize(k);for(int& x:p)cin>>x;}
        if(m){
            for(auto& row:raw)assert(propagate<7>(row,0,0)<0);
            continue;
        }
        Row hist(n+1);
        for(int a=1;a<83;a++){
            auto p=raw;
            for(auto& row:p)for(auto& x:row)x=(x*a)%83;
            for(int b=0;b<83;b++){
                vector<vector<Mask>> masks;
                for(auto& row:p)masks.push_back(diffset(row,b));
                for(int c=0;c<83;c++){
                    int i=0;
                    while(i<n&&first_empty(p[i],masks[i],c)<0)i++;
                    if(i<n)continue;
                    i=0;
                    while(i<n&&propagate<7>(p[i],b,c)<0)i++;
                    hist[i]++;
                }
            }
        }
        assert(accumulate(hist.begin(),hist.end(),0)==82);
        for(int v:hist)cout<<v<<" ";
        cout<<endl;
    }
}
