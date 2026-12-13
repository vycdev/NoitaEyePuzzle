#include <cassert>
#include <algorithm>
#include <vector>
#include <cstdint>
using B=unsigned char;
using Mask=__uint128_t;
inline Mask one(int k){return Mask(1)<<k;}

struct Problem {
    int m,mod;
    const B *y;
    std::vector<int> starts;
    Mask masks[160][160];
    int block[160],num;
    int fixed[128];
    int code[83];
    bool dfs(int i,Mask signs,Mask letters){
        if(i==num)return true;
        int p=block[i],q=block[i+1]-1,a=(q-p)%mod;
        for(int post=0;post<2;++post){
            int pos=post?q:p;
            int left=std::max(0,p+1-post),right=std::min(m,q+1-post);
            Mask add=left<right?masks[left][right]:0;
            if(signs&add)continue;
            if(pos<0 || pos>=m){
                if(dfs(i+1,signs,letters|add))return true;
                continue;
            }
            int v=y[pos];
            if((letters|add)&one(v))continue;
            int old=fixed[a],prior=code[v];
            if((old>=0 && old!=v)||(prior>=0 && prior!=a))continue;
            fixed[a]=v;code[v]=a;
            bool ok=dfs(i+1,signs|one(v),letters|add);
            fixed[a]=old;code[v]=prior;
            if(ok)return true;
        }
        return false;
    }
    bool implication(){
        // All interior cells are letters. A literal gives two endpoints:
        // one sign and one letter, either possibly outside the crop.
        int tag[128],letter[128],value[128];
        Mask interior=0;
        for(int i=0;i<num;++i){
            int p=block[i],q=block[i+1]-1;
            for(int j=std::max(0,p+1);j<std::min(q,m);++j)interior|=one(y[j]);
            tag[2*i]=letter[2*i+1]=p<0?-1:y[p];
            tag[2*i+1]=letter[2*i]=q>=m?-1:y[q];
            value[2*i]=value[2*i+1]=(q-p)%mod;
        }
        int n=num*2;
        Mask edge[128]={};
        for(int i=0;i<n;++i){
            int v=tag[i];
            if(v>=0 && (letter[i]==v || (interior&one(v)))){
                edge[i]|=one(i^1);
                if((i&1) && (edge[i-1]&one(i)))return false;
                continue;
            }
            for(int j=0;j<(i&~1);++j){
                int w=tag[j];
                if((v>=0 && v==letter[j]) || (w>=0 && w==letter[i]) ||
                   (v>=0 && w>=0 && (v==w)!=(value[i]==value[j]))){
                    edge[i]|=one(j^1);
                    edge[j]|=one(i^1);
                }
            }
        }
        for(int j=0;j<n;++j){
            Mask mask=one(j);
            for(int i=0;i<n;++i)if(edge[i]&mask)edge[i]|=edge[j];
        }
        for(int i=0;i<n;i+=2)if((edge[i]&one(i+1)) && (edge[i+1]&one(i)))return false;
        return true;
    }
    void run(const B *sizes,int n,B *out,bool full=true){
        for(int i=0;i<m;++i){
            masks[i][i]=0;
            for(int j=i;j<m;++j)masks[i][j+1]=masks[i][j]|one(y[j]);
        }
        std::fill_n(fixed,128,-1);
        std::fill_n(code,83,-1);
        starts.push_back(0);
        for(int i=0;i<n;++i)starts.push_back(starts.back()+sizes[i]+1);
        int h=0;
        for(int s=0;s+m<=starts.back();++s){
            while(starts[h+1]<=s)++h;
            num=0;
            do{
                block[num]=starts[h+num]-s;
                ++num;
            }while(starts[h+num]<s+m);
            block[num]=starts[h+num]-s;
            assert(num<=64);
            bool pass=dfs(0,0,0);
            if(full || pass)assert(pass==implication());
            out[s]=pass;
        }
    }
};
extern "C" void switching(const B *sizes,int n,const B *y,int m,int mod,B *out){
    Problem p;
    p.y=y;p.m=m;p.mod=mod;
    p.run(sizes,n,out);
}

extern "C" void switched_control(const B *sizes,int n,const B *y,int m,int mod,B *out){
    Problem p;
    p.y=y;p.m=m;p.mod=mod;
    p.run(sizes,n,out,false);
}
