#include "delay.hpp"
#include <string>

namespace split {
Data packet;
Timer timer;
Difference cfg;
Triple offsets[82];
using Counts=std::array<u64,3>;
struct RowSet {
    Panel z;
    std::vector<Panel> originals;
};
void init(){
    for(int s=0;s<3;++s)
        for(int x:cfg.form[s].C)for(int k=0;k<82;++k)offsets[(x+k)%82].set[s]|=bit(k);
}

int test(const Panel &d,const Panel &minus,int start,int stop,bool pair,bool alt){
    if(alt){
        // Fit a circular interval after projection. Evaluate in chunks
        // from the far end, independently of the direct mask order.
        Triple seen{};
        int valid=7;
        for(int t=stop-1;t>=start;--t){
            int z=int(d[t])-minus[t];
            if(z<0)z+=82;
            auto &p=cfg.points[z];
            for(int s=0;s<3;++s)seen.set[s]|=p.set[s];
            if(t==start||!(t%16)){
                for(int s=0;s<3;++s)if(valid>>s&1){
                    auto &shape=cfg.form[s];
                    int need=shape.n-(pair?shape.width:(shape.width+1)/2);
                    // Shift a second copy into the mask to test a circular gap.
                    Bits free=(bit(shape.n)-1)^seen.set[s];
                    int span=1;
                    while(span*2<=need){
                        free&=(free>>span)|(free<<(shape.n-span));
                        span*=2;
                    }
                    int r=need-span;
                    if(!(free&((free>>r)|(free<<(shape.n-r)))))valid^=1<<s;
                }
                if(!valid)break;
            }
        }
        return valid;
    }
    Triple *m=pair?cfg.delta:offsets;
    Bits a=bit(82)-1,b=a,c=a;
    for(int t=start;t<stop;++t){
        int z=int(d[t])-minus[t];
        if(z<0)z+=82;
        auto &x=m[z];
        a&=x.set[0];b&=x.set[1];c&=x.set[2];
        if(!(a|b|c))return 0;
    }
    return int(bool(a))+2*bool(b)+4*bool(c);
}

using Menu=std::map<Panel,int>;
struct Choices{
    Menu single,keyword,stream;
};
Panel combine(const Panel &u,const Panel &v,bool pair){
    Panel z{};
    for(int i=0;i<(pair?121:134);++i)
        z[i]=(82+int(u[i])+(pair?-int(v[i]):int(v[i])))%82;
    return z;
}
Choices menus[2];
void prepare(){
    std::ifstream in("generated/work_W740/phases.bin",std::ios::binary);
    auto read=[&](Panel &p){
        Panel temp{};
        in.read((char*)temp.data(),134);
        assert(in&&temp==p);
    };
    std::vector<Panel> keywords;
    for(std::u32string word:{U"NOITA",U"SAMPO",U"LUMIKKI",U"SALAKIELI",U"KIRJOKANSI",
                             U"TAIVAANNUPPI",U"KORTITRIIMUJA",U"EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE"}){
        std::vector<Panel> phase(word.size());
        for(size_t t=0;t<phase.size();++t){
            for(int j=0;j<134;++j)phase[t][j]=word[(j+t)%word.size()]%82;
            read(phase[t]);keywords.push_back(phase[t]);
        }
        for(auto &m:menus)for(auto &u:phase)for(auto &v:phase)++m.keyword[combine(u,v,true)];
    }
    for(int i=0;i<2;++i){
        auto &m=menus[i];
        for(auto &u:keywords)++m.single[u];
        for(int seed:{1465118639,278659395,1914101305}){
            if((seed==1465118639)!=(!i))continue;
            std::vector<Panel> streams(85);
            const u64 p=2147483647;
            u64 state=seed;
            for(auto &v:streams){
                u64 x=state;
                for(int j=0;j<134;++j){
                    x=x*16807%p;
                    v[j]=(162*x+p)/(2*p);
                }
                read(v);
                state=state*16807%p;
                for(auto &k:keywords)++m.single[combine(k,v,false)];
            }
            for(auto &u:streams)for(auto &v:streams)++m.stream[combine(u,v,true)];
        }
    }
    assert(in.peek()==EOF);
}

std::vector<RowSet> collect(const Table &q,const Table &b,int f,int j,int cut,bool alt){
    std::map<Panel,std::vector<Panel>> all;
    for(int sel=0;sel<164;++sel){
        int r=sel%82;
        Panel z{};
        for(int t=0;t<packet.lens[j]-3;++t){
            int y=packet.paths[f][j][t+3];
            int x=alt?std::find(q[r].begin(),q[r].end(),y)-q[r].begin():b[r][y];
            z[t]=x;
            r=sel<82?y:x;
        }
        Panel key=z;
        std::fill_n(key.begin(),cut,0);
        all[key].push_back(z);
    }
    std::vector<RowSet> result;
    for(auto &e:all)result.push_back({e.first,e.second});
    return result;
}

void controls(){
    std::ifstream in("generated/work_W740/residuals.bin",std::ios::binary);
    Panel v{},zero{};
    int count=0;
    while(in.peek()!=EOF){
        int shape=in.get(),pair=in.get(),n=pair?121:134;
        for(int k=0;k<2;++k){
            in.read((char*)v.data(),n);
            assert(in);
            int a=test(v,zero,0,n,pair,false),b=test(v,zero,0,n,pair,true);
            assert(a==b&&((a>>shape&1)==!k));
            ++count;
        }
    }
    assert(count==1536);
    std::cout<<"{\"controls\":"<<count<<",\"cpu\":"<<timer.used()<<"}\n";
}

void run(bool alt){
    int cut=alt?47:38;
    u64 groups[2][3]{},first[2][3]{},configs[2][3]{};
    Counts totals[2][3]{};
    for(int idx=0;idx<668;++idx){
        Table q,b;packet.tables(idx,q,b);
        for(int deck=0;deck<2;++deck){
            auto e=collect(q,b,2*deck+1,4,cut,alt);
            auto w=collect(q,b,2*deck+1,5,cut,alt);
            auto &x=menus[deck];
            for(int mode=0;mode<3;++mode){
                bool pair=mode>0;
                Menu &menu=!mode?x.single:mode==1?x.keyword:x.stream;
                for(auto &u:e)for(auto &v:w){
                    Panel d=pair?combine(u.z,v.z,true):u.z;
                    for(auto &schedule:menu){
                        int multiplicity=schedule.second;
                        const Panel &remove=schedule.first;
                        configs[deck][mode]+=multiplicity*u.originals.size()*(pair?v.originals.size():1);
                        ++groups[deck][mode];
                        if(test(d,remove,cut,pair?121:134,pair,alt)){
                            first[deck][mode]++;
                            for(auto &a:u.originals){
                                for(auto &c:v.originals){
                                    Panel z=pair?combine(a,c,true):a;
                                    int ok=test(z,remove,0,pair?121:134,pair,alt);
                                    for(int j=0;j<3;++j)if(ok>>j&1)totals[deck][mode][j]+=multiplicity;
                                    if(!pair)break;
                                }
                            }
                        }
                    }
                    if(!pair)break;
                }
            }
        }
        timer.check();
        if(idx%100==0)std::cerr<<idx+1<<" banks, "<<timer.used()<<" CPU s\n";
    }
    std::cout<<"{\"cut\":"<<cut<<",\"cpu\":"<<timer.used()<<",\"cells\":[";
    for(int d=0;d<2;++d)for(int m=0;m<3;++m){
        auto &x=menus[d];
        auto &h=totals[d][m];
        std::cout<<(d||m?",":"")<<"{\"deck\":"<<d<<",\"mode\":"<<m
                 <<",\"unique_streams\":"<<(!m?x.single.size():m==1?x.keyword.size():x.stream.size())
                 <<",\"nominal\":"<<configs[d][m]<<",\"suffix_tests\":"<<groups[d][m]
                 <<",\"suffix_pass\":"<<first[d][m]<<",\"possible\":["<<h[0]<<","<<h[1]<<","<<h[2]<<"]}";
    }
    std::cout<<"]}\n";
}
}
int main(int argc,char **argv){
    assert(argc==2);
    split::init();split::prepare();
    std::string mode(argv[1]);
    if(mode=="controls")split::controls();else split::run(mode=="intervals");
}
