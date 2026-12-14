// Full sign refinement, exact interning and representative replay for the three
// common-sampler settings. No table dump. Reconstruct by sorted word number.
#include "plane.hpp"
#include "rows.hpp"
#include <map>
#include <tuple>
#include <set>
#include <string>
using std::string;
constexpr int width=10826,total=width+82;
using Small=uint32_t;
using Wide=uint64_t;
struct Form {Line cut; int lower;};
Form forms[total];
long long states[total];
int leaves=0;
clock_t begin_cpu;
struct Witness {
    int lo[3]{},hi[3]{};
    Poly poly;
    void record(int id,int a,int b,const Poly& shape){
        if(lo[id])assert(lo[id]==a && hi[id]==b);
        lo[id]=a;hi[id]=b;
        if(poly.empty())poly=shape;
    }
};
using Partition=std::map<string,Witness>;
void budget(){
    assert(leaves<=2000000 && (clock()-begin_cpu)<1500.0*CLOCKS_PER_SEC);
    assert(rows::memory()<3900000000L);
}
void setbit(string& bits,int j){bits[j/8]|=char(1<<(j%8));}
int bit(const string& bits,int j){return (static_cast<unsigned char>(bits[j/8])>>(j%8))&1;}
void refine(const Poly& poly,const std::vector<int>& queue,string key,
            int id,int a,int b,Partition& words){
    std::vector<int> mixed;
    for(int j:queue){
        int value=side(poly,forms[j].cut);
        if(value<0)mixed.push_back(j);
        else if(value)setbit(key,j);
    }
    if(mixed.empty()){
        words[key].record(id,a,b,poly);
        if(!(++leaves%1000))budget();
        return;
    }
    int j=mixed.back();
    mixed.pop_back();
    auto w=forms[j].cut;
    refine(clip(poly,w,false),mixed,key,id,a,b,words);
    setbit(key,j);
    refine(clip(poly,w,true),mixed,key,id,a,b,words);
}
Partition partition(bool alt) {
    std::vector<int> todo;
    for(int i=1;i<total;i++)todo.push_back(i);
    if(alt)std::reverse(todo.begin(),todo.end());
    Partition result;
    int count;
    assert(scanf("%d",&count)==1);
    for(int i=0;i<count;i++){
        int id,a,b,m;
        assert(scanf("%d%d%d%d",&id,&a,&b,&m)==4);
        Poly poly;
        while(m--){
            long long x,y,z;
            assert(scanf("%lld%lld%lld",&x,&y,&z)==3);
            poly.push_back({x,y,z});
        }
        refine(poly,todo,string((total+7)/8,0),id,a,b,result);
    }
    budget();
    return result;
}
// Chronological order of distinct draws, independently reconstructed by rows.hpp.
struct Route {
    Wide table;
    Small shuffle,deck,id;
    bool operator<(const Route& b)const{
        return std::tie(table,shuffle,deck,id)<std::tie(b.table,b.shuffle,b.deck,b.id);
    }
};
std::vector<Route> all;
std::map<string,Small> perms,decks;
std::array<std::set<int>,3> distances;
int rounded=0;
void replay(const string& key,const Witness& w,int number,int requested,int id0,int distance){
    // Strict interior representative of this joint sign cell.
    I u=0,v=0,d=0;
    for(auto pt:w.poly){u+=pt.u;v+=pt.v;d+=pt.d;}
    for(auto& col:rows::times)col.clear();
    int labels[total]{};
    for(int j=1;j<total;j++){
        I sign=u*forms[j].cut.x+v-d*forms[j].cut.c;
        assert(sign && (sign>0)==bit(key,j));
        labels[j]=forms[j].lower+bit(key,j);
        if(j>=30 && j<width) {
            rows::raw[j]=labels[j];
            rows::times[labels[j]].push_back(j);
        }
    }
    string perm(30,0),ref(30,0),deck(83,0);
    std::iota(perm.begin(),perm.end(),0);
    std::iota(deck.begin(),deck.end(),0);
    ref=perm;
    L x=states[30];
    for(int j=29;j>=0;j--){
        x=x*M%P;
        assert(x==states[j]);
        std::swap(perm[j],perm[labels[j]]);
        std::swap(ref[j],ref[(j*x+P/2)/P]);
    }
    assert(x==234899046);
    for(int j=0;j<82;j++){
        x=x*M%P;
        assert(x==states[width+j]);
        std::swap(deck[82-j],deck[labels[width+j]]);
    }
    const char expected[]={50,80,36,76,63,34,27,77,33};
    assert(std::equal(deck.begin()+74,deck.end(),expected));
    auto sh=perms.try_emplace(perm,Small(perms.size()+1)).first->second;
    if(perm==ref) rounded=int(sh);
    auto dd=decks.try_emplace(deck,Small(decks.size()+1)).first->second;
    std::unordered_map<int,rows::Edge> cache;
    for(int id=0;id<3;id++){
        if(!w.lo[id]) continue;
        if(requested==number && id0<0)id0=id;
        int k=id==0?30:31;
        for(int start=w.lo[id];start<w.hi[id];start++){
            bool emit=requested==number && id0==id && (start==distance || (distance==0 && start==w.lo[id]));
            int pos=start;
            Small arr[31]{};
            if(emit) {
                printf("sample %d %d %d %lld\n",number,id,start,states[start]);
                for(auto pt:w.poly)printf("pt %lld %lld %lld\n",(long long)pt.u,(long long)pt.v,(long long)pt.d);
            }
            for(int j=0;j<k;j++){
                int h=id==2?82-j:82;
                auto it=cache.try_emplace(pos*83+h);
                rows::Edge& row=it.first->second;
                if(it.second)row=rows::read(pos,h);
                arr[j]=row.name;
                if(emit){
                    printf("row %d %d ",h,pos-row.end);
                    for(auto b:row.ranks)printf("%02x",b);
                    puts("");
                }
                pos=row.end;
            }
            assert(pos==30);
            auto tail=rows::intern(rows::tails,arr+1,4*(k-1));
            all.push_back({(Wide(tail)<<32)|arr[0],sh,dd,Small(id)});
            distances[id].insert(start);
        }
    }
}
void summarize(int id,bool restrict){
    Wide routes=0,tables=0,with_perm=0,complete=0;
    Route last{};
    for(auto t:all){
        if(id>=0 && t.id!=Small(id))continue;
        if(restrict && t.shuffle!=Small(rounded))continue;
        ++routes;
        bool a=t.table!=last.table,b=a||t.shuffle!=last.shuffle,c=b||t.deck!=last.deck;
        tables+=a;with_perm+=b;complete+=c;
        last=t;
    }
    printf("counts %d %d %llu %llu %llu %llu\n",id,int(restrict),routes,tables,with_perm,complete);
}
int main(int argc,char** argv){
    begin_cpu=clock();
    int want=argc==4?atoi(argv[1]):-1;
    L x=234899046;
    for(int i=0;i<total;i++){
        if(i==width)x=234899046;
        if(i>=width)x=x*M%P;
        states[i]=x;
        int m=i<30?i:i<width?82:82-(i-width);
        forms[i]={{x,P-m*x%P},int(m*x/P)};
        if(i<width)x=x*inv%P;
    }
    Partition main=partition(false);
    int prior=leaves;
    auto audit=partition(true);
    assert(main.size()==audit.size());
    auto jt=audit.begin();
    int number=0;
    for(const auto& [key,w]:main){
        assert(key==jt->first);
        for(int i=0;i<3;i++)assert(w.lo[i]==jt->second.lo[i] && w.hi[i]==jt->second.hi[i]);
        ++jt;
        if(want<0 || want==number) replay(key,w,number,want,argc==4?atoi(argv[2]):-1,argc==4?atoi(argv[3]):-1);
        if(!(++number%100))budget();
    }
    if(want>=0)return 0;
    std::sort(all.begin(),all.end());
    for(int i=-1;i<3;i++)for(bool r:{false,true})summarize(i,r);
    for(int i=0;i<3;i++)printf("distances %d %zu %d %d\n",i,distances[i].size(),*distances[i].begin(),*distances[i].rbegin());
    budget();
    printf("stats %d %d %zu %zu %zu %zu %llu %llu %ld %.5f\n",prior,leaves-prior,main.size(),
        perms.size(),decks.size(),rows::names.size(),rows::work,rows::steps,rows::memory(),double(clock()-begin_cpu)/CLOCKS_PER_SEC);
}
