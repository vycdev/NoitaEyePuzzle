#include <algorithm>
#include <array>
#include <vector>
#include <cassert>
#include <cstdint>
using namespace std;
using Count=long long;
struct Bits{
    uint64_t x[3];
    int size()const{return __builtin_popcountll(x[0])+__builtin_popcountll(x[1])+__builtin_popcountll(x[2]);}
    Bits meet(const Bits &b)const{return {x[0]&b.x[0],x[1]&b.x[1],x[2]&b.x[2]};}
};
struct Event{
    int end,l,pos,first,group,number;
};
static void record(Count *out,int sc,int active,int i,int j,int x,int y,bool full){
    if(active<3)return;
    for(int k=0;k<=int(full);k++,out+=7){
        if(sc>out[0]){
            out[0]=sc;out[1]=active;out[2]=i;out[3]=j;out[4]=x;out[5]=y;
        }
        out[6]+=(sc>=12);
    }
}
extern "C" void partial(int n,const unsigned char *z,int nr,int *ends,int *lens,int *tags,Count *out){
    // Consecutive bits per sign, one per available copy.
    Bits bag[136][21];
    int base[83]={},counts[83]={};
    for(int j=0;j<n;j++)counts[z[j]]++;
    for(int s=1;s<83;s++)base[s]=base[s-1]+counts[s-1];
    for(int j=0;j<n;j++){
        Bits now{};int seen[83]={};
        for(int l=1;l<=20 && j+l<=n;l++){
            int v=z[j+l-1],u=base[v]+seen[v]++;
            now.x[u/64]|=uint64_t(1)<<(u%64);
            bag[j][l]=now;
        }
    }
    int total=ends[nr-1];
    vector<int> first(total,-1),times(total),group(total);
    Event events[136];
    Bits common[68];
    int oldsize[68];
    for(int r=0,lo=0;r<nr;lo=ends[r++]){
        for(int i=lo;i<ends[r];i++){
            int len=0,ng=0,ne=0,j=i;
            bool full=false;
            for(;j<ends[r] && len+lens[j]<=n;j++){
                int h=tags[j],l=lens[j];
                if(first[h]<0){first[h]=len;times[h]=0;}
                else{
                    if(!times[h])group[h]=ng++;
                    events[ne++]={len+l,l,len,first[h],group[h],++times[h]};
                }
                len+=l;
            }
            full=len==n;
            for(int t=i;t<j;t++)first[tags[t]]=-1;
            if(ng<3)continue;
            // Each event covers all following singleton ends up to the
            // next event. Just its first end is needed for the maximum.
            for(int x=0;x+events[2].end<=n;x++){
                int active=0,score=0,missing=0;
                for(int u=0;u<ne;u++){
                    auto e=events[u];int h=e.group;
                    if(x+e.end>n)break;
                    Bits a;
                    if(e.number==1)a=bag[x+e.first][e.l];
                    else{
                        a=common[h];
                        score-=(e.number-1)*oldsize[h];
                        active-=oldsize[h]>0;
                    }
                    common[h]=a.meet(bag[x+e.pos][e.l]);
                    int size=oldsize[h]=common[h].size();
                    score+=size*e.number;
                    missing=max(missing,e.l-size);
                    active+=size>0;
                    if(active>=3){
                        int end=i;
                        // End coordinate is in letters. Reconstruct the
                        // exclusive word index only for record changes.
                        if(score>out[0]){
                            int t=0;
                            while(t<e.end)t+=lens[end++];
                        }
                        record(out,score,active,i,end,x,x+e.end,false);
                    }
                }
                if(!x && full){
                    record(out+7,score,active,i,j,0,n,false);
                    int mass=0;for(int u=0;u<ne;u++)mass+=events[u].l;
                    if(mass>=12){
                        out[14]++;
                        if(missing<=1){
                            if(!out[15]){out[16]=i;out[17]=j;}
                            out[15]++;
                        }
                    }
                }
            }
        }
    }
}

// Independently sweep right to left. Prefix links find the next copy of
// each type. Layers are indexed by actual positions of a sign in z.
extern "C" void backward(int n,const unsigned char *z,int nr,int *ends,int *lens,int *tags,Count *out){
    Bits bags[136][21];
    vector<int> positions[83];
    for(int i=0;i<n;i++)positions[z[i]].push_back(i);
    for(int end=n;end>=1;--end){
        Bits a{};int used[83]={};
        for(int l=1;l<=min(end,20);l++){
            int s=z[end-l],p=positions[s][used[s]++];
            a.x[p/64]|=uint64_t(1)<<(p%64);
            bags[end][l]=a;
        }
    }
    int total=ends[nr-1];
    vector<int> next(total,total),last(total,total),x(total+1);
    for(int i=total-1;i>=0;i--){
        next[i]=last[tags[i]];
        last[tags[i]]=i;
    }
    for(int i=0;i<total;i++)x[i+1]=x[i]+lens[i];
    for(int r=0,lo=0;r<nr;lo=ends[r++]){
        for(int j=lo+1;j<=ends[r];j++){
            int cuts[136],link[136],times[136],ne=0,ng=0;
            int a=j;
            while(a>lo && x[j]-x[a-1]<=n){
                --a;
                if(next[a]>=j)continue;
                int t=j-next[a];
                link[j-a]=ne;
                if(next[next[a]]>=j){ng++;times[ne]=1;}
                else times[ne]=1+times[link[t]];
                cuts[ne++]=a;
            }
            if(ng<3)continue;
            for(int end=n;end>=x[j]-x[cuts[2]];end--){
                int value=0,active=0,worst=0,mass=0;
                Bits memo[136];
                for(int u=0;u<ne;u++){
                    int i=cuts[u],len=x[j]-x[i],l=lens[i];
                    if(len>end)break;
                    Bits suffix;
                    if(times[u]==1)suffix=bags[end-x[j]+x[next[i]+1]][l];
                    else{
                        suffix=memo[link[j-next[i]]];
                        value-=(times[u]-1)*suffix.size();
                        active-=suffix.size()>0;
                    }
                    auto b=memo[u]=suffix.meet(bags[end-x[j]+x[i+1]][l]);
                    int k=b.size();
                    mass+=l;value+=times[u]*k;active+=k!=0;
                    worst=max(worst,l-k);
                    if(active>=3 && value>out[0]){
                        out[0]=value;out[1]=active;out[2]=i;out[3]=j;out[4]=end-len;out[5]=end;
                    }
                }
                if(end==n && x[j]-x[a]==n){
                    if(active>=3 && value>out[7]){
                        out[7]=value;out[8]=active;out[9]=a;out[10]=j;out[11]=0;out[12]=n;
                    }
                    if(mass>=12){out[14]++;out[15]+=worst<=1;}
                }
            }
        }
    }
}
