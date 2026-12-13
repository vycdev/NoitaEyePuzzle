#include <array>
#include <bitset>
#include <vector>
#include <string>
#include <algorithm>
#include <cassert>
#include <cstdint>
using namespace std;
using Mask=bitset<136>;
using Table=array<array<Mask,136>,21>;
using Count=uint64_t;
struct Record {
    Count total,full,maxlen;
};
static_assert(sizeof(Record)==24);

static void forward_scan(int n,int *len,int *tag,int w,const string& z, Record *out){
    // M[l][gap] marks viable left positions of an equal pair.
    Table M{};
    for(int l=1;l<=20;l++){
        vector<string> words;
        for(int j=0;j+l<=w;j++){
            auto s=z.substr(j,l);
            sort(s.begin(),s.end());
            for(int i=0;i+l<=j;i++)if(words[i]==s)M[l][j-i].set(i);
            words.push_back(s);
        }
    }
    Mask valid[136];
    for(int l=w;l>=1;l--){valid[l]=l==w ? Mask() : valid[l+1];valid[l].set(w-l);}
    for(int a=0;a<n;a++){
        int offsets[136],size=0,k=0,r=0;
        Mask weak=valid[1],strict=weak;
        int previous[21]={},next[136];
        for(int b=a;b<n && size+len[b]<=w;b++){
            int l=len[b],copies=0;
            offsets[b-a]=size;
            for(int v=previous[l];v;v=next[v-1]){
                int j=v-1;
                Mask m=M[l][size-offsets[j]]>>offsets[j];
                if(tag[a+j]==tag[b]){
                    if(!copies++){
                        weak&=m;
                        strict&=m;
                    }
                    if(weak.none())break;
                }else strict&=~m;
            }
            next[b-a]=previous[l];previous[l]=b-a+1;
            k+=copies==1;
            if(copies)r+=l;
            size+=l;
            weak&=valid[size];
            if(weak.none())break;
            strict&=valid[size];
            for(int i=0;i<2;i++){
                auto& row=out[(i*136+k)*136+r];
                auto cnt=(i?weak:strict).count();
                row.total+=cnt;
                if(size==w)row.full+=cnt;
                if(cnt)row.maxlen=max(row.maxlen,(Count)size);
            }
        }
    }
}

static void backward(int n,int *len,int *tag,int w,const string& z, Record *out){
    // Work in distance from the right edge. Precompute conflicts by
    // sliding the endpoints of equal-length intervals in lockstep.
    Table matches{};
    for(int d=1;d<w;d++)for(int j=w;j>d;j--){
        int diff[83]={};
        for(int l=1;l<=min({20,d,j-d});l++){
            ++diff[(int)z[j-l]];
            --diff[(int)z[j-d-l]];
            if(all_of(diff,diff+83,[](int x){return !x;}))matches[l][d].set(w-j);
        }
    }
    vector<int> x(n+1),next(n,n);int last[21];fill(last,last+21,-1);
    for(int i=0;i<n;i++){
        x[i+1]=x[i]+len[i];
        if(last[len[i]]>=0)next[last[len[i]]]=i;last[len[i]]=i;
    }
    Mask universe;universe.set();
    for(int b=1;b<=n;b++){
        Mask fail,extra;
        int weight=0,distinct=0;
        for(int a=b-1;a>=0 && x[b]-x[a]<=w;a--){
            int size=x[b]-x[a],l=len[a],multiplicity=0;
            for(int t=next[a];t<b;t=next[t]){
                Mask eq=matches[l][x[t]-x[a]]>>(x[b]-x[t+1]);
                if(tag[t]==tag[a]){
                    fail|=~eq;
                    multiplicity++;
                }else extra|=eq;
            }
            if(multiplicity)weight+=l;
            if(multiplicity==1)distinct++;
            Mask fits=universe>>(135-w+size);
            auto remain=fits&~fail;
            if(remain.none())break;
            for(int i=1;i>=0;i--){
                if(!i)remain&=~extra;
                if(remain.none())break;
                auto& row=out[(i*136+distinct)*136+weight];
                row.total+=remain.count();
                row.full+=size==w;
                if(static_cast<Count>(size)>row.maxlen)row.maxlen=size;
            }
        }
    }
}
extern "C" void trim(int nr,int *ends,int *len,int *tag,int w,const char *z,Record *out,int reverse){
    int a=0;
    for(int r=0;r<nr;r++){
        (reverse?backward:forward_scan)(ends[r]-a,len+a,tag+a,w,string(z,w),out);
        a=ends[r];
    }
}
