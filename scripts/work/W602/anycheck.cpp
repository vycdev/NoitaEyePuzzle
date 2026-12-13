#include <algorithm>
#include <vector>
#include <map>
#include <array>
#include <cassert>
using namespace std;

// A bag is represented by its 83 counts. Enumerate all disjoint chains
// directly, then search domains of endpoints in source occurrence order.
using Pos=array<int,8>;
struct Chain{int key,len;Pos x;};
struct Replay{
    int threshold=12;
    int w,extra=0,limit=0;
    vector<Chain> pool[9];
    int last[136],which[136],index[136];
    int src[68][8],reps[68],chosen[68];
    int option[68][256],number[68];
    bool used[256]{};
    int count,groups;
    long long nodes=0;
    Replay(int n,const unsigned char *z):w(n){
        map<array<int,83>,vector<int>> bins;
        for(int i=0;i<w;i++){
            array<int,83> b{};
            for(int j=i;j<w && j-i+1<=w/2;j++){
                b[z[j]]++;bins[b].push_back(i);
            }
        }
        int key=0;
        for(auto& row:bins){
            int len=0;for(int x:row.first)len+=x;
            if(row.second.back()-row.second.front()<len)continue;
            assert(key<256);
            Chain a{key++,len,{}};
            int copies=append(row.second,a,0,0);
            limit=max(limit,copies);
            extra+=(copies-1)*(len-1);
        }
    }
    int append(const vector<int>& pos,Chain &a,int k,int lo){
        int best=k;
        if(k>=2)pool[k].push_back(a);
        for(int x:pos)if(x>=lo){
            assert(k<8);a.x[k]=x;
            best=max(best,append(pos,a,k+1,x+a.len));
        }
        return best;
    }
    bool possible(int m,const int *tags,const int *freq,int *rename){
        groups=0;count=m;
        for(int i=0;i<m;i++)rename[tags[i]]=-1;
        for(int i=m-1;i>=0;i--){
            int x=tags[i];which[i]=-1;
            if(freq[x]==1)continue;
            if(rename[x]==-1){
                rename[x]=groups;chosen[groups]=-1;
                reps[groups++]=freq[x];
                last[rename[x]]=freq[x];
            }
            int h=which[i]=rename[x];
            src[h][index[i]=--last[h]]=i;
        }
        int budget=0;
        for(int h=0;h<groups;h++){
            int f=reps[h],best=0;
            number[h]=0;
            int *x=src[h];
            auto& v=pool[f];assert(v.size()<=256);
            for(int j=0;j<(int)v.size();j++){
                auto& a=v[j];
                if(a.x[0]<x[0] || a.x[f-1]+a.len+m-1-x[f-1]>w)continue;
                int u=1;
                for(;u<f;u++){
                    int delta=a.x[u]-a.x[u-1]-a.len,sep=x[u]-x[u-1]-1;
                    if(delta<sep || (!sep && delta))break;
                }
                if(u==f){
                    option[h][number[h]++]=j;
                    best=max(best,a.len);
                }
            }
            if(!number[h])return false;
            budget+=best*(f-1);
        }
        if(budget<threshold)return false;
        // Project candidates onto one slot at a time. Any candidate lost
        // here is too early given the minimum prefix, or too late for suffix.
        bool changed=true;
        while(changed){
            changed=false;
            for(int dir:{-1,1}){
                int occupied=0;
                for(int y=0;y<m;y++){
                    int i=dir==1?y:m-1-y,h=which[i];
                    if(h<0){occupied++;continue;}
                    int f=reps[h],j=0,best=w+1;
                    while(j<number[h]){
                        auto& a=pool[f][option[h][j]];
                        int p=dir==1?a.x[index[i]]:w-a.x[index[i]]-a.len;
                        if(p<occupied){
                            option[h][j]=option[h][--number[h]];
                            changed=true;
                        }else{best=min(best,p+a.len);j++;}
                    }
                    if(!number[h])return false;
                    occupied=best;
                }
            }
        }
        return place(count-1,w,0);
    }
    bool place(int j,int end,int weight){
        nodes++;
        int i=j;while(i>=0 && which[i]<0)i--;
        if(i<0)return weight>=threshold;
        int h=which[i],f=reps[h],k=index[i];
        if(chosen[h]>=0){
            auto& a=pool[f][chosen[h]];
            int p=a.x[k],gap=end-p-a.len;
            if(gap<j-i || (i==j && j<count-1 && gap))return false;
            return place(i-1,p,weight);
        }
        // Check the entire already-chosen suffix before branching further.
        int maxmass=weight;
        for(int u=0;u<groups;u++)if(chosen[u]<0){
            int best=0;
            for(int q=0;q<number[u];q++){
                auto& a=pool[reps[u]][option[u][q]];
                if(!used[a.key])best=max(best,a.len);
            }
            if(!best)return false;
            maxmass+=best*(reps[u]-1);
        }
        if(maxmass<threshold)return false;
        for(int q=0;q<number[h];q++){
            int c=option[h][q];
            auto& a=pool[f][c];
            int p=a.x[k],gap=end-p-a.len;
            if(used[a.key] || gap<j-i || (i==j && j<count-1 && gap))continue;
            // Each earlier reserved copy must fall between fixed neighbors.
            bool ok=true;
            int upto=p;
            for(int t=i-1;t>=0;t--){
                int u=which[t];
                if(u<0 || (u!=h && chosen[u]<0)){upto--;continue;}
                auto& b=u==h?a:pool[reps[u]][chosen[u]];
                if(b.x[index[t]]+b.len>upto){ok=false;break;}
                upto=b.x[index[t]];
            }
            if(!ok)continue;
            used[a.key]=true;chosen[h]=c;
            bool hit=place(i-1,p,weight+(f-1)*a.len);
            used[a.key]=false;chosen[h]=-1;
            if(hit)return true;
        }
        return false;
    }
};
extern "C" int check_above(int threshold,int w,const unsigned char *z,int nr,int *ends,int *lens,int *tags,long long *stats,int *out){
    Replay r(w,z);r.threshold=threshold;
    int n=ends[nr-1],num=0;
    vector<int> freq(n),rename(n);
    for(int u=0,a=0;u<nr;a=ends[u++])for(int j=a+1;j<=ends[u];j++){
        int mass=0,types=0,copies=0,peak=0;
        for(int i=j-1;i>=max(a,j-w);--i){
            int f=++freq[tags[i]];
            peak=max(peak,f);
            if(f>1){mass+=lens[i];copies++;}
            if(f==2)types++;
            if(f>1 && freq[tags[j-1]]>1 && types>=3 && mass>=12){
                stats[0]++;
                if(peak<=r.limit && copies+r.extra>=threshold){
                    stats[1]++;
                    if(r.possible(j-i,tags+i,freq.data(),rename.data())){
                        if(num<10000){out[2*num]=i;out[2*num+1]=j;}
                        num++;
                    }
                }
            }
        }
        for(int i=max(a,j-w);i<j;i++)freq[tags[i]]=0;
    }
    stats[2]=r.nodes;return num;
}

extern "C" int audit(int w,const unsigned char *z,int nr,int *ends,int *lens,int *tags,long long *stats,int *out){
    return check_above(12,w,z,nr,ends,lens,tags,stats,out);
}
