// Unicode weak orders, support counts only. No ranking or naming.
#include "tracks.hpp"
#include <chrono>
using Counts = array<long long,48>;
using Order = array<int,10>;
using Clock = chrono::steady_clock;

struct Test {
    Packet msg;
    Deck deck[2];
    Packet tr[8];
    Row rows[2][10];
    int mod[256]{}, n=0;
    Counts e3{}, ok{}, audited{};
    long long seen=0, by_groups[11]{};
    bool single=false, fast=false;
    int part=0;  // 0 all, 1 first ascending, 2 first nonascending
    int common=0;
    long long screened=0;

    Test() {
        for (auto &m:msg) {
            m.resize(getnum()); assert(m.size()<255);
            read_exact(m.data(),m.size());
        }
        for (auto &d:deck) read_exact(d.data(),83);
        for (int b=0;b<8;b++)
            tr[b]=tracks(deck[b/4],msg,(b&2)?3:1,b&1);
    }

    void prefix_size() {
        common=63;
        for (int b=0;b<8;b+=2) {
            const auto &x=tr[b][4], &y=tr[b+1][4];
            common=min(common,int(min(x.size(),y.size())));
            int k=0;
            while (k<common && x[k]==y[k] && x[k]) k++;
            common=k;
        }
    }

    // Only reject the pair of reset options on an identical, nonzero
    // swap-only prefix. Residual cases still use the full independent paths.
    // Shared selectors also allow a single cumulative map across all decks.
    template<int s> int reject(int inv) const {
        if (!fast || common<38) return 0;
        int mask=0;
        Row pos;
        if constexpr (s==0) {
            for (int b=0;b<8;b+=2) {
                iota(pos.v,pos.v+83,0);
                Set used=0;
                for (int t=0;t<common;t++) {
                    int r=pos.v[tr[b][4][t]];
                    used|=bit(r);
                    if (t==51 && pop(used)>37) break;
                    pos.advance(rows[inv][mod[r]]);
                }
                if (pop(used)>37) mask|=3<<b;
            }
        } else {
            iota(pos.v,pos.v+83,0);
            Set used[4]{};
            for (int t=0;t<common;t++) {
                for (int j=0;j<4;j++) used[j]|=bit(pos.v[tr[2*j][4][t]]);
                pos.advance(rows[inv][s==1 ? 0 : mod[t]]);
            }
            for (int j=0;j<4;j++) if (pop(used[j])>37) mask|=3<<(2*j);
        }
        return mask;
    }

    // Stable counting sort on the repeated pattern. Write old->new for
    // supplied rows and the reverse mapping for inverse rows.
    void make(const Order &a) {
        int rep[96];
        for (int i=0;i<82+n;i++) rep[i]=a[mod[i]];
        for (int k=0;k<n;k++) {
            int base[11]={1};
            for (int j=k;j<k+82;j++) ++base[rep[j]+1];
            for (int j=1;j<n;j++) base[j]+=base[j-1];
            for (int j=1;j<=82;j++) {
                int dst=base[rep[k+j-1]]++;
                rows[0][k].v[j]=dst;
                rows[1][k].v[dst]=j;
            }
        }
    }

    template<int s> Set force(const Msg &m,int inv,Set used) const {
        Row pos;
        iota(pos.v,pos.v+83,0);
        // Testing in blocks preserves the support decision. In particular
        // repeated reads of the illegal top are never silently removed.
        for (int t=0;t<int(m.size());t++) {
            int r=pos.v[m[t]];
            used|=bit(r);
            if ((t&7)==7 && (t>=39 || used&1) && ((used&1) || pop(used)>37))
                break;
            pos.advance(rows[inv][s==0 ? mod[r] : s==1 ? 0 : mod[t]]);
        }
        return used;
    }

    // Independent stable comparison sort and physical pack manipulation.
    // Return 0=failed E3, 1=failed elsewhere, 2=compatible.
    int direct(const Order &a,int inv,int s,int b) const {
        Deck scatter[10]{};
        for (int k=0;k<n;k++) {
            Deck idx;
            iota(idx.begin(),idx.end(),0);
            stable_sort(idx.begin()+1,idx.end(),[&](int i,int j) {
                return a[(i-1+k)%n]<a[(j-1+k)%n];
            });
            for (int i=1;i<=82;i++) {
                if (inv) scatter[k][i]=idx[i];
                else scatter[k][idx[i]]=i;
            }
            assert(equal(scatter[k].begin(),scatter[k].end(),rows[inv][k].v));
        }
        bool used[83]{};
        int count=0, f=(b&2)?3:1;
        for (int p:{4,0,1,2,3,5,6,7,8}) {
            Deck d=deck[b/4];
            if (b&1) iter_swap(d.begin(),find(d.begin(),d.end(),msg[p][f-1]));
            for (int t=f;t<int(msg[p].size());t++) {
                int r=find(d.begin(),d.end(),msg[p][t])-d.begin();
                assert(r<83);
                if (!used[r]) count++;
                used[r]=true;
                if (!r || count>37) return p==4?0:1;
                int k=(s==0?r:(s==1?0:t-f))%n;
                std::swap(d[0],d[r]);
                Deck next{};
                for (int j=0;j<=82;j++) next[scatter[k][j]]=d[j];
                d=next;
            }
        }
        return 2;
    }

    template<int sel> void run(const Order &a,int inv,bool audit) {
        int skip=reject<sel>(inv);
        screened+=__builtin_popcount(skip);
        for (int b=0;b<8;b++) {
            if (!audit && (skip&(1<<b))) continue;
            int j=inv*24+sel*8+b;
            Set used=force<sel>(tr[b][4],inv,0);
            int status=0;
            if (!(used&1) && pop(used)<=37) {
                e3[j]++;
                status=2;
                for (int p=0;p<9;p++) if (p!=4) {
                    used=force<sel>(tr[b][p],inv,used);
                    if ((used&1) || pop(used)>37) { status=1; break; }
                }
                if (status==2) ok[j]++;
            }
            assert(!status || !(skip&(1<<b)));
            if (audit || status) {
                assert(status==direct(a,inv,sel,b));
                audited[j]++;
            }
        }
    }

    void evaluate(const Order &a,int groups) {
        if (part && ((a[0]<a[1])!=(part==1))) return;
        seen++; by_groups[groups]++;
        make(a);
        bool audit=single || n<=5 || seen%32749==1;
        for (int inv=0;inv<2;inv++) {
            run<0>(a,inv,audit); run<1>(a,inv,audit); run<2>(a,inv,audit);
        }
    }

    // Insert the next position into an existing tie class or any of
    // g+1 gaps as a new class. Removing the last position uniquely undoes it.
    void visit(Order a,int depth,int g) {
        if (depth==n) { evaluate(a,g); return; }
        for (int i=0;i<g;i++) {
            a[depth]=i;
            visit(a,depth+1,g);
        }
        for (int i=0;i<=g;i++) {
            auto next=a;
            for (int j=0;j<depth;j++) next[j]+=(next[j]>=i);
            next[depth]=i;
            visit(next,depth+1,g+1);
        }
    }
};

int main(int argc,char **argv) {
    Test test;
    test.prefix_size();
    test.fast=argc>=2;
    if (argc==3) test.part=atoi(argv[2]);
    int begin=getnum(), end=getnum();
    test.single=begin==0;
    if (test.single) begin=end;
    assert(begin>=1 && end<=10);
    for (int n=begin;n<=end;n++) {
        test.n=n;
        test.seen=0; test.screened=0; test.ok={}; test.e3={}; test.audited={};
        fill_n(test.by_groups,11,0LL);
        for (int i=0;i<256;i++) test.mod[i]=i%n;
        auto start=Clock::now();
        if (test.single) {
            Order order{};
            for (int i=0;i<n;i++) order[i]=getnum();
            test.evaluate(order,*max_element(order.begin(),order.end())+1);
        } else test.visit({},0,0);
        double dt=chrono::duration<double>(Clock::now()-start).count();
        cout<<n<<" "<<dt<<" "<<test.seen;
        for (auto x:test.by_groups) cout<<" "<<x;
        for (auto v:{test.e3,test.ok,test.audited}) for (auto x:v) cout<<" "<<x;
        cout<<" "<<test.common<<" "<<test.screened<<endl;
    }
}
