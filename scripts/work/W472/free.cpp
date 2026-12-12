#include "fast.cpp"
#include <cassert>

// Independent ticket order for the observed-histogram control.
static int ticket(const byte_t *a,int i,const Counts &left,int next,int strength,
                  Random &rng){
    std::vector<int> bag;
    for(int x=0;x<83;x++){
        if(!left[x] || x==next || x==a[i-1]) continue;
        int k=80;
        for(int d=2;d<=6;d++){
            if(x==a[i-d]){
                k=(4-strength)*20+strength*3*(d-1);
                break;
            }
        }
        bag.insert(bag.end(),k*left[x],x);
    }
    return bag.empty()?-1:bag[rng(bag.size())];
}

extern "C" int online(ull seed,const byte_t *orig,const byte_t *mask,
                       int strength,int B,int *out,int *restarts){
    Random rng(seed),check(seed);
    int peak=0;
    for(int t=0;t<B;t++){
        int offset=0;
        for(int p=0;p<9;p++){
            int n=L[p];
            const byte_t *fixed=mask+offset;
            byte_t a[136];
            std::copy(orig+offset,orig+offset+n,a);
            Counts initial{};
            for(int j=0;j<n;j++) if(!fixed[j]) initial[a[j]]++;
            int tries=0;
            while(true){
                if(++tries>100000) return -1;
                Counts left=initial,prev;
                prev.fill(-20);
                int i=0;
                for(;i<n;i++){
                    if(!fixed[i]){
                        int next=i+1<n && fixed[i+1]?a[i+1]:-1;
                        int sum=0;
                        int cumulative[83];
                        for(int x=0;x<83;x++){
                            int d=i-prev[x];
                            if(x!=next && d!=1){
                                int w=d<=6?80-strength*(20-3*(d-1)):80;
                                sum+=w*left[x];
                            }
                            cumulative[x]=sum;
                        }
                        int x=sum?std::upper_bound(cumulative,cumulative+83,int(rng(sum)))-cumulative:-1;
                        if(t<32) assert(ticket(a,i,left,next,strength,check)==x);
                        if(x<0) break;
                        a[i]=x;
                        left[x]--;
                    }
                    prev[a[i]]=i;
                }
                if(i==n) break;
                restarts[p]++;
            }
            peak=std::max(peak,tries);
            assert(legal(a,n,-1));
            Counts inv{};
            int last[83];
            std::fill(last,last+83,-20);
            int weighted=0;
            std::vector<int> lists[83];
            for(int i=0;i<n;i++){
                if(fixed[i]){
                    assert(orig[offset+i]==a[i]);
                    std::fill(last,last+83,-20);
                } else {
                    inv[a[i]]++;
                    int d=i-last[a[i]];
                    if(d<=6) weighted+=7-d;
                    last[a[i]]=i;
                    lists[a[i]].push_back(i);
                }
            }
            assert(inv==initial);
            int alt=0;
            for(auto &v:lists) for(int j=1;j<int(v.size());j++){
                int l=v[j-1],r=v[j];
                if(r-l<=6 && !std::count(fixed+l,fixed+r,1)) alt+=7+l-r;
            }
            assert(alt==weighted);
            out[2*t+(p>=4)]+=weighted;
            offset+=n;
        }
    }
    return peak;
}
