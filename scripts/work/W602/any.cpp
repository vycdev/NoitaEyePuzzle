#include <algorithm>
#include <vector>
#include <string>
#include <map>
#include <cassert>
#include <cstdint>
using namespace std;
using Count=long long;
constexpr int MAX=136;
struct Option {
    int b,l;
    int pos[8];
};
struct Grid{
    vector<Option> by[9];
    int maxfreq=0,n2=0,n,maximum=0;
    Count nodes=0;
    Grid(int n,const unsigned char *z):n(n){
        map<string,vector<int>> groups;
        for(int i=0;i<n;i++){
            string key;
            for(int j=i;j<n && j-i+1<=n/2;j++){
                key+=z[j];sort(key.begin(),key.end());
                groups[key].push_back(i);
            }
        }
        int id=0;
        for(auto &entry:groups){
            int l=entry.first.size();
            auto& v=entry.second;
            if(v.back()-v.front()<l)continue;
            assert(v.size()<=8);
            int cap=0;
            for(int mask=1;mask<(1<<(int)v.size());mask++){
                Option a{id,l,{}};
                int k=0;
                for(int j=0;j<(int)v.size();j++)if(mask>>j&1){
                    if(k && v[j]-a.pos[k-1]<l){k=0;break;}
                    a.pos[k++]=v[j];
                }
                if(k>=2){
                    by[k].push_back(a);
                    maxfreq=max(k,maxfreq);
                    cap=max(cap,k);
                }
            }
            n2+=(l-1)*(cap-1);
            id++;
        }
    }
    int groups,wordcount,required;
    struct Var{int freq,word[8],size;const Option *choice[256];};
    Var var[68];
    int gidx[MAX],oidx[MAX];
    bool occupied[10000]{};
    const Option *pick[68];
    bool dfs(int depth,int score){
        nodes++;
        if(depth==groups)return score>=required;
        int select=-1,least=999,capacity=score;
        for(int i=0;i<groups;i++)if(!pick[i]){
            int cnt=0,hi=0;
            auto& v=var[i];
            for(int j=0;j<v.size;j++){
                auto a=v.choice[j];
                if(occupied[a->b])continue;
                bool ok=true;
                for(int k=0;k<v.freq && ok;k++){
                    int t=v.word[k],x=a->pos[k];
                    for(int h=t-1;h>=0;h--)if(gidx[h]>=0 && pick[gidx[h]]){
                        auto b=pick[gidx[h]];
                        int gap=x-b->pos[oidx[h]]-b->l;
                        if(gap<t-h-1 || (h+1==t && gap))ok=false;
                        break;
                    }
                    for(int h=t+1;h<wordcount;h++)if(gidx[h]>=0 && pick[gidx[h]]){
                        auto b=pick[gidx[h]];
                        int gap=b->pos[oidx[h]]-x-a->l;
                        if(gap<h-t-1 || (t+1==h && gap))ok=false;
                        break;
                    }
                }
                if(ok){
                    hi=max(hi,a->l);
                    swap(v.choice[cnt++],v.choice[j]);
                }
            }
            if(!cnt)return false;
            if(cnt<least){least=cnt;select=i;}
            capacity+=hi*(v.freq-1);
        }
        if(capacity<required)return false;
        auto& v=var[select];
        for(int j=0;j<least;j++){
            auto a=v.choice[j];
            occupied[a->b]=true;pick[select]=a;
            bool ok=dfs(depth+1,score+a->l*(v.freq-1));
            occupied[a->b]=false;pick[select]=nullptr;
            if(ok)return true;
        }
        return false;
    }
    bool check(int m,int *tag,int *freq,int *lookup,int cut){
        wordcount=m;groups=0;required=cut;
        for(int i=0;i<m;i++)lookup[tag[i]]=-1;
        for(int i=0;i<m;i++){
            int t=tag[i];
            gidx[i]=-1;
            if(freq[t]<2)continue;
            if(lookup[t]<0){
                lookup[t]=groups;var[groups].freq=0;
                pick[groups++]=nullptr;
            }
            int h=gidx[i]=lookup[t];
            auto& v=var[h];
            oidx[i]=v.freq;
            v.word[v.freq++]=i;
        }
        int low[MAX],high[MAX];
        for(int i=0;i<m;i++){low[i]=i;high[i]=n-m+i+1;}
        for(int h=0;h<groups;h++){
            auto& v=var[h];
            v.size=0;
            for(auto& a:by[v.freq]){
                int l=a.l;
                if(a.pos[0]<v.word[0] || a.pos[v.freq-1]+l>high[v.word[v.freq-1]])continue;
                bool ok=true;
                for(int k=1;k<v.freq;k++){
                    int gap=a.pos[k]-a.pos[k-1]-l,need=v.word[k]-v.word[k-1]-1;
                    if(gap<need || (!need && gap)){ok=false;break;}
                }
                if(ok){assert(v.size<256);v.choice[v.size++]=&a;}
            }
            if(!v.size)return false;
        }
        for(int pass=0;pass<8;pass++){
            int bound=0;
            bool change=false;
            for(int h=0;h<groups;h++){
                auto& v=var[h];
                int l[8],u[8];fill(l,l+v.freq,n);fill(u,u+v.freq,0);
                int kept=0,best=0;
                for(int j=0;j<v.size;j++){
                    auto a=v.choice[j];
                    bool ok=true;
                    for(int k=0;k<v.freq;k++)
                        if(a->pos[k]<low[v.word[k]] || a->pos[k]+a->l>high[v.word[k]]){ok=false;break;}
                    if(ok){
                        v.choice[kept++]=a;
                        best=max(best,a->l);
                        for(int k=0;k<v.freq;k++){
                            l[k]=min(l[k],a->pos[k]+a->l);
                            u[k]=max(u[k],a->pos[k]);
                        }
                    }
                }
                v.size=kept;
                if(!kept)return false;
                bound+=best*(v.freq-1);
                for(int k=0;k<v.freq;k++){
                    int t=v.word[k];
                    if(t+1<m && low[t+1]<l[k]){low[t+1]=l[k];change=true;}
                    if(t && high[t-1]>u[k]){high[t-1]=u[k];change=true;}
                }
            }
            if(bound<cut)return false;
            if(!change)break;
            for(int i=1;i<m;i++)low[i]=max(low[i],low[i-1]+1);
            for(int i=m-2;i>=0;i--)high[i]=min(high[i],high[i+1]-1);
            for(int i=0;i<m;i++)if(high[i]<=low[i])return false;
        }
        return dfs(0,0);
    }
};
extern "C" int scan(int n,const unsigned char *z,int nr,int *ends,int *lens,int *tags,
                     int threshold,Count *stats,int *hits,int room){
    Grid grid(n,z);
    int total=ends[nr-1],num=0;
    vector<int> freq(total),lookup(total);
    for(int r=0,lo=0;r<nr;lo=ends[r++]){
        for(int i=lo;i<ends[r];i++){
            int groups=0,mass=0,rep=0,bad=0,j=i;
            for(;j<min(i+n,ends[r]);j++){
                int f=++freq[tags[j]];
                bad+=f==grid.maxfreq+1;
                if(f==2)groups++;
                if(f>1){mass+=lens[j];rep++;}
                if(f<2 || freq[tags[i]]<2 || groups<3 || mass<12)continue;
                stats[0]++;
                if(bad || rep+grid.n2<threshold)continue;
                stats[1]++;
                if(grid.check(j-i+1,tags+i,freq.data(),lookup.data(),threshold)){
                    if(num<room){hits[2*num]=i;hits[2*num+1]=j+1;}
                    num++;
                }
            }
            while(j>i)freq[tags[--j]]=0;
        }
    }
    stats[2]=grid.nodes;
    return num;
}
