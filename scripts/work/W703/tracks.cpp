#include "tracks.hpp"

// Setting number in a word = mode, inverse, selector, B, frame, swap.
struct Stats {
    long long settings=0, events=0, complete=0, top=0, first=0;
    int peak[3]{}, best[9][4]{};
    Hist hist[9]{};
    // Index 0 is reserved for an invalid path, in particular a top read.
    Hist nine{}, eight{};
    void print(int group) const {
        cout<<"summary "<<group<<" "<<settings<<" "<<events<<" "<<complete<<" "<<top<<" "<<first;
        for (int v:peak) cout<<" "<<v;
        cout<<"\n";
        cout<<"union "<<group;
        for (auto v:nine) cout<<" "<<v;
        for (auto v:eight) cout<<" "<<v;
        cout<<"\n";
        for (int p=0;p<9;p++) {
            cout<<"hist "<<group<<" "<<p;
            for (int v:best[p]) cout<<" "<<v;
            for (auto n:hist[p]) cout<<" "<<n;
            cout<<"\n";
        }
    }
};

int slotmask[83];
void scan(const Packet &tracks, const Bank &bank, int sel, int len, Stats &st,
          int group, int w, int axis, int stop, const Deck &deck, const Packet &ct,
          const Byte *expected, bool audit) {
    int minima[3]={255,255,255}, pair_min[3]={255,255,255};
    Set support=0, prefix[10]{}, used[9]{};
    Byte fail[4]={255,255,255,0};
    st.settings++;
    for (int i=0;i<9;i++) {
        auto a=trace(tracks[i],bank,sel,len);
        st.events+=a.n;
        used[i]=a.used;
        prefix[i+1]=prefix[i]|a.used;
        if (audit) check(ct[i],deck,bank,sel,len,axis%4>=2?3:1,axis%2,a);
        if (expected && fail[0]==255) {
            for (int t=0;t<a.n;t++) {
                int r=a.r[t];
                if (r) support|=bit(r);
                if (!r || pop(support)>37) {
                    fail[0]=i; fail[1]=t; fail[2]=r;
                    break;
                }
            }
        }
        int count=pop(a.used);
        if (a.used&1) st.top++;
        else {
            st.hist[i][count]++;
            if (!st.best[i][0] || count<st.best[i][0]) {
                st.best[i][0]=count; st.best[i][1]=w; st.best[i][2]=axis; st.best[i][3]=stop;
            }
            if (count<=37 && group<3) {
                cout<<"small "<<group<<" "<<w<<" "<<axis<<" "<<stop<<" "<<i<<" "
                    <<uint64_t(a.used>>64)<<" "<<uint64_t(a.used)<<"\n";
            }
        }
        for (int j=0;j<3;j++) {
            int t=0;
            while (t<a.n && (slotmask[a.r[t]] & (1<<j))) t++;
            if (expected) {
                auto p=expected+4+6*i+2*j;
                assert(p[0]==t && p[1]==(t==a.n ? 255 : a.r[t]));
                st.first++;
            }
            if (t==a.n) {
                st.complete++;
                cout<<"complete "<<group<<" "<<w<<" "<<axis<<" "<<stop<<" "<<i<<" "<<j<<"\n";
            }
            st.peak[0]=max(st.peak[0],t);
            minima[j]=min(minima[j],t);
            if (i==0 || i==6) pair_min[j]=min(pair_min[j],t);
        }
    }
    st.nine[(prefix[9]&1) ? 0 : pop(prefix[9])]++;
    Set suffix=0;
    int least=83;
    for (int i=8;i>=0;i--) {
        Set without=prefix[i]|suffix;
        if (!(without&1)) least=min(least,pop(without));
        suffix|=used[i];
    }
    st.eight[least==83 ? 0 : least]++;
    if (expected) {
        fail[3]=pop(support);
        assert(memcmp(expected,fail,4)==0);
    }
    st.peak[1]=max(st.peak[1],*max_element(minima,minima+3));
    st.peak[2]=max(st.peak[2],*max_element(pair_min,pair_min+3));
}

int main(int argc, char **) {
    bool physical_all=argc>1;
    for (int i=1;i<=27;i++) slotmask[i]|=1;
    for (int i=1;i<=30;i++) slotmask[i]|=2;
    for (int i=0;i<30;i++) slotmask[1+81*i/29]|=4;
    Packet ct;
    for (auto &m:ct) {
        m.resize(getnum()); assert(m.size()<255);
        read_exact(m.data(),m.size());
    }
    int n=getnum(), nw=getnum(), expected=getnum();
    vector<Deck> decks(n);
    vector<int> stops(n);
    vector<array<Packet,4>> base(n);
    vector<Stats> stats(103);
    for (int k=0;k<n;k++) {
        stops[k]=getnum();
        read_exact(decks[k].data(),83);
        for (int j=0;j<4;j++) base[k][j]=tracks(decks[k],ct,j>=2?3:1,j%2);
    }
    for (int w=0;w<nw;w++) {
        int len=getnum();
        Byte expectedRows[96][58];
        if (expected) read_exact(expectedRows,96*58);
        for (int mode=0;mode<2;mode++) {
            Bank q[2];
            for (int k=0;k<83;k++) {
                read_exact(q[1][k].v+1,82);
                for (int j=1;j<=82;j++) q[0][k].v[q[1][k].v[j]]=j;
            }
            for (int h=0;h<n;h++) {
                int stop=stops[h];
                if (stop>=100 && w>=12) continue;
                int group=stop>=100?stop-97:stop==9?0:stop==82?1:2;
                for (int inv=0;inv<2;inv++) for (int s=0;s<3;s++) for (int j=0;j<4;j++) {
                    int axis=mode*48+inv*24+s*8+(stop==9?0:4)+j;
                    bool audit=physical_all || !expected || (w%97==0 && (group<2 || stop==46 || stop==100));
                    scan(base[h][j],q[inv],s,len,stats[group],group,w,axis,stop,decks[h],ct,
                         (expected && group<2)?expectedRows[axis]:nullptr, audit);
                    if (stop==82 && w<12)
                        scan(base[h][j],q[inv],s,len,stats[102],102,w,axis,stop,decks[h],ct,nullptr,physical_all);
                }
            }
        }
        if (w%100==0) cerr<<w<<" words\n";
    }
    for (int i=0;i<int(stats.size());i++) if (stats[i].settings) stats[i].print(i);
}
