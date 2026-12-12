// Integer upper bound on mixed verse diversity. No ciphertext input.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdio>
#include <numeric>
#include <vector>
using namespace std;
constexpr int scale=1024, N=6889;
using Prices=array<int,N>;
using Panel=array<int,9>;
using Book=vector<vector<int>>;
using List=vector<vector<int>>;

int maximum(const Book&book,const Prices&w,int n,List& pool){
    const vector<int> *chosen=nullptr;
    int pos=-1,best=-1,m=n/2;
    for(const auto&t:book){
        for(int p:{0,1}){
            array<unsigned char,N> seen{};
            int score=0;
            for(int j=p;j+1+n%2<int(t.size());j+=2){
                int y=t[j];
                if(!seen[y]++)score+=scale-w[y];
                if(j>=2*m){
                    int x=t[j-2*m];
                    if(!--seen[x])score-=scale-w[x];
                }
                if(j>=2*m-2 && score>best){
                    best=score;
                    pos=j-2*m+2;
                    chosen=&t;
                }
            }
        }
    }
    assert(chosen && pos>=0 && pos+n<=int(chosen->size()));
    vector<int> v;
    for(int j=0;j<m;j++)v.push_back((*chosen)[pos+2*j]);
    sort(v.begin(),v.end());
    v.erase(unique(v.begin(),v.end()),v.end());
    int check=0;
    for(int x:v)check+=scale-w[x];
    assert(check==best);
    if(find(pool.begin(),pool.end(),v)==pool.end())pool.push_back(v);
    return best;
}
void improve(Prices&w,const array<List,9>&pool){
    for(int step:{64,32,16,8,4,2,1,1})for(int rep=0;rep<16;rep++){
        Prices increment;
        increment.fill(-1);
        for(auto &panel:pool){
            int best=-1;
            const vector<int>*selected=nullptr;
            for(auto &v:panel){
                int value=0;
                for(int x:v)value+=scale-w[x];
                if(value>best){best=value;selected=&v;}
            }
            for(int x:*selected)++increment[x];
        }
        for(int i=0;i<N;i++)w[i]=clamp(w[i]+step*increment[i],0,scale);
    }
}
int replay(const Book&book,const Prices&w,int length){
    int best=0;
    for(const auto&t:book)for(int parity:{0,1}){
        int n=(int(t.size())-length-parity)/2+1,m=length/2;
        assert(int(t.size())>=length+1);
        vector<int>d(n+1);
        Prices end{};
        for(int j=0;j<n+m-1;j++){
            int y=t[parity+2*j];
            int a=max(j-m+1,end[y]),b=min(n,j+1);
            if(a<b){
                d[a]+=scale-w[y];d[b]-=scale-w[y];
                end[y]=b;
            }
        }
        int cum=0;
        for(int x:d){cum+=x;best=max(best,cum);}
        assert(cum==0);
    }
    return best;
}

int main(){
    using Clock=chrono::steady_clock;
    Book book;
    for(int i=0;i<300;i++){
        int n;
        if(scanf("%d",&n)!=1)return 1;
        vector<int> t(n,-1);
        int last=0;
        for(int j=0;j<n;j++){
            int x;
            if(scanf("%d",&x)!=1)return 1;
            if(j)t[j-1]=last*83+x;
            last=x;
        }
        book.push_back(std::move(t));
    }
    for(int cut:{0,24}){
        Panel sizes{};
        for(int&n:sizes)if(scanf("%d",&n)!=1)return 1;
        Prices w{};
        for(int &x:w)if(scanf("%d",&x)!=1)return 1;
        auto start=Clock::now();
        Prices saved{};
        Panel bestMax{};
        int best=1000000000,at=-1;
        array<List,9> pools;
        for(int round=0;round<96;round++){
            if(chrono::duration<double>(Clock::now()-start).count()>780)break;
            int total=accumulate(w.begin(),w.end(),0);
            Panel local;
            for(int j=0;j<9;j++){
                local[j]=maximum(book,w,sizes[j],pools[j]);
                total+=local[j];
            }
            if(total<best){
                best=total;saved=w;at=round;bestMax=local;
            }
            printf("round %d %d %d\n",cut,round,total);
            if(round%8==0)fflush(stdout);
            improve(w,pools);
        }
        printf("result %d %d %d",cut,at,best);
        for(int j=0;j<9;j++){
            int value=replay(book,saved,sizes[j]);
            assert(value==bestMax[j]);
            printf(" %d",value);
        }
        for(int x:saved)printf(" %d",x);
        puts("");fflush(stdout);
    }
}
