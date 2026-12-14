// W753 Follow-up 8a. One shared word shift stream, local deviations. Law 8 permits both slip flags.
// A: eager extra-word expansion, direct occurrence lookup, forward unions.
// B: delayed extra-word expansion, linear scans, reflected letter codes.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
Bits unit(int v) {return Bits(1)<<v;}
int weight(Bits x) {return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Step {
    Bits mask=0;
    int end=-1;
};
struct Option {
    Bits mask;
    int pos;
    int paid; // bit 0 skipped, bit 1 inserted, 3 no edits left
};
using Choices=vector<Option>;
using Packet=array<Choices,9>;
struct Cap{};
int n,m,a,k,law,route;
vector<int> supplied; // Optional synthetic control only.
int len[9],prefixes,joins,depth;
long long trials;
int dataRow[9][140];
Step table[9][140][82];
vector<Step> freeDigit[9][140];

void budget() {
    // Limit both counters together, even though reported separately.
    if(prefixes+joins>=2000000 || (((prefixes+joins)&255)==0 && clock()>1495.*CLOCKS_PER_SEC)) throw Cap{};
}
void buildA(int i) {
    array<int,82> next;
    next.fill(len[i]);
    for(int p=len[i]-1;p>=0;p--) {
        next[dataRow[i][p]]=p;
        for(int b=0;b<n;b++) {
            int r=next[b];
            Step val;
            if(r>p && r<=p+k) {
                val.end=min(r+1,len[i]);
                for(int j=p;j<r;j++) val.mask|=unit((dataRow[i][j]+n-b)%n);
            }
            table[i][p][b]=val;
        }
    }
}
void buildB(int i) {
    for(int p=0;p<len[i];p++) for(int b=n-1;b>=0;b--) {
        Step val;
        int j=p;
        while(j<len[i] && dataRow[i][j]!=b && j-p<=k) {
            val.mask|=unit((b+n-dataRow[i][j])%n);
            ++j;
        }
        if(j>p && j-p<=k) val.end=j+(j<len[i]);
        table[i][p][b]=val;
    }
}

void append(Choices &out,const Option &o,const Step &step,int paid) {
    if(step.end<0) return;
    Bits u=o.mask|step.mask;
    if(weight(u)<=a) out.push_back({u,step.end,paid});
}
void priv(int i,const Option &o,Choices &out,int cost=3) {
    for(const Step &st:freeDigit[i][o.pos]) append(out,o,st,cost);
}
void regular(int i,int b,const Option &o,Choices &out) {
    if(o.pos==len[i]) out.push_back(o);
    else append(out,o,table[i][o.pos][b],o.paid);
}

// On B the insertion closure is taken at the new boundary. If the
// normal path ends, no private word needs to be tried beyond it.
void closeB(int i,Choices &row) {
    if((law&2) || law==8) {
        size_t size=row.size();
        for(size_t j=0;j<size;j++) {
            Option o=row[j];
            if(o.pos<len[i]) {
                if(law==8 && !(o.paid&2)) priv(i,o,row,o.paid|2);
                else if(law!=8 && !o.paid) priv(i,o,row);
            }
        }
    }
}

// If an alternative at the same position can meet all future requirements
// with fewer edits and letters, discard the weaker option.
void trim(Choices &v,int end) {
    size_t keep=0;
    for(Option x:v) {
        bool dominated=false;
        for(size_t j=0;j<keep;j++) {
            Option y=v[j];
            if(y.pos==x.pos && (x.pos==end || (y.paid&x.paid)==y.paid)
               && (y.mask&x.mask)==y.mask) {
                dominated=true;
                break;
            }
        }
        if(!dominated) v[keep++]=x;
    }
    v.resize(keep);
}

// Necessary compatibility. A uses the union of mandatory letters so far;
// B uses pairwise option consistency against the smallest earlier list.
bool reduce(Packet &p,const array<int,9> &order) {
    Bits forced=0;
    for(int j=0;j<m;j++) {
        int i=order[j];
        Bits meet=~Bits(0);
        auto &v=p[i];
        size_t keep=0;
        for(auto opt:v) {
            if(weight(opt.mask|forced)>a) continue;
            meet&=opt.mask;
            v[keep++]=opt;
        }
        if(!keep) return false;
        v.resize(keep);
        forced|=meet;
    }
    int first=*min_element(order.begin(),order.begin()+m,
                           [&](int i,int j){return p[i].size()<p[j].size();});
    for(int j=m-1;j>=0;j--) {
        int i=order[j];
        auto &v=p[i];
        size_t keep=0;
        for(auto opt:v) {
            if(weight(opt.mask|forced)>a) continue;
            if(route && i!=first && p[first].size()<=8) {
                bool found=false;
                for(auto other:p[first])
                    if(weight(opt.mask|other.mask|forced)<=a) {found=true;break;}
                if(!found) continue;
            }
            v[keep++]=opt;
        }
        if(!keep) return false;
        v.resize(keep);
    }
    return true;
}

using Endings=array<vector<Bits>,9>;
bool coverA(const Endings &e,int j,Bits set) {
    if(j==m) return true;
    budget(); ++joins;
    for(Bits option:e[j])
        if(weight(set|option)<=a && coverA(e,j+1,set|option)) return true;
    return false;
}
bool coverB(const Endings &e,int todo,Bits set) {
    if(todo==0) return true;
    budget(); ++joins;
    int best=-1,size=1<<30;
    for(int i=m-1;i>=0;i--) if(todo&(1<<i)) {
        int valid=0;
        for(Bits option:e[i]) valid+=weight(set|option)<=a;
        if(!valid) return false;
        if(valid<size) {size=valid;best=i;}
    }
    for(Bits option:e[best])
        if(weight(set|option)<=a && coverB(e,todo^(1<<best),set|option)) return true;
    return false;
}
bool finish(const Packet &p) {
    Endings e;
    for(int i=0;i<m;i++) {
        for(auto opt:p[i]) if(opt.pos==len[i]) e[i].push_back(opt.mask);
        if(e[i].empty()) return false;
        if(!route && law==8) {
            auto &choices=e[i];
            sort(choices.begin(),choices.end(),[](Bits x,Bits y){return weight(x)<weight(y);});
            size_t keep=0;
            for(Bits option:choices) {
                bool needed=true;
                for(size_t j=0;j<keep;j++) if((option&choices[j])==choices[j]) {
                    needed=false;
                    break;
                }
                if(needed) choices[keep++]=option;
            }
            choices.resize(keep);
        }
    }
    if(route) return coverB(e,(1<<m)-1,0);
    sort(e.begin(),e.begin()+m,[](const auto &u,const auto &v){return u.size()<v.size();});
    return coverA(e,0,0);
}

// Exact necessary arc condition, independent of any prefix ordering.
// Iterate to a fixed point when terminal alternatives begin to appear.
bool pairsFit(Packet &p,const array<int,9> &order) {
    bool removed;
    do {
        removed=false;
        for(int j=0;j<m;j++) {
            int i=order[j];
            auto &v=p[i];
            size_t keep=0;
            for(auto x:v) {
                bool ok=true;
                for(int h=0;h<m;h++) if(h!=j) {
                    const auto &options=p[order[h]];
                    bool supported=false;
                    for(auto y:options) if(weight(x.mask|y.mask)<=a) {
                        supported=true;
                        break;
                    }
                    if(!supported) {ok=false;break;}
                }
                if(ok) v[keep++]=x;
            }
            if(!keep) return false;
            removed|=keep!=v.size();
            v.resize(keep);
        }
    } while(removed);
    return true;
}

bool walk(const Packet &p,int w) {
    budget(); ++prefixes;
    depth=max(depth,w);
    if(finish(p)) return true;
    bool any=false;
    Packet base,advance;
    array<int,9> order{};
    for(int i=0;i<m;i++) {
        order[i]=route?m-1-i:i;
        for(Option o:p[i]) {
            if(o.pos==len[i]) {base[i].push_back(o);continue;}
            any=true;
            advance[i].push_back(o);
            if(law==8) {
                if(!(o.paid&1)) base[i].push_back({o.mask,o.pos,o.paid|1});
                if(!route && !(o.paid&2)) {
                    priv(i,o,advance[i],o.paid|2);
                    // Insertion immediately followed by skipping this digit.
                    if(!o.paid) priv(i,o,base[i],3);
                }
            } else if(!o.paid) {
                if(law&1) base[i].push_back({o.mask,o.pos,3});
                if(law&4) priv(i,o,base[i]);
                if(!route && (law&2)) priv(i,o,advance[i]);
            }
        }
    }
    if(!any) return false;
    // Favor the most constrained panels. None of the lists are combined
    // positionwise: offsets can differ even under the same prefix.
    stable_sort(order.begin(),order.begin()+m,[&](int i,int j){
        return 3*base[i].size()+advance[i].size()<3*base[j].size()+advance[j].size();
    });
    Packet child;
    for(int j=0;j<n;j++) {
        int b=route?n-1-j:j;
        if(!supplied.empty() && (w>=int(supplied.size()) || b!=supplied[w])) continue;
        ++trials;
        bool ok=true;
        Bits forced=0;
        for(int h=0;h<m;h++) {
            int i=order[h];
            auto &opts=child[i];
            opts=base[i];
            for(auto o:advance[i]) regular(i,b,o,opts);
            if(opts.empty()) {ok=false; break;}
            if(route) closeB(i,opts);
            Bits intersection=~Bits(0);
            for(auto o:opts) if(weight(o.mask|forced)<=a) intersection&=o.mask;
            forced|=intersection;
            if(weight(forced)>a) {ok=false; break;}
        }
        if(ok && reduce(child,order)) {
            if(law==8 && !route) {
                for(int i=0;i<m;i++) trim(child[i],len[i]);
                if(w>=3 && !pairsFit(child,order)) continue;
            }
            if(walk(child,w+1)) return true;
        }
    }
    return false;
}

int main(int argc,char **argv) {
    assert(argc==2 || (argc==3 && string(argv[2])=="prose"));
    route=stoi(argv[1]);
    while(cin>>n>>m>>k>>a>>law) {
        Packet start;
        assert(n<=82 && a<n && m<=9);
        for(int i=0;i<m;i++) {
            cin>>len[i];
            for(int j=0;j<len[i];j++) cin>>dataRow[i][j];
            if(route) buildB(i); else buildA(i);
            for(int p=0;p<len[i];p++) {
                auto &list=freeDigit[i][p];
                list.clear();
                for(int b=0;b<n;b++) {
                    Step s=table[i][p][b];
                    if(s.end>p && weight(s.mask)<=a) list.push_back(s);
                }
            }
            start[i].push_back({0,0,false});
            if(route) closeB(i,start[i]);
        }
        if(argc==3) {
            assert(law==8 && n==82);
            supplied.resize(72);
            for(int &v:supplied) cin>>v;
        }
        prefixes=joins=depth=0;
        trials=0;
        int ok;
        try {ok=walk(start,0);}
        catch(Cap&) {ok=-1;}
        cout<<ok<<' '<<prefixes<<' '<<joins<<' '<<depth<<' '<<trials<<' '<<double(clock())/CLOCKS_PER_SEC<<endl;
        if(clock()>1495.*CLOCKS_PER_SEC) return 2;
    }
}
