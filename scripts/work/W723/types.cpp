#include "../W683/clique.h"
#include <ctime>
#include <map>
#include <functional>
using Labels=array<int,9>;
using Hist=array<int,10>;
using U=uint64_t;
struct Part {U joined; int groups;};
vector<Part> parts;
map<U,int> locations;
Hist complete{};

U bit(int a,int b) {
    if(a<b) swap(a,b);
    assert(a!=b);
    return U(1)<<(a*(a-1)/2+b);
}

// Independent enumeration by blocks. Pick the next block containing
// the smallest unassigned panel. Unique 36-bit equivalence mask.
void partitions(int rem,U joined,int groups) {
    if(!rem) {
        assert(locations.emplace(joined,int(parts.size())).second);
        parts.push_back({joined,groups});
        ++complete[groups];
        return;
    }
    int head=rem&-rem,other=rem^head;
    for(int sub=other;;sub=(sub-1)&other) {
        U v=joined;
        for(int i=1;i<9;i++) if(sub&(1<<i))
            for(int j=0;j<i;j++) if((sub|head)&(1<<j)) v|=bit(i,j);
        partitions(other^sub,v,groups+1);
        if(!sub) break;
    }
}

struct Proof {
    // Precomputed edge certificates. Test all three possible
    // initial states for a two-row bag, explicitly consuming symbols.
    U conflict[82][82]{};
    bool bad[82][82]{};
    Graph together[9][9]{},base{};
    long long edges=0,nodes=0,witnesses=0;
    Hist covered{};
    function<void(const Labels&,int)> unresolved;
    U plant=0;
    bool control=false;
    array<bool,21147> marked{};

    explicit Proof(const Packet& lines) {
        vector<int> pos[9][82];
        for(int p=0;p<9;p++) for(int t=0;t<int(lines[p].size());t++) pos[p][lines[p][t]].push_back(t);
        for(int x=0;x<82;x++) for(int y=0;y<x;y++) {
            int lo[9]{},hi[9]{},allowed[9]{};
            bool ok=true;
            for(int p=0;p<9;p++) {
                // At the k-th visit to x, subtract y visits so far.
                auto &a=pos[p][x], &b=pos[p][y];
                for(int k=0;k<int(a.size());k++)
                    hi[p]=max(hi[p],k+1-int(lower_bound(b.begin(),b.end(),a[k])-b.begin()));
                for(int k=0;k<int(b.size());k++)
                    lo[p]=min(lo[p],int(lower_bound(a.begin(),a.end(),b[k])-a.begin())-k-1);
                int states[3]={0,1,2};
                for(int v:lines[p]) if(v==x || v==y) {
                    int take=v==x?1:2;
                    for(int &s:states) if(s>=0) {
                        if(s&take) s=-1;
                        else if((s|=take)==3) s=0;
                    }
                }
                for(int j=0;j<3;j++) if(states[j]>=0) allowed[p]|=1<<j;
                assert(bool(allowed[p])==(hi[p]-lo[p]<=2));
                ok &= allowed[p]!=0;
                for(int q=0;q<p;q++) {
                    bool compatible=max(hi[p],hi[q])-min(lo[p],lo[q])<=2;
                    assert(compatible==bool(allowed[p]&allowed[q]));
                    if(compatible) {
                        together[p][q][x]|=one(y);
                        together[p][q][y]|=one(x);
                    }
                    if(!(allowed[p]&allowed[q]))
                        conflict[x][y]|=bit(p,q);
                }
            }
            if(ok) {base[x]|=one(y);base[y]|=one(x);}
            else bad[x][y]=true;
        }
    }

    // Reach 38 incompatible rows. In harder, highly constrained nodes,
    // retry with different forced first vertices before giving up.
    Mask find38(const Graph& near,int groups) {
        int seeds=groups<=3?82:(groups==4?8:0);
        for(int j=-1;j<seeds;j++) for(int flip=0;flip<(j<0?2:1);flip++) {
            Mask available=one(82)-1,got=0;
            int count=0;
            if(j>=0) {
                got=one(j);
                available&=~(near[j]|got);
                count++;
            }
            while(count+sizeOf(available)>=38) {
                int best=83,which=-1;
                for(Mask v=available;v;v&=v-1) {
                    int i=firstBit(v);
                    int deg=sizeOf(near[i]&available);
                    if(deg<best || (flip && deg==best)) {
                        best=deg;
                        which=i;
                        if(!deg && !flip) break;
                    }
                }
                got|=one(which);
                if(++count==38) return got;
                available&=~(near[which]|got);
            }
        }
        return 0;
    }

    void verify(Mask members,U joined) {
        assert(sizeOf(members)==38);
        ++witnesses;
        while(members) {
            int y=firstBit(members);
            members&=members-1;
            for(Mask v=members;v;v&=v-1) {
                int x=firstBit(v);
                assert(bad[x][y] || (conflict[x][y]&joined));
                ++edges;
            }
        }
    }

    // Traverse restricted growth strings, distinct from block enumeration.
    // Once proved, visit the continuation leaves just to audit the cover.
    void visit(Labels& groups,int k,int n,U pairs,const Graph& g,U proof=0) {
        if(!proof && k>=2) {
            ++nodes;
            Mask found=find38(g,n);
            if(found) {
                verify(found,pairs);
                proof=pairs;
                assert(proof); // these inputs passed the singleton-block bound
            }
        }
        if(k==9) {
            int j=locations.at(pairs);
            assert(!marked[j] && parts[j].groups==n);
            marked[j]=true;
            if(control && pairs==plant) assert(!proof);
            if(proof) {
                assert((proof&parts[j].joined)==proof);
                ++covered[n];
            } else if(unresolved) unresolved(groups,n);
            return;
        }
        for(int q=0;q<=n;q++) {
            groups[k]=q;
            U next=pairs;
            Graph h;
            if(!proof) h=g;
            for(int m=0;m<k;m++) if(groups[m]==q) {
                next|=bit(k,m);
                if(!proof) for(int x=0;x<82;x++) h[x]&=together[k][m][x];
            }
            visit(groups,k+1,n+(q==n),next,proof?g:h,proof);
        }
    }
};

#ifndef GROUP_WEIGHTS
int main() {
    partitions(511,0,0);
    assert(parts.size()==21147);
    int number=0;
    string name;
    auto before=clock();
    while(cin>>name) {
        Packet lines(9);
        for(auto& line:lines) {
            string word;
            cin>>word;
            for(size_t j=0;j<word.size();j+=2) {
                int v=stoi(word.substr(j,2),nullptr,16);
                assert(v<82);
                line.push_back(v);
            }
        }
        if(double(clock()-before)/CLOCKS_PER_SEC>=1195) {
            cout<<name<<" timeout"<<endl;
            continue;
        }
        Proof p(lines);
        if(name[0]=='C') {
            p.control=true;
            for(int i=1;i<9;i++) for(int j=0;j<i;j++)
                if(name[i+1]==name[j+1]) p.plant|=bit(i,j);
            assert(locations.count(p.plant));
        }
        Labels labels{};
        p.visit(labels,0,0,0,p.base);
        assert(all_of(p.marked.begin(),p.marked.end(),[](bool v){return v;}));
        cout<<name<<" "<<p.nodes<<" "<<p.witnesses<<" "<<p.edges;
        for(int j=1;j<=9;j++) cout<<" "<<p.covered[j];
        cout<<endl;
        if(++number%25==0) cerr<<number<<" "<<double(clock()-before)/CLOCKS_PER_SEC<<endl;
    }
    cerr<<"seconds "<<double(clock()-before)/CLOCKS_PER_SEC<<endl;
}
#endif
