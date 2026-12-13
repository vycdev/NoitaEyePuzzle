// Vectorized full rescan. Count later matching partners per position.
// A group's earliest copy of its most frequent letter attains maxfreq-1.
#define W610_DISTANCE_LIBRARY
#include "distance.cpp"
#include <cstring>
#include <arm_neon.h>
using B=uint8x16_t;
using Bytes=vector<uint8_t>;
struct Target {
    Groups g;
    int n,base=0;
    explicit Target(const Query& q):g(groups(q.y)),n(q.y.size()){
        for(auto &a:g)base+=int(a.size())-1;
    }
    template<int K> static inline B saved(const uint8_t* s,const int* a){
        B best=vdupq_n_u8(0);
        #pragma clang loop unroll(full)
        for(int i=0;i<K-1;++i){
            B same=vdupq_n_u8(0);
            B u=vld1q_u8(s+a[i]);
            #pragma clang loop unroll(full)
            for(int j=i+1;j<K;++j)
                same=vsubq_u8(same,vceqq_u8(u,vld1q_u8(s+a[j])));
            best=vmaxq_u8(best,same);
        }
        return best;
    }
    int scan(const Bytes& x,int nsrc){
        const int end=nsrc-n+1;
        vector<B> sum((end+15)/16,vdupq_n_u8(base));
        for(auto &a:g){
            auto apply=[&](auto k){
                for(int j=0;j<int(sum.size());++j)
                    sum[j]=vsubq_u8(sum[j],saved<decltype(k)::value>(&x[j*16],a.data()));
            };
            switch(a.size()){
                case 2:apply(integral_constant<int,2>{});break;
                case 3:apply(integral_constant<int,3>{});break;
                case 4:apply(integral_constant<int,4>{});break;
                case 5:apply(integral_constant<int,5>{});break;
                case 6:apply(integral_constant<int,6>{});break;
                default:assert(false);
            }
        }
        auto bytes=reinterpret_cast<unsigned char*>(sum.data());
        for(int pos:{0,end/2,end-1}){
            int check=0;
            for(auto& a:g){
                int f[32]={},top=0;
                for(int i:a)top=max(top,++f[x[pos+i]]);
                check+=a.size()-top;
            }
            assert(check==bytes[pos]);
        }
        return *min_element(bytes,bytes+end);
    }
};
int main(){
    auto start=chrono::steady_clock::now();
    ifstream packets(root+"packets"),books(root+"books");
    vector<Target> targets;
    for(int p=0;p<900;++p){string s; packets>>s;targets.emplace_back(Query(p,s));}
    ofstream out("results/work/W610/calibrate.tsv");
    out<<"line\tN\tlang\td\tE1\tW1\tE2\tW2\tE3\tW3\tE4\tW4\tE5\ttotal\n";
    for(int trial=0;trial<100;++trial){
        int count=trial?9:900;
        for(int h=0;h<2;++h){
            vector<V> minima(7,V(count,999));
            for(int r=0;r<50;++r){
                Book b=readrun(trial?cin:books);
                for(int d=0;d<7;++d){
                    Text t(b,d);
                    Bytes x(t.v[2].begin(),t.v[2].end());
                    int n=x.size();
                    x.resize(n+16);
                    for(int p=0;p<count;++p)
                        minima[d][p]=min(minima[d][p],targets[p].scan(x,n));
                }
            }
            for(int p=0;p<count;p+=9)for(int d=0;d<7;++d){
                out<<trial<<'\t'<<p/9<<'\t'<<h<<'\t'<<d;
                int total=0;
                for(int j=0;j<9;++j){
                    int v=minima[d][p+j];
                    out<<'\t'<<v;total+=v;
                }
                out<<'\t'<<total<<'\n';
            }
        }
        out.flush();
        if(trial%10==0||trial==99)
            cerr<<"calibration "<<trial<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"s\n";
    }
}
