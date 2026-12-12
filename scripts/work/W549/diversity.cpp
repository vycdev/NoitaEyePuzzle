// Deterministic upper bound on distinct pairs from multiple verse windows.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <numeric>
#include <vector>
#include <set>
using namespace std;
constexpr int K=192,N=6889;
using Rank=array<int,N>;
using Curve=array<int,K+1>;
using Book=vector<vector<int>>;

void update(const vector<int> &tape,int length,const Rank&rank,Curve &best){
    int m=length/2;
    for(int parity:{0,1}){
        array<int,N> counts{};
        array<int,K+1> active{};
        int size=0;
        for(int i=parity;i+1<int(tape.size());i+=2){
            if(i>=2*m){
                int y=tape[i-2*m];
                if(!--counts[y]){
                    size--;active[rank[y]]=0;
                }
            }
            int x=tape[i];
            if(!counts[x]++){
                size++;active[rank[x]]=1;
            }
            if(i<2*m-2 || i+1+length%2>=int(tape.size()))continue;
            int current=size;
            for(int j=0;j<=K && current>best[K];j++){
                best[j]=max(best[j],current);
                current-=active[j];
            }
        }
    }
}

// Second route: each eligible occurrence contributes an interval of
// window starts. Union per token by adding only the newly covered end.
int verify(const vector<int>&tape,int length,const Rank&rank,int k){
    int peak=0,m=length/2;
    for(int parity:{0,1}){
        if(int(tape.size())<length+parity)continue;
        int n=(int(tape.size())-length-parity)/2+1;
        vector<int> d(n+1);
        array<int,N> right{};
        for(int i=0;i<n+m-1;i++){
            int y=tape[parity+2*i];
            if(rank[y]<k)continue;
            int a=max(i-m+1,right[y]),b=min(n,i+1);
            if(a<b){
                d[a]++;d[b]--;
                right[y]=b;
            }
        }
        int count=0;
        for(int x:d){count+=x;peak=max(peak,count);}
        assert(count==0);
    }
    return peak;
}

int tiny(){
    int tests=0;
    for(int code=0;code<729;code++){
        int v=code;
        vector<int> a;
        Rank rank{};
        rank[1]=1;rank[2]=K;
        for(int i=0;i<6;i++){a.push_back(v%3);v/=3;}
        a.push_back(-1);
        for(int l=2;l<=7;l++){
            Curve b{};
            update(a,l,rank,b);
            for(int k:{0,1,2,K}){
                int truth=0;
                for(int s=0;s+l<=7;s++){
                    set<int> seen;
                    for(int i=0;i<l/2;i++)if(rank[a[s+2*i]]>=k)seen.insert(a[s+2*i]);
                    truth=max(truth,int(seen.size()));
                }
                assert(b[k]==truth && verify(a,l,rank,k)==truth);
                tests++;
            }
        }
    }
    return tests;
}
int main(){
    array<int,18> lengths,caps;
    for(auto line:{&lengths,&caps})for(int& x:*line)if(scanf("%d",&x)!=1)return 1;
    array<Book,6> corpora;
    for(Book &book:corpora)for(int j=0;j<50;j++){
        int n;
        if(scanf("%d",&n)!=1)return 1;
        vector<int> t(n,-1);
        int prev=-1;
        for(int i=0;i<n;i++){
            int c;
            if(scanf("%d",&c)!=1)return 1;
            if(i)t[i-1]=83*prev+c;
            prev=c;
        }
        book.push_back(std::move(t));
    }
    printf("%d\n",tiny());
    // Format order EN letters, space, marks, FI letters, space, marks.
    for(int mask:{1,2,4,8,16,32,7,56,9,18,36,63}){
        Rank freq{},indices{},rank;
        vector<const vector<int>*> texts;
        for(int b=0;b<6;b++)if(mask>>b&1)for(auto &t:corpora[b]){
            texts.push_back(&t);
            for(int x:t)if(x>=0)freq[x]++;
        }
        iota(indices.begin(),indices.end(),0);
        sort(indices.begin(),indices.end(),[&](int a,int b){
            return freq[a]==freq[b]?a<b:freq[a]>freq[b];});
        rank.fill(K);
        for(int j=0;j<K;j++)rank[indices[j]]=j;
        for(int cut:{0,9}){
            array<Curve,9> curves{};
            for(int j=0;j<9;j++)
                for(auto tape:texts)update(*tape,lengths[cut+j],rank,curves[j]);
            for(bool capped:{false,true}){
                int upper=10000,winner=-1;
                for(int k=0;k<=K;k++){
                    int bound=k;
                    for(int j=0;j<9;j++)bound+=min(curves[j][k],capped?caps[cut+j]:10000);
                    if(bound<upper){upper=bound;winner=k;}
                }
                printf("%d %d %d %d %d",mask,cut,int(capped),upper,winner);
                for(int j=0;j<9;j++){
                    int alt=0;
                    for(auto tape:texts)alt=max(alt,verify(*tape,lengths[cut+j],rank,winner));
                    assert(alt==curves[j][winner]);
                    printf(" %d",alt);
                }
                puts("");fflush(stdout);
            }
        }
    }
}
