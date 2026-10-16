// 96: deterministic compact-ring known-plaintext constraints. No key fitting.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using Bytes = std::vector<uint8_t>;
using Clock = std::chrono::steady_clock;
std::array<uint8_t,31> initial_right;
std::array<Bytes,9> cipher;
const std::array<int,6> other{{3,4,5,6,7,8}};
const std::array<int,9> masks{{98,102,117,15,15,15,20,20,20}};
uint32_t read32(std::istream& f) { uint32_t x; f.read(reinterpret_cast<char*>(&x),4); if(!f) throw std::runtime_error("short packet"); return x; }
Bytes readbytes(std::istream& f) { auto n=read32(f); if(n>2000000) throw std::runtime_error("oversized vector"); Bytes v(n); f.read(reinterpret_cast<char*>(v.data()),n); if(!f) throw std::runtime_error("short vector"); return v; }
template<class V> void jsonvec(std::ostream& o,const V& v) { o<<'['; bool first=true; for(auto x:v){if(!first)o<<',';first=false;o<<int(x);}o<<']'; }
void load_common(std::istream& f) { auto r=readbytes(f); if(r.size()!=31 || r[0]!=255) throw std::runtime_error("wrong ring"); std::copy(r.begin(),r.end(),initial_right.begin()); for(auto& c:cipher)c=readbytes(f); }
struct State {
    std::array<uint8_t,83> left;
    std::array<uint8_t,31> right;
    State():right(initial_right) { for(int i=0;i<83;++i)left[i]=uint8_t(i); }
    int rank(uint8_t ch) const { for(int j=1;j<=30;++j)if(right[j]==ch)return j; throw std::runtime_error("plaintext outside FI30"); }
    void step(int j) {
        auto oldl=left; auto oldr=right;
        for(int i=0;i<83;++i) { int q=i==41?1:(i>=1 && i<41?i+1:i); left[i]=oldl[(j+q)%83]; }
        std::array<uint8_t,31> tmp;
        for(int i=0;i<31;++i) { int q=i==15?2:(i>=2 && i<15?i+1:i); tmp[i]=oldr[(j+1+q)%31]; }
        int z=0; while(tmp[z]!=255)++z;
        for(int i=0;i<31;++i)right[i]=tmp[(i+z)%31];
    }
};
struct Binding {
    std::array<int,83> card,token;
    int count=0;
    Binding(){card.fill(-1);token.fill(-1);}
    bool force_last(){ if(count!=82)return false; int a=0,b=0;while(card[a]>=0)++a;while(token[b]>=0)++b;card[a]=b;token[b]=a;++count;return true; }
};
struct Conflict { int at=-1,kind=0,origin=0,observed=0,previous=0; };
Conflict compile(const uint8_t* p,int length,const Bytes& wire,Binding& b) {
    State state;
    if(int(wire.size())!=length)throw std::runtime_error("crib length mismatch");
    for(int t=0;t<length;++t){
        int j=state.rank(p[t]),q=state.left[j],c=wire[t];
        if(b.card[q]>=0 && b.card[q]!=c)return {t,1,q,c,b.card[q]};
        if(b.token[c]>=0 && b.token[c]!=q)return {t,2,q,c,b.token[c]};
        if(b.card[q]<0){b.card[q]=c;b.token[c]=q;++b.count;}
        state.step(j);
    }
    return {};
}
struct Projection { Bytes text; int stop=0,at=0,rank=-1; };
Projection project(const Bytes& wire,const Binding& b) {
    State state; Projection p;
    for(size_t t=0;t<wire.size();++t){
        int q=b.token[wire[t]];
        if(q<0){p.stop=1;p.at=int(t);return p;}
        int j=0;while(state.left[j]!=q)++j;
        if(j==0 || j>30){p.stop=2;p.at=int(t);p.rank=j;return p;}
        p.text.push_back(state.right[j]);state.step(j);
    }
    p.at=int(wire.size());return p;
}
void jsonproj(std::ostream& o,const Projection& p) {o<<"{\"text\":";jsonvec(o,p.text);o<<",\"stop\":"<<p.stop<<",\"at\":"<<p.at<<",\"rank\":"<<p.rank<<'}';}
void controls(std::istream& f,std::ostream& o) {
    int n=int(read32(f)); if(n!=4)throw std::runtime_error("wrong control count");
    o<<"{\"status\":\"PORT_RESULTS\",\"cases\":[";
    for(int k=0;k<n;++k){
        load_common(f); std::array<Bytes,3> plain;for(auto& p:plain)p=readbytes(f);
        Binding b;for(int m=0;m<3;++m)if(compile(plain[m].data(),int(plain[m].size()),cipher[m],b).at>=0)throw std::runtime_error("public crib rejected");
        int raw=b.count;bool forced=b.force_last();if(k)o<<',';
        o<<"{\"raw_bound\":"<<raw<<",\"forced_last\":"<<(forced?"true":"false")<<",\"binding\":";jsonvec(o,b.card);o<<",\"projections\":[";
        for(int m=0;m<9;++m){if(m)o<<',';jsonproj(o,project(cipher[m],b));}o<<"]}";
    }
    o<<"]}\n";
}
struct FormatResult {
    std::string name; uint64_t total=0,checked=0,survivors=0,wchecks=0,wrejects=0,echecks=0,erejects=0,triples=0,continuation_rejects=0,readings=0;
    bool e1_complete=false,joins_complete=false,capped=false;
    std::map<int,uint64_t> failure_positions;
};
void jsonformat(std::ostream& o,const FormatResult& r){
    o<<"{\"format\":\""<<r.name<<"\",\"E1_total_windows\":"<<r.total<<",\"E1_checked\":"<<r.checked<<",\"E1_survivors\":"<<r.survivors<<",\"W1_checks\":"<<r.wchecks<<",\"W1_rejected\":"<<r.wrejects<<",\"E2_checks\":"<<r.echecks<<",\"E2_rejected\":"<<r.erejects<<",\"merged_compatible\":"<<r.triples<<",\"continuation_rejected\":"<<r.continuation_rejects<<",\"reading_items\":"<<r.readings<<",\"E1_complete\":"<<(r.e1_complete?"true":"false")<<",\"joins_complete\":"<<(r.joins_complete?"true":"false")<<",\"capped\":"<<(r.capped?"true":"false")<<",\"failure_positions\":{";
    bool first=true;for(auto [at,n]:r.failure_positions){if(!first)o<<',';first=false;o<<'"'<<at<<"\":"<<n;}o<<"}}";
}
void certificate(std::ofstream& f,uint32_t pos,const Conflict& c){
    uint16_t at=uint16_t(c.at);uint8_t rest[4]={uint8_t(c.kind),uint8_t(c.origin),uint8_t(c.observed),uint8_t(c.previous)};
    f.write(reinterpret_cast<const char*>(&pos),4);f.write(reinterpret_cast<const char*>(&at),2);f.write(reinterpret_cast<const char*>(rest),4);
}
void actual(std::istream& f,const std::string& dir,std::ostream& o){
    load_common(f);auto nf=read32(f);if(nf!=2)throw std::runtime_error("wrong format count");
    std::array<Bytes,2> sources;for(auto& s:sources)s=readbytes(f);
    const auto started=Clock::now();bool cap=false;uint64_t totaltriples=0;
    auto timeout=[&](){return std::chrono::duration<double>(Clock::now()-started).count()>=900.0;};
    std::ofstream readings(dir+"/READINGS.jsonl",std::ios::binary);if(!readings)throw std::runtime_error("cannot open readings");
    std::vector<FormatResult> results;
    for(int fmt=0;fmt<2;++fmt){
        const auto& source=sources[fmt];FormatResult r;r.name=fmt==0?"L":"S";r.total=source.size()-97;
        if(cap){r.capped=true;results.push_back(r);continue;}
        std::ofstream cert(dir+"/"+r.name+"_E1_CONFLICTS.bin",std::ios::binary);if(!cert)throw std::runtime_error("cannot open certificates");
        struct Survivor {uint32_t pos;Binding binding;};std::vector<Survivor> survivors;
        for(uint32_t pos=0;pos<r.total;++pos){
            if((pos&1023)==0 && timeout()){cap=true;r.capped=true;break;}
            Binding b;auto bad=compile(source.data()+pos,98,cipher[0],b);++r.checked;
            if(bad.at>=0){certificate(cert,pos,bad);++r.failure_positions[bad.at+1];}
            else survivors.push_back({pos,b});
        }
        r.e1_complete=r.checked==r.total;r.survivors=survivors.size();
        std::cerr<<r.name<<" E1 "<<r.checked<<'/'<<r.total<<" survivors="<<r.survivors<<'\n';
        if(cap){results.push_back(r);continue;}
        if(survivors.empty()){r.joins_complete=true;results.push_back(r);continue;}
        std::unordered_map<std::string,std::vector<uint32_t>> starts;
        for(const auto& s:survivors)starts.emplace(std::string(reinterpret_cast<const char*>(source.data()+s.pos),24),std::vector<uint32_t>{});
        for(uint32_t pos=0;pos+102<=source.size();++pos){
            if((pos&1023)==0 && timeout()){cap=true;r.capped=true;break;}
            std::string prefix(reinterpret_cast<const char*>(source.data()+pos),24);auto it=starts.find(prefix);if(it!=starts.end())it->second.push_back(pos);
        }
        if(cap){results.push_back(r);continue;}
        for(const auto& root:survivors){
            std::string prefix(reinterpret_cast<const char*>(source.data()+root.pos),24);const auto& positions=starts.at(prefix);
            for(auto wpos:positions){
                if(timeout()){cap=true;r.capped=true;break;}
                Binding wb=root.binding;++r.wchecks;if(compile(source.data()+wpos,102,cipher[1],wb).at>=0){++r.wrejects;continue;}
                for(auto epos:positions){
                    if(epos+117>source.size())continue;
                    if(timeout() || totaltriples>=2000){cap=true;r.capped=true;break;}
                    Binding eb=wb;++r.echecks;if(compile(source.data()+epos,117,cipher[2],eb).at>=0){++r.erejects;continue;}
                    ++r.triples;++totaltriples;bool forced=eb.force_last();
                    std::array<Projection,9> p;bool invalid=false;for(int m=0;m<9;++m){p[m]=project(cipher[m],eb);if(p[m].stop==2)invalid=true;}
                    if(invalid){++r.continuation_rejects;continue;}
                    ++r.readings;readings<<"{\"format\":\""<<r.name<<"\",\"positions\":["<<root.pos<<','<<wpos<<','<<epos<<"],\"bound\":"<<eb.count<<",\"forced_last\":"<<(forced?"true":"false")<<",\"binding\":";jsonvec(readings,eb.card);readings<<",\"projections\":[";
                    for(int m=0;m<9;++m){if(m)readings<<',';jsonproj(readings,p[m]);}readings<<"]}\n";
                }
                if(cap)break;
            }
            if(cap)break;
        }
        r.joins_complete=!cap;results.push_back(r);
    }
    o<<"{\"status\":\""<<(cap?"CAPPED_UNKNOWN":"COMPLETE_SOURCE_SCAN")<<"\",\"worker_seconds\":"<<std::chrono::duration<double>(Clock::now()-started).count()<<",\"formats\":[";
    for(size_t i=0;i<results.size();++i){if(i)o<<',';jsonformat(o,results[i]);}o<<"]}\n";
}
int main(int argc,char** argv){
    try{
        if(argc!=4)throw std::runtime_error("usage: worker controls|actual packet outputdir");
        std::string mode=argv[1],dir=argv[3];std::ifstream input(argv[2],std::ios::binary);if(!input)throw std::runtime_error("cannot open exact packet");
        uint32_t magic=read32(input);std::ofstream out(dir+(mode=="controls"?"/PORT_CONTROL_RAW.json":"/SCAN.json"),std::ios::binary);if(!out)throw std::runtime_error("cannot open result");
        if(mode=="controls" && magic==0x36394343)controls(input,out);
        else if(mode=="actual" && magic==0x36395343)actual(input,dir,out);
        else throw std::runtime_error("wrong packet/mode");
        return 0;
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
