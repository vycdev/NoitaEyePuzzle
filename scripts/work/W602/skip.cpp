#include <algorithm>
#include <array>
#include <vector>
#include <cstdint>
#include <cassert>
using namespace std;
struct Bits{
    uint64_t a[3];
    void add(int i){a[i/64]|=uint64_t(1)<<(i%64);}
    void meet(Bits b){for(int i=0;i<3;i++)a[i]&=b.a[i];}
    int weight()const{return __builtin_popcountll(a[0])+__builtin_popcountll(a[1])+__builtin_popcountll(a[2]);}
    bool has(Bits b)const{return ((a[0]&b.a[0])==b.a[0] && (a[1]&b.a[1])==b.a[1] && (a[2]&b.a[2])==b.a[2]);}
};
struct Occ {int x,l,g;};
struct Solver{
    Bits table[150][150];
    int rank[150],base[84],n,d;
    Occ occ[150];
    int m,g;
    int first[150],link[150],len[150];
    Bits fixed[150];
    bool done[150];
    int lo[150],hi[150];
    int ans[150];
    long long nodes=0;
    Solver(int w,const unsigned char *z):n(w){
        // Consecutive bit layers encode multiplicity within a slice.
        int cnt[83]={};
        for(int i=0;i<n;i++)cnt[z[i]]++;
        base[0]=0;
        for(int x=0;x<83;x++){
            base[x+1]=base[x]+cnt[x];
            for(int j=base[x];j<base[x+1];j++)rank[j]=x;
        }
        for(int a=0;a<=n;a++){
            int num[83]={};Bits b{};
            table[a][a]=b;
            for(int j=a;j<n;j++){
                b.add(base[z[j]]+num[z[j]]++);
                table[a][j+1]=b;
            }
        }
    }
    bool advance(){
        int shift=0;
        for(int i=0;i<m;i++){
            Occ t=occ[i];
            lo[i]=shift;
            if(done[t.g]){
                int start=t.x+shift;
                while(shift<=d && !table[start][t.x+t.l+shift].has(fixed[t.g]))++shift;
                if(shift>d)return false;
            }
            ans[i]=shift;
        }
        shift=d;
        for(int i=m-1;i>=0;i--){
            Occ t=occ[i];
            hi[i]=shift;
            if(done[t.g]){
                int end=t.x+t.l+shift;
                while(shift>=lo[i] && !table[t.x+shift][end].has(fixed[t.g]))--shift;
                if(shift<lo[i])return false;
            }
        }
        return true;
    }
    Bits common(int h,int* low,int* high){
        Bits b{~0ULL,~0ULL,~0ULL};
        for(int i=first[h];i>=0;i=link[i]){
            Occ t=occ[i];
            b.meet(table[t.x+low[i]][t.x+t.l+high[i]]);
        }
        return b;
    }
    bool choose(int h,int *candidates,int size,int pos,int take,Bits bag){
        if(!take){fixed[h]=bag;return recurse();}
        for(int i=pos;i<=size-take;i++){
            Bits b=bag;b.add(candidates[i]);
            if(choose(h,candidates,size,i+1,take-1,b))return true;
            while(i+1<size && rank[candidates[i+1]]==rank[candidates[i]])i++;
        }
        return false;
    }
    // Bound a slice by the earliest end and latest start that still
    // support l shared signs, holding all other occurrence envelopes wide.
    bool tighten(int *left,int *right){
        for(int pass=0;pass<6;pass++){
            bool changed=false;
            for(int i=0;i<m;i++){
                int h=occ[i].g;
                int low=left[i],high=right[i];
                if(low>high || common(h,left,right).weight()<len[h])return false;
                if(i==m-1)continue;
                int old=high;
                while(low<high){
                    int j=(low+high)/2;
                    right[i]=j;
                    if(common(h,left,right).weight()>=len[h])high=j;
                    else low=j+1;
                }
                right[i]=old;
                if(low>left[i+1]){left[i+1]=low;changed=true;}
            }
            for(int i=m-1;i>=0;i--){
                int h=occ[i].g;
                int low=left[i],high=right[i];
                if(low>high || common(h,left,right).weight()<len[h])return false;
                if(!i)continue;
                int old=low;
                while(low<high){
                    int j=(low+high+1)/2;
                    left[i]=j;
                    if(common(h,left,right).weight()>=len[h])low=j;
                    else high=j-1;
                }
                left[i]=old;
                if(high<right[i-1]){right[i-1]=high;changed=true;}
            }
            if(!changed)break;
        }
        return true;
    }
    bool recurse(){
        ++nodes;
        if(!advance() || !tighten(lo,hi))return false;
        int h=-1,best=999;
        Bits options{};
        for(int j=0;j<g;j++)if(!done[j]){
            auto b=common(j,lo,hi);
            int left=b.weight()-len[j];
            if(left<0)return false;
            if(left<best){best=left;h=j;options=b;}
        }
        if(h<0)return true;
        int a[150],s=0;
        for(int k=0;k<3;k++){
            uint64_t v=options.a[k];
            while(v){a[s++]=64*k+__builtin_ctzll(v);v&=v-1;}
        }
        done[h]=true;
        if(choose(h,a,s,0,len[h],{}))return true;
        done[h]=false;
        return false;
    }
    // Independent alternative: split only the cumulative delete counts between
    // repeated occurrences. No bag selection.
    bool split(int *a,int *b){
        int left[150],right[150];
        copy(a,a+m,left);copy(b,b+m,right);
        if(!tighten(left,right))return false;
        ++nodes;
        int mid=-1,gap=0;
        for(int h=0;h<g;h++)if(common(h,left,right).weight()<len[h])return false;
        for(int i=0;i<m-1;i++){
            int w=right[i]-left[i+1];
            if(w>gap){gap=w;mid=i;}
        }
        if(mid<0){
            for(int i=0;i<m;i++)ans[i]=right[i];
            return true;
        }
        int cut=(left[mid+1]+right[mid])/2;
        int tmp[150];
        copy(right,right+m,tmp);
        for(int j=0;j<=mid;j++)tmp[j]=min(tmp[j],cut);
        if(split(left,tmp))return true;
        copy(left,left+m,tmp);
        for(int j=mid+1;j<m;j++)tmp[j]=max(tmp[j],cut+1);
        return split(tmp,right);
    }
    bool test(int count,int *data,int drop,int method){
        d=drop;m=count;g=0;
        for(int i=0;i<m;i++) {
            int x=data[3*i],l=data[3*i+1],h=data[3*i+2];
            if(h==g){first[g]=-1;len[g]=l;done[g]=false;g++;}
            assert(h<g && len[h]==l && x+l+d<=n);
            occ[i]={x,l,h};
            link[i]=first[h];first[h]=i;
            lo[i]=0;hi[i]=d;
        }
        return method?split(lo,hi):recurse();
    }
};
static Solver *solver=nullptr;
extern "C" void setup(int w,const unsigned char *z){
    assert(w<150);delete solver;
    solver=new Solver(w,z);
}
extern "C" int batch(int count,int *data,int d,int method,int *answer,long long *stats){
    solver->nodes=0;
    for(int q=0;q<count;q++){
        int m=*data++;
        if(solver->test(m,data,d,method)){
            copy(solver->ans,solver->ans+m,answer);
            *stats=solver->nodes;
            return q;
        }
        data+=3*m;
    }
    *stats=solver->nodes;
    return -1;
}

// Enumerate windows afresh for a requested exact retained width. Two directions
// produce the same order of (left,right) within each runo after sorting.
extern "C" int windows(int nr,int *ends,int *sizes,int *ids,int width,int method,
                       int *out,int *coord,int *used){
    int n=ends[nr-1];
    vector<int> counts(n),group(n);
    int q=0,k=0;
    for(int r=0,lo=0;r<nr;lo=ends[r++]){
        int hi=ends[r];
        auto put=[&](int i,int j){
            int types=0,mass=0,m=0;
            for(int t=i;t<j;t++){
                int c=++counts[ids[t]];
                if(c>=2)mass+=sizes[t];
                if(c==2)types++;
            }
            if(types>=3 && mass>=12){
                coord[2*q]=i;coord[2*q+1]=j;q++;
                int start=k++,g=0,x=0;
                for(int t=i;t<j;t++)group[ids[t]]=-1;
                for(int t=i;t<j;t++){
                    int h=ids[t];
                    if(counts[h]>=2){
                        if(group[h]<0)group[h]=g++;
                        m++;
                        out[k++]=x;out[k++]=sizes[t];out[k++]=group[h];
                    }
                    x+=sizes[t];
                }
                out[start]=m;
            }
            for(int t=i;t<j;t++)counts[ids[t]]=0;
        };
        if(!method){
            int i=lo,x=0;
            for(int j=lo;j<hi;j++){
                x+=sizes[j];
                while(x>width)x-=sizes[i++];
                if(x==width)put(i,j+1);
            }
        }else{
            for(int i=lo;i<hi;i++){
                int x=0,j=i;
                while(x<width && j<hi)x+=sizes[j++];
                if(x==width)put(i,j);
            }
        }
    }
    *used=k;
    return q;
}
