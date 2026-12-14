// One independent symmetric parameter on the last row only.
// Input labels of the test contain the possible numbers of calls up to its start.
#define W750_EMBED
#include "segment.cpp"
#include "chronology.cpp"
struct Spec { int pol,f,start,peak=0; bool hit=false; };
int main(){
    clock_t start=clock();
    std::vector<Spec> rules;
    int pol,f,g;
    while(scanf("%d%d%d",&pol,&f,&g)==3) rules.push_back({pol,f,g});
    constexpr int n=24000;
    Scan direct(n);
    Solver inverse(n);
    // Exact probe on each side and at every crossing.
    std::vector<Ratio> cuts={{0,1},{1,1}},probes;
    for(L x:direct.stream){
        L q=82*x;
        if((q+p/2)/p==83*x/p) continue;
        L a=std::abs(p-2*(q%p)),d=std::abs(2*x-p);
        assert(a<d);
        cuts.push_back({a,d});
    }
    std::sort(cuts.begin(),cuts.end());
    cuts.erase(std::unique(cuts.begin(),cuts.end()),cuts.end());
    for(size_t i=0;i<cuts.size();i++){
        auto r=cuts[i];
        if(i) probes.push_back({r.u+cuts[i-1].u,r.v+cuts[i-1].v});
        probes.push_back(r);
    }
    for(auto a:probes){
        direct.build(a.u,a.v);
        inverse.labels=direct.seq;
        inverse.build();
        for(auto& c:rules){
            if(c.hit)continue;
            Range ends={c.start,c.start+1};
            int depth=0;
            for(int j=29;j>=0;--j){
                Range next{0,0};
                auto join=[&](Range res){
                    if(!res.ok())return;
                    if(next.ok()){
                        assert(res.u<=next.v);
                        next.v=res.v;
                    }else next=res;
                };
                if(!c.pol){
                    // Try the two possible terminal ranks for the chosen policy.
                    for(int rank:{1+c.f,c.f}){
                        auto date=[&](int t){
                            auto v=inverse.dates[t];
                            return std::array<int,3>{v.first,v.second,v.third}[rank];
                        };
                        auto lower=[&](int target){
                            int u=0,v=n;
                            assert(direct.tab[n].pos[rank]>=target);
                            while(v-u>1){
                                int mid=(u+v)/2;
                                if(direct.tab[mid].pos[rank]<target) u=mid; else v=mid;
                            }
                            return v;
                        };
                        int left=date(ends.u),stop=date(ends.v);
                        assert(left==lower(ends.u) && stop==lower(ends.v));
                        join({left,stop});
                    }
                } else {
                    int h=c.pol==1?0:c.pol==2?82:c.pol==3?j:82-j;
                    join(inverse.step(ends,c.f,h));
                }
                if(!next.ok())break;
                ++depth;
                ends=next;
            }
            c.peak=std::max(c.peak,depth);
            if(c.pol){
                int first=direct.lower(c.start,c.pol,30,c.f);
                int last=direct.lower(c.start+1,c.pol,30,c.f);
                assert((first<last)==(depth==30));
                if(first<last) assert(first==ends.u && last==ends.v);
            }
            if(depth==30){
                c.hit=true;
                printf("hit %d %d %d %lld %lld %d %d\n",c.pol,c.f,c.start,
                       (long long)a.u,(long long)a.v,ends.u,ends.v);
            }
        }
        assert(double(clock()-start)/CLOCKS_PER_SEC<1500);
    }
    for(auto c:rules) printf("peak %d %d %d %d\n",c.pol,c.f,c.start,c.peak);
    printf("stats %zu %d %.5f\n",probes.size(),inverse.peak,double(clock()-start)/CLOCKS_PER_SEC);
}
