#include "common.h"
#include <map>
#include <set>

using Atlas = array<Bits,82>;
struct Setting {
    int stop;
    char base,mode;
    int width,cut,skip;
};

Atlas book() {
    Atlas out;
    int j=0;
    for(int d=1;d<41;d+=2) for(int start=0;start<82;start++,j++)
        for(int i=0;i<37;i++) out[(start+d*i)%82].set(j);
    return out;
}
Atlas otherBook() {
    Atlas out;
    for(int j=0;j<20;j++) {
        int d=2*j+1,inv=1;
        while(inv*d%82!=1) ++inv;
        for(int r=0;r<82;r++) for(int a=0;a<82;a++)
            if(((r+82-a)*inv)%82<37) out[r].set(j*82+a);
    }
    return out;
}

// Destinations for each original position in any required block.
struct Positions {
    vector<Order> dest;
    Order pos;
    int n;
    Positions(Setting k,int blocks):dest(blocks),pos(identity()),n(k.width+1) {
        int s=234899046;
        auto d=identity();
        for(int i=82;i>82-k.stop;i--) {
            int j=step(s,i,'R');
            swap(d[i],d[j]);
        }
        if(k.base=='D') for(int i=0;i<83;i++) pos[d[i]]=i;
        for(int i=0;i<k.skip;i++) step(s,82-i,k.mode);
        for(auto &slots:dest) {
            slots=identity();
            int js[83];
            for(int i=n-1;i>=1;i--) js[i]=step(s,i,k.mode);
            for(int i=1;i<n;i++) swap(slots[i],slots[js[i]]);
        }
    }
    int rank(int block,int g,int x) const {
        auto &d=dest[block];
        if(n==82) return d[pos[x]-(pos[g]<pos[x])];
        return d[pos[x]]-(d[pos[g]]<d[pos[x]]);
    }
};

// Actual card indices in each slot after shuffling; separate RNG conversion.
struct Physical {
    vector<Order> src;
    Order labels=identity();
    int n;
    static int draw(int &s,int hi,char mode) {
        s=16807*(s%127773)-2836*(s/127773);
        if(s<0) s+=2147483647;
        long long val=1LL*s*(hi+(mode=='F'));
        return val/2147483647+(mode=='R' && val%2147483647>=1073741824);
    }
    Physical(Setting k,int blocks):src(blocks),n(k.width+1) {
        int s=234899046;
        for(int i=82;i>82-k.stop;i--) {
            int j=draw(s,i,'R');
            if(k.base=='D') swap(labels[i],labels[j]);
        }
        for(int i=0;i<k.skip;i++) draw(s,82-i,k.mode);
        for(auto &seq:src) {
            seq=identity();
            for(int i=n-1;i>0;i--) {
                int j=draw(s,i,k.mode);
                swap(seq[i],seq[j]);
            }
        }
    }
    Order row(int block,int g) const {
        Order init=labels,answer;
        if(n==82) { auto end=remove(init.begin(),init.end(),g); assert(end==init.end()-1); }
        int j=0;
        for(int i=0;i<n;i++) {
            int v=init[src[block][i]];
            if(v!=g) answer[j++]=v;
        }
        assert(j==82);
        answer[82]=g;
        return answer;
    }
};

Bits forward(const vector<int> &w,int cut,const Positions &bank,const Atlas &allowed) {
    vector<Bits> live(w.size()+1);
    live[0].set();
    bool seen[83]={};
    int allocated=0;
    for(int j=0;j<int(w.size())-cut;j++) {
        int g=w[cut+j-1], x=w[cut+j];
        if(!seen[g]) {
            for(int b=0;b<=j;b++)
                live[b]&=allowed[bank.rank(allocated+b,g,x)];
            seen[g]=true;
            allocated++;
        }
        for(int b=j+1;b>0;b--) live[b]|=live[b-1];
    }
    Bits answer;
    for(auto &flags:live) answer|=flags;
    return answer;
}

// Use the first index of each source, then account for entire runs of
// visits between fresh rows with a single range of possible block gaps.
Bits backward(const vector<int> &w,int cut,const Physical &bank,const Atlas &allowed) {
    vector<int> times;
    for(int g=0;g<83;g++) {
        auto it=find(w.begin()+cut-1,w.end()-1,g);
        if(it!=w.end()-1) times.push_back(int(it-w.begin())+1);
    }
    sort(times.begin(),times.end());
    vector<Bits> after;
    for(int i=int(times.size())-1;i>=0;i--) {
        int c=times[i],g=w[c-1],x=w[c];
        vector<Bits> now(c-cut+1);
        for(int b=0;b<=c-cut;b++) {
            Order cards=bank.row(i+b,g);
            int q=int(find(cards.begin(),cards.end(),x)-cards.begin());
            assert(q<82);
            Bits next;
            if(after.empty()) next.set();
            else for(int t=b;t<=b+times[i+1]-c;t++) next|=after[t];
            now[b]=next&allowed[q];
        }
        after.swap(now);
    }
    return after[0];
}

Bits brute(const vector<int> &w,int cut,const Physical &bank,const Atlas &allowed) {
    int len=int(w.size())-cut;
    Bits answer;
    for(int mask=0;mask<(1<<len);mask++) {
        Bits valid;
        valid.set();
        set<int> seen;
        int block=0;
        for(int i=0;i<len;i++) {
            int g=w[i+cut-1],x=w[i+cut];
            if(seen.insert(g).second) {
                auto row=bank.row(block++,g);
                int r=int(find(row.begin(),row.end(),x)-row.begin());
                valid&=allowed[r];
            }
            block+=(mask>>i)&1;
        }
        answer|=valid;
    }
    return answer;
}
void controls(const Atlas &a,const Atlas &b,const vector<vector<int>> &prose) {
    assert(a==b);
    mt19937 gen(6836);
    for(int i=0;i<128;i++) {
        Setting k{(i&1)?9:82,(i&2)?'N':'D',(i&4)?'R':'F',(i&8)?81:82,1,(i&16)?82:0};
        Positions left(k,240);
        Physical right(k,240);
        vector<int> test{1,2,1,3,1,4,2,3,int(5+gen()%78),4,2};
        auto f=forward(test,1,left,a);
        assert(f==backward(test,1,right,b) && f==brute(test,1,right,a));
        for(auto &ranks:prose) {
            int prog=gen()%1640;
            int d=(prog/82)*2+1;
            array<Order,83> rows;
            bool used[83]={};
            vector<int> w{int(gen()%83)};
            int block=0;
            for(int rank:ranks) {
                int g=w.back();
                if(!used[g]) {
                    rows[g]=right.row(block++,g);
                    used[g]=true;
                }
                int r=(prog%82+d*rank)%82;
                int x=rows[g][r];
                w.push_back(x);
                if((x+rank+i)%2) {
                    block++;
                    rotate(rows[g].begin(),rows[g].begin()+r,rows[g].begin()+82);
                } else swap(rows[g][r],rows[g][81]);
            }
            Bits fwd=forward(w,1,left,a);
            assert(fwd[prog] && fwd==backward(w,1,right,b));
        }
    }
}

int main() {
    Atlas a=book(),b=otherBook();
    Packet prose(2);
    for(auto &p:prose) {
        int n;
        cin>>n;
        p.resize(n);
        for(auto &x:p) cin>>x;
    }
    controls(a,b,prose);
    Packet wires(9);
    int blocks=0;
    for(auto &w:wires) {
        int n;
        cin>>n;
        blocks=max(blocks,n+83);
        w.resize(n);
        for(auto &x:w) cin>>x;
    }
    map<string,int> aliases;
    int serial=0;
    cout<<"id,stop,base,mode,width,start,skip,alias,common,max_panels,E1,W1,E2,W2,E3,W3,E4,W4,E5\n";
    for(int stop=9;stop<=82;stop++) for(char base:{'N','D'}) for(char mode:{'R','F'})
        for(int width:{81,82}) for(int skip:{0,82}) {
            Setting k{stop,base,mode,width,1,skip};
            Positions direct(k,blocks);
            Physical physical(k,blocks);
            for(int cut:{1,2,3,16,25}) {
                if(skip && cut!=2) continue;
                ++serial;
                string hash;
                Bits common;
                common.set();
                array<int,1640> counts{};
                vector<int> hits;
                for(auto &w:wires) {
                    auto p=forward(w,cut,direct,a);
                    assert(p==backward(w,cut,physical,b));
                    hits.push_back(int(p.count()));
                    hash+=p.to_string();
                    common&=p;
                    for(int j=0;j<1640;j++) counts[j]+=p[j];
                }
                auto res=aliases.emplace(hash,serial);
                cout<<serial<<','<<stop<<','<<base<<','<<mode<<','<<width<<','<<cut<<','<<skip
                    <<','<<(res.second?0:res.first->second)<<','<<common.count()
                    <<','<<*max_element(counts.begin(),counts.end());
                for(int h:hits) cout<<','<<h;
                cout<<'\n';
            }
        }
}
