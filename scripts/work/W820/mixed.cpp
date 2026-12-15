// Use W732's low-level quarter masks, state advance and two different
// bit counters. The W732 per-panel refinement and parser are NOT called.
#define REORDER
#define main unused_orbit_main
#include "../W732/orbit.cpp"
#undef main
#include <map>

struct Job {
    Schedule sets;
    string name;
    U passes=0,unresolved=0;
    int lower=100;
};

struct Mixed:Scan {
    int bound,maxm;
    vector<Job> columns;
    void load(){
        int jobs;
        cin>>p>>g>>anchor>>limit>>n>>bound>>maxm>>jobs;
        assert(1<n && n<=82 && bound<n && maxm<=n && limit<p);
        inv=power(g,p-2,p);
        assert(U(g)*inv%p==1);
        columns.resize(jobs);
        for(auto& col:columns){
            cin>>col.name;
            col.sets.resize(n);
            for(auto& rank:col.sets){
                int k;cin>>k;
                rank=read_rows(k);
                for(auto& ts:rank){
                    assert(ts.size()>=2);
                    for(int t:ts)length=max(length,t+1);
                }
            }
        }
        assert(length<=1024);
        states.resize(page+length+2*width);
    }
    // A uses endpoints; B intersects explicit integer sets per visit.
    bool ends(const Rows& data,int i,int m)const{
        for(auto &ts:data){
            int x=p,y=0;
            for(int t:ts){x=min(x,states[i+t]);y=max(y,states[i+t]);}
            if(max(bin(x,m,p,0),bin(x,m,p,1))<min(bin(y,m,p,0),bin(y,m,p,1)))return false;
        }
        return true;
    }
    bool visits(const Rows& data,int i,int m)const{
        for(auto &ts:data){
            Set common=~Set(0);
            for(int t:ts){
                U s=states[i+length-1-t];
                int x=m*s/p,y=(2*(m-1)*s+p)/(2*U(p));
                common&=one(x)|one(y);
                if(!common)return false;
            }
        }
        return true;
    }
    int seats(const Schedule& ranks,int i,int expected)const{
        int freq[83]{},k=0,forced=0;
        for(auto &data:ranks){
            bool single=false;
            int upper=maxm;
            for(auto &ts:data){
                int lo=p,hi=0;
                for(int t:ts){
                    int s=states[i+(rev?length-1-t:t)];
                    lo=min(lo,s);hi=max(hi,s);
                }
                if(rev){
                    single |= bin(lo,2,p,1)!=bin(hi,2,p,1) && bin(lo,3,p,1)!=bin(hi,3,p,1);
                }else{
                    single |= (2*U(lo)<U(p) && 2*U(hi)>U(p)) && (4*U(lo)<U(p) || 4*U(hi)>3*U(p));
                    // Two endpoint arguments may each move by at most 1/2.
                    // A common floor then requires m*(hi-lo) < 2p.
                    if(hi>lo)upper=int(min(U(upper),(2*U(p)-1)/(hi-lo)));
                }
            }
            if(single) {forced++;upper=1;}
            while(upper>1 && !(rev?visits(data,i,upper):ends(data,i,upper)))--upper;
            ++freq[upper];
        }
        assert(expected==forced);
        if(!rev){
            int free=0;
            for(int j=1;j<=maxm;j++)for(int x=0;x<freq[j];x++){
                if(!free){++k;free=j;}
                --free;
            }
        }else{
            int suffix[83]{},done=0;
            for(int j=maxm;j>=1;j--)for(int x=0;x<freq[j];x++){
                ++done;
                int best=n;
                for(int z=1;z<=min(j,done);z++)best=min(best,suffix[done-z]+1);
                suffix[done]=best;
            }
            k=suffix[n];
        }
        return k;
    }
    inline void select(Job& job, const Slice& z,int base,int valid){
        Bits below{};
        for(int k=0;k<levels;k++){
            if((bound>>k)&1)below|=~z.b[k];
            else below&=~z.b[k];
        }
        for(int w=0;w<W;w++)for(U bits=below[w];bits;bits&=bits-1){
            int b=__builtin_ctzll(bits);
            int i=w*64+b;
            if(i>=valid)continue;
            int f=0;
            for(int k=0;k<levels;k++)f+=((z.b[k][w]>>b)&1)<<k;
            assert(f<bound);
            ++job.passes;
            int charge=seats(job.sets,base+i,f);
            job.lower=min(job.lower,charge);
            job.unresolved+=charge<=bound;
        }
    }
    int sweep(){
        U seed=anchor, total=0, ss=0, blocks=0;
        int offset=rev?length-1:0;
        U pad=power(g,offset,p);
        vector<Direct> d(length);
        vector<Reverse> r(length);
        vector<U> a(states.size()/64), b(a.size()), c(a.size());
        for(int done=0;done<limit;done+=min(page,limit-done)){
            int m=min(page,limit-done);
            U s=anchor*pad%p;
            for(int h=0;h<int(a.size());h++){
                U x=0,y=0,z=0;
                for(int j=0;j<64;j++){
                    states[64*h+j]=int(s);
                    if(rev){
                        U h2=(s+p/2)/p, u=(2*s+p/2)/p;
                        x|=(1-h2)<<j;y|=U(u==0)<<j;z|=U(u==2)<<j;
                    }else{
                        x|=U(2*s>U(p))<<j;
                        y|=U(4*min(s,p-s)<U(p))<<j;
                    }
                    s=advance(s);
                }
                a[h]=x;b[h]=y;c[h]=z;
            }
            assert(U(states[offset])==anchor);
            for(int i=offset;i<offset+m;i++){ total+=states[i];ss+=U(states[i])*states[i]; }
            anchor=states[offset+m];
            assert(anchor==U(states[offset])*power(rev?inv:g,m,p)%p);
            for(int base=0;base<m;base+=width){
                for(int t=0;t<length;t++){
                    int j=base+(rev?offset-t:t);
                    if(rev)r[t]={align_bits(a.data(),j),align_bits(b.data(),j),align_bits(c.data(),j)};
                    else d[t]={align_bits(a.data(),j),align_bits(b.data(),j)};
                }
                for(auto &job:columns){
                    auto z=rev?reverse_count(job.sets,r.data()):forward_count(job.sets,d.data());
                    select(job,z,base,min(width,m-base));
                }
            }
            ++blocks;
        }
        if(limit==p-1)assert(seed==anchor);
        cout<<limit<<' '<<total<<' '<<ss<<' '<<blocks<<' '<<double(clock())/CLOCKS_PER_SEC<<'\n';
        for(const auto& job:columns)
            cout<<job.name<<' '<<job.passes<<' '<<job.lower<<' '<<job.unresolved<<'\n';
        return 0;
    }
};

int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==2);
    Mixed m;
    m.rev=string(argv[1])=="reverse";
    m.load();
    return m.sweep();
}
