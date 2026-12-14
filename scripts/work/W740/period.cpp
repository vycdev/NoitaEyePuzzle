#include "span.hpp"

namespace span {
Bits sums(Bits x,Bits y,bool alt){
    if(alt){
        Bits u=0;
        for(int a=0;a<82;++a)if(x&bit(a))
            for(int b=0;b<82;++b)if(y&bit(b))u|=bit((a+b)%82);
        return u;
    }
    Bits u=0;
    for(;x;x&=x-1)u|=shift(y,low(x),82);
    return u;
}

// Lower bound with consistent tail classes, ignoring phase-offset closure.
// Fix a starting class at panel zero, then minimize the remaining gaps.
struct Remaining {
    const Orders &w;
    const Counts &size;
    int start;
    std::vector<std::vector<int>> d;
    Remaining(const Orders &w,const Counts &size,int start):w(w),size(size),start(start),d(512*9){}
    int mincost(int i,int p,int todo){
        if(!todo)return w[i][0][p][start];
        auto &v=d[todo*9+i];
        if(v.empty())v.assign(size[i],-1);
        int &val=v[p];
        if(val!=-1)return val;
        val=INF;
        for(int j=1;j<9;++j)if(todo>>j&1)for(int q=0;q<size[j];++q)
            val=std::min(val,w[i][j][p][q]+mincost(j,q,todo^(1<<j)));
        return val;
    }
};

int minimum(const Orders &w,const Counts &size,bool alt){
    int best=INF;
    if(!alt){
        for(int p=0;p<size[0];++p)best=std::min(best,Remaining(w,size,p).mincost(0,p,510));
        return best;
    }
    // Independent optimization. For every directed cyclic order permitting
    // improvement, start with each possible class and propagate costs.
    Costs lower{};
    for(int i=0;i<9;++i)for(int j=0;j<9;++j)if(i!=j){
        lower[i][j]=INF;
        for(auto &r:w[i][j])lower[i][j]=std::min(lower[i][j],*std::min_element(r.begin(),r.end()));
    }
    std::array<int,9> a{0,1,2,3,4,5,6,7,8};
    do{
        int simple=0;
        for(int t=0;t<9;++t)simple+=lower[a[t]][a[(t+1)%9]];
        if(simple>=best)continue;
        for(int p=0;p<size[0];++p){
            std::vector<int> cost=w[0][a[1]][p];
            for(int t=1;t<8;++t){
                int i=a[t],j=a[t+1];
                std::vector<int> v(size[j],INF);
                for(int q=0;q<size[j];++q)for(int k=0;k<size[i];++k)
                    v[q]=std::min(v[q],cost[k]+w[i][j][k][q]);
                cost.swap(v);
            }
            for(int k=0;k<size[a[8]];++k)best=std::min(best,cost[k]+w[a[8]][0][k][p]);
        }
    }while(std::next_permutation(a.begin()+1,a.end()));
    return best;
}

struct Closure {
    int s;
    const Bank &bank;
    Remaining &r;
    bool alt;
    Columns check;
    Bits offsets(int i,int j,int p,int q,int d){
        int l=std::min(data.lens[i]-3-d,data.lens[j]-3);
        if(l<=0)return bit(82)-1;
        const Panel &a=bank[i][p].paths.front();
        Bits all=0;
        for(const Panel &b:bank[j][q].paths){
            Bits ok=bit(82)-1;
            for(int t=0;t<l&&ok;++t){
                int diff=(82+int(a[t+d])-b[t])%82;
                ok&=cfg.delta[diff].set[s];
            }
            if(alt){
                // Here the offset is the earlier minus the later salt.
                Bits direct=0;
                for(int m=0;m<82;++m){
                    int t=0;
                    while(t<l&&(check.K[(82+a[t+d]-m)%82]&check.K[b[t]]))++t;
                    if(t==l)direct|=bit(m);
                }
                assert(direct==ok);
                all|=direct;
            }else all|=ok;
        }
        return all;
    }
    bool search(int i,int p,int todo,int budget,Bits reachable){
        timer.step();
        if(!todo){
            if(budget<r.w[i][0][p][r.start])return false;
            Bits end=offsets(i,0,p,r.start,budget);
            return sums(reachable,end,alt)&1;
        }
        for(int t=1;t<=8;++t){
            int j=alt?9-t:t;
            if(!(todo>>j&1))continue;
            int left=todo^(1<<j);
            for(int q=0;q<r.size[j];++q){
                int bound=budget-r.mincost(j,q,left);
                for(int d=r.w[i][j][p][q];d<=bound;++d){
                    Bits z=offsets(i,j,p,q,d);
                    if(z&&search(j,q,left,budget-d,sums(reachable,z,alt)))return true;
                }
            }
        }
        return false;
    }
};

// For a given budget, rules for no non-neighbor overlap are exactly
// those used in span.cpp. Recheck all offsets on any edge whose minimum
// was raised in that version.
bool fits(const Orders &w,const Counts &size,const Bank &bank,int s,int target,bool alt){
    for(int p=0;p<size[0];++p){
        Remaining dp(w,size,p);
        if(dp.mincost(0,p,510)>target)continue;
        Closure check{s,bank,dp,alt,Columns(cfg.form[s].C)};
        if(check.search(0,p,510,target,1))return true;
    }
    return false;
}

void run(bool alt){
    std::ifstream in(alt?"generated/work_W740/gap.bin":"generated/work_W740/pair.bin",std::ios::binary);
    std::vector<Costs> cost[3];
    std::vector<std::pair<int,int>> jobs[3];
    for(int id=0;id<1336;++id){
        Byte record[438];
        in.read((char*)record,438);assert(in);
        for(int s=0;s<3;++s){
            Costs w{};
            int k=3+s;
            for(int i=0;i<9;++i)for(int j=0;j<9;++j)if(i!=j){
                w[i][j]=record[k];k+=6;
            }
            cost[s].push_back(w);
            jobs[s].push_back({circular(w,alt),id});
        }
    }
    std::cout<<"{\"bounds\":[";
    for(int s=0;s<3;++s){
        int bound=INF,count=0;
        std::sort(jobs[s].begin(),jobs[s].end());
        for(auto [b,id]:jobs[s]){
            if(b>=bound)break;
            auto [l,h]=refine(id,s,cost[s][id],alt,
                [=](const Orders &w,const Counts &sz,const Bank &,int){return minimum(w,sz,alt);});
            assert(l>=b&&h>=l);
            bound=std::min(bound,l);++count;
            timer.check();
        }
        int lo=INF,hi=INF;
        for(int t=bound;t<=bound+10&&hi==INF;++t){
            for(auto [b,id]:jobs[s]){
                if(b>t||hi<=t)break;
                auto [l,h]=refine(id,s,cost[s][id],alt,
                    [=](const Orders &w,const Counts &sz,const Bank &bank,int){
                        return fits(w,sz,bank,s,t,alt)?1:0;
                    });
                assert(l>=h);
                if(l)lo=std::min(lo,t);
                if(h)hi=std::min(hi,t);
                timer.check();
            }
        }
        if(lo==INF)lo=bound+11;
        std::cout<<(s?",":"")<<"{\"refined\":"<<count<<",\"without_closure\":"<<bound
                 <<",\"lower\":"<<lo<<",\"upper\":"<<(hi==INF?-1:hi)<<"}"<<std::flush;
    }
    std::cout<<"],\"cpu\":"<<timer.used()<<"}\n";
}

void small(){
    int tests=0,ok=0;
    int q[]={0,1,39,41,81};
    Bits masks[32]{};
    for(int a=1;a<32;++a)for(int j=0;j<5;++j)if(a>>j&1)masks[a]|=bit(q[j]);
    for(int a=1;a<32;++a)for(int b=1;b<32;++b)for(int c=1;c<32;++c){
        Bits x=masks[a],y=masks[b],z=masks[c];
        bool brute=false;
        for(int i:q)for(int j:q)for(int k:q)if((x&bit(i))&&(y&bit(j))&&(z&bit(k)))
            brute|=(i+j+k)%82==0;
        assert(brute==bool(sums(sums(x,y,false),z,false)&1));
        assert(brute==bool(sums(z,sums(y,x,true),true)&1));
        tests++;ok+=brute;
    }
    std::cout<<"{\"cycles\":"<<tests<<",\"closed\":"<<ok<<",\"cpu\":"<<timer.used()<<"}\n";
}
}
int main(int argc,char **argv){
    assert(argc==2);
    std::string mode(argv[1]);
    if(mode=="tiny")span::small();else span::run(mode=="direct");
}
