// Second implementation of availability. Test each progression by rotating
// through the slots. Also check the two-anchor bound on arbitrary books.
#include "common.h"
struct Counts {
    int u = 0, pass = 0;
    bool operator==(const Counts &b) const {return u==b.u && pass==b.pass;}
};

Counts anchors(const Groups &rows,int k) {
    Counts count;
    for (Mask a : rows[0]) for (Mask b : rows[1]) {
        Mask u=a|b;
        if (sizeOf(u)>k) continue;
        count.u++;
        bool ok=true;
        for (size_t g=2; g<rows.size(); g++) {
            bool exists=false;
            for (Mask r : rows[g]) if (sizeOf(u|r)<=k) {
                exists=true;
                break;
            }
            if (!exists) {
                ok=false;
                break;
            }
        }
        count.pass+=ok;
    }
    return count;
}

// Separate intersection test: mark all pairs compatible with the next
// source at once. For fixed a, c, only the overlap of b with a U c matters.
Counts repeat(const Groups &rows,int k) {
    Counts total;
    for (Mask a : rows[0]) {
        vector<Mask> bs;
        for (Mask b : rows[1]) if (sizeOf(b & ~a)<=k-sizeOf(a)) bs.push_back(b);
        total.u+=bs.size();
        for (size_t g=2; g<rows.size() && !bs.empty(); g++) {
            vector<Mask> next;
            for (Mask c : rows[g]) {
                int need=sizeOf(rows[1][0]) - k + sizeOf(a|c);
                if (need>sizeOf(a|c)) continue;
                for (int j=int(bs.size())-1; j>=0; j--) {
                    if (sizeOf((a|c)&bs[j])>=need) {
                        next.push_back(bs[j]);
                        bs[j]=bs.back();
                        bs.pop_back();
                    }
                }
                if (bs.empty()) break;
            }
            bs.swap(next);
        }
        total.pass+=bs.size();
    }
    return total;
}

void controls() {
    mt19937 gen(683);
    for(int t=0;t<500;t++) {
        int n=5+t%3,k=2+t%4;
        Groups rows(5);
        for (auto &row:rows) {
            int m=1+gen()%4;
            for (int b=0;b<4;b++) {
                Mask v=0;
                while(sizeOf(v)<m) v|=one(gen()%n);
                row.push_back(v);
            }
        }
        auto x=anchors(rows,k);
        assert(x==repeat(rows,k));
        // Brute force over ambient k-subsets for each anchor/third triple.
        int survivors=0;
        for(Mask a:rows[0]) for(Mask b:rows[1]) {
            bool all=true;
            for(int j=2;j<5;j++) {
                bool ok=false;
                for(int book=0;book<(1<<n);book++) if(sizeOf(book)==k)
                    for(Mask c:rows[j]) ok |= ((a|b|c)&~Mask(book))==0;
                all &= ok;
            }
            survivors+=all;
        }
        assert(x.pass==survivors);
    }
    for(int t=0;t<128;t++) {
        vector<int> p(82);
        iota(p.begin(),p.end(),0);
        shuffle(p.begin(),p.end(),gen);
        Groups rows(6);
        for(auto &row:rows) {
            for(int j=0;j<20;j++) {
                Mask r=0;
                while(sizeOf(r)<19) r|=one(p[gen()%(j?82:37)]);
                row.push_back(r);
            }
        }
        Counts x=anchors(rows,37);
        assert(x.pass>0 && x==repeat(rows,37));
    }
}

Groups blocks(const Packet &w,int stop,char base,char mode,int cut,bool first) {
    int state=234899046;
    Order deck=identity(),pos=identity();
    for(int i=82;i>82-stop;i--) {
        int j=step(state,i,'R');
        swap(deck[i],deck[j]);
    }
    if(base=='D') for(int i=0;i<83;i++) pos[deck[i]]=i;
    Order slots[83];
    for(auto &r:slots) {
        int j[82];
        for(int i=81;i>=1;i--) j[i]=step(state,i,mode);
        r=identity();
        for(int i=1;i<=81;i++) swap(r[i],r[j[i]]);
    }
    Groups rows(83,vector<Mask>(83,0));
    for(auto &line:w) {
        bool seen[83]={};
        for(int c=cut;c<int(line.size());c++) {
            int g=line[c-1], x=line[c];
            if(first && seen[g]) continue;
            seen[g]=true;
            int y=pos[x]-(pos[g]<pos[x]);
            for(int b=0;b<83;b++) rows[g][b] |= one(slots[b][y]);
        }
    }
    return rows;
}

// Membership in an affine progression via explicit subsets. Build a
// 37-slot window, drop one and add one at each unit-step shift.
vector<Mask> windows() {
    vector<Mask> data;
    for(int d=1;d<41;d+=2) {
        Mask window=0;
        for(int j=0;j<37;j++) window|=one(j*d%82);
        Mask all[82];
        for(int i=0;i<82;i++) {
            int start=i*d%82;
            all[start]=window;
            window^=one(start)|one((i+37)*d%82);
        }
        data.insert(data.end(),all,all+82);
    }
    return data;
}
Family availability(const Groups &rows) {
    static const auto books=windows();
    Family found;
    for(int g=0;g<83;g++) {
        for(int b=0;b<1640;b++)
            for(auto v:rows[g]) if (!(v & ~books[b])) {
                found[g].set(b);
                break;
            }
        string independently;
        cin>>independently;
        assert(independently==found[g].to_string());
    }
    return found;
}

void record(int stop,char base,char mode,int cut,bool first,const Family &family,Groups groups={}) {
    int misses=0,best=83,bestPlain=83,total=0;
    for(int i=0;i<1640;i++) {
        int impossible=0;
        for(auto &bits:family) impossible+=!bits[i];
        total+=(impossible==0);
        best=min(best,impossible);
        if(i<82) bestPlain=min(bestPlain,impossible);
    }
    for(auto &bits:family) misses+=bits.none();
    cout<<stop<<','<<base<<','<<mode<<','<<cut<<','<<(first?"first":"static")<<','
        <<total<<','<<bestPlain<<','<<best<<','<<misses;
    if(!first && !groups.empty()) {
        auto order=identity();
        stable_sort(order.begin(),order.end(),[&](int a,int b) {
            return sizeOf(groups[a][0])>sizeOf(groups[b][0]);
        });
        Groups sorted;
        for(int i:order) sorted.push_back(groups[i]);
        Counts x=anchors(sorted,37);
        assert(x==repeat(sorted,37));
        cout<<','<<order[0]<<','<<order[1]<<','<<sizeOf(sorted[0][0])<<','
            <<sizeOf(sorted[1][0])<<','<<x.u<<','<<x.pass;
    } else cout<<",,,,,,";
    cout<<'\n';
}
int main() {
    controls();
    Packet wires(9);
    for(auto &row:wires) {
        int n;
        cin>>n;
        row.resize(n);
        for(int &x:row) cin>>x;
    }
    cout<<"stop,base,mode,start,scope,surviving_AP,min_missing_interval,min_missing_AP,"
           "no_local_AP,g,h,degree_g,degree_h,anchor_pairs_le37,pass_pairs\n";
    for(int stop:{9,82}) {
        Family mixed[26][2];
        for(char base:{'N','D'}) for(char mode:{'R','F'}) {
            for(int cut:{1,2,3,16,25}) for(bool first:{true,false}) {
                auto pool=blocks(wires,stop,base,mode,cut,first);
                auto bits=availability(pool);
                for(int g=0;g<83;g++) mixed[cut][first][g] |= bits[g];
                record(stop,base,mode,cut,first,bits,pool);
            }
        }
        for(int cut:{1,2,3,16,25}) for(bool first:{true,false})
            record(stop,'*','*',cut,first,mixed[cut][first]);
    }
    cerr<<"{\"tiny\":500,\"arbitrary_book_plants\":128,\"AP_tests_checked\":"
        <<80*83*1640<<"}\n";
}
