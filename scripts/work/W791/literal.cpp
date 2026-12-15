// Greedy literal banks, forced prefixes and independent forward replay.
// Input is a stream of packets from run.py. All indices are zero-based.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;
constexpr int N=83;
using Deck=array<unsigned char,N>;
using Log=vector<pair<int,int>>;
Deck I;
struct Moves {
    Deck pos[N], gather[N];
    Moves(Log log) {
        Deck full=I;
        for(auto [i,j]:log) swap(full[i],full[j]);
        gather[0]=full;
        for(int p=0;p<N-1;p++){
            auto [i,j]=log[p];
            int x=i,y=j;
            for(int q=p+1;q<N-1;q++){
                auto [a,b]=log[q];
                if(x==a || x==b) x^=a^b;
                if(y==a || y==b) y^=a^b;
            }
            gather[i]=full;
            swap(gather[i][x],gather[i][y]);
        }
        // Physical card positions from replay without exchange k.
        for(int k=0;k<N;k++){
            Deck d=I;
            for(auto [i,j]:log) if(i!=k) swap(d[i],d[j]);
            for(int r:I) pos[k][d[r]]=r;
            for(int r:I) assert(gather[k][pos[k][r]]==r);
        }
    }
};
struct Menu {
    int lang,word,odd;
    vector<int> key,marks;
};
struct Summary {
    long long total=0,complete=0,all=0,prefix=0,first=0,longest=0,shortest=N;
    array<long long,150> stopped{};
    array<long long,31> fill{};
    array<long long,9> panelmax{},outside{},whole{};
};
template<class T> void show(const T& xs){
    for(auto x:xs) cout<<" "<<x;
}
struct Packet {
    string name;
    Deck d,where;
    vector<int> rows[9];
    int known[7];  // rev, sign, intercept, start, lang, keyword, odd
    int frame;
    void read(){
        cin>>name>>frame;
        for(int &x:known) cin>>x;
        for(int r:I){
            int x; cin>>x;
            d[r]=x; where[x]=r;
        }
        for(auto &row:rows){
            int len;cin>>len;
            row.resize(len);
            for(int &g:row) cin>>g;
        }
        assert(cin.good());
    }
};
int main(){
    for(int r=0;r<N;r++) I[r]=r;
    Log log;
    for(int i=82;i>0;i--){
        int j;cin>>j; log.emplace_back(i,j);
    }
    vector<Moves> moves;
    moves.emplace_back(log);
    reverse(log.begin(),log.end());
    moves.emplace_back(log);
    set<Deck> distinct;
    for(auto &m:moves) for(auto u:m.gather) distinct.insert(u);
    assert(distinct.size()==164);
    vector<Menu> menus;
    for(int l=0;l<2;l++) for(int w=0;w<8;w++) for(int odd:{0,1}){
        Menu m{l,w,odd,{},{}};
        for(int i=0;i<(l?30:27);i++){
            int x; cin>>x; m.key.push_back(x);
        }
        int count;cin>>count;
        for(int i=0;i<(l?30:27);i++) m.marks.push_back(odd?i%2:i<count);
        menus.push_back(m);
    }
    int count;cin>>count;
    while(count--){
        Packet p;
        p.read();
        double begin=double(clock())/CLOCKS_PER_SEC;
        Summary stats[2][2][2][2];
        set<string> aliases;
        int confirmed=0;
        for(int rev:{0,1}) for(int a:{1,-1}) for(int b:I){
            if(p.frame && (rev!=p.known[0] || a!=p.known[1] || b!=p.known[2])) continue;
            const Moves &m=moves[rev];
            Deck index;
            for(int r:I) index[r]=(a*r+b+N)%N;
            for(auto &key:menus) for(int start:I){
                if(p.frame && (start!=p.known[3] || key.lang!=p.known[4] ||
                    key.word!=p.known[5] || key.odd!=p.known[6])) continue;
                int size=key.key.size();
                Deck used{},forbid{},letter{},slot{},skip{};
                int n=0;
                for(int h=0;h<N && n<size;h++){
                    int r=p.d[(start+h)%N],k=index[r]*key.marks[n],z=m.pos[k][r];
                    if(forbid[r] || used[z] || z==r) continue;
                    used[r]=forbid[z]=1;
                    letter[r]=key.key[n];
                    slot[key.key[n]]=r;
                    skip[r]=k;
                    n++;
                }
                // Independent greedy check with the other representation.
                // u_j(r) != j for every old reader j and u_r(j) != r.
                int filled=0;
                int cursor=start;
                for(int h=0;h<N && filled<size;h++){
                    int r=p.d[cursor]; if(++cursor==N) cursor=0;
                    int k=key.marks[filled]? (a*r+b+N)%N:0;
                    bool good=m.gather[k][r]!=r;
                    for(int i=0;good && i<filled;i++){
                        int j=slot[key.key[i]],q=key.marks[i]? (a*j+b+N)%N:0;
                        good=m.gather[k][j]!=r && m.gather[q][r]!=j;
                    }
                    if(good){
                        assert(filled<n && slot[key.key[filled]]==r && skip[r]==k);
                        filled++;
                    }
                }
                assert(filled==n);
                if(n==size){
                    string sig(1,rev);
                    for(int i=0;i<n;i++){
                        int r=slot[i],k=skip[r];
                        sig.push_back(r); sig.push_back(k==5?0:k);
                    }
                    aliases.insert(sig);
                }
                for(int frame:{1,3}){
                    if(p.frame && frame!=p.frame) continue;
                    Summary &s=stats[frame/2][key.lang][rev][key.odd];
                    s.total++; s.fill[n]++; s.shortest=min(s.shortest,(long long)n);
                    if(n!=size) continue;
                    s.complete++;
                    int done=0;
                    for(int h=0;h<9;h++){
                        auto &row=p.rows[h];
                        Deck d=p.d;
                        vector<int> replay(row.begin(),row.begin()+frame);
                        vector<int> decoded,history;
                        for(int t=frame;t<(int)row.size();t++){
                            int r=p.where[row[t]];
                            for(int k:history) r=m.pos[k][r];
                            assert(d[r]==row[t]);
                            if(!used[r]){
                                for(int j=0;j<size;j++) assert(d[slot[j]]!=row[t]);
                                break;
                            }
                            int ch=letter[r];
                            decoded.push_back(ch);
                            history.push_back(skip[r]);
                            int j=slot[ch];
                            replay.push_back(d[j]);
                            int rank=find(key.key.begin(),key.key.end(),ch)-key.key.begin();
                            auto &u=m.gather[key.marks[rank]? (a*j+b+N)%N:0];
                            Deck next;
                            for(int col:I) next[col]=d[u[col]];
                            d=next;
                        }
                        assert(equal(replay.begin(),replay.end(),row.begin()));
                        long long len=decoded.size();
                        s.prefix+=len; s.longest=max(s.longest,len);
                        s.panelmax[h]=max(s.panelmax[h],len);
                        if(len==0){s.first++;s.outside[h]++;}
                        if(replay.size()==row.size()){
                            done++; s.whole[h]++;
                            cout<<"P "<<p.name<<" "<<frame<<" "<<rev<<" "<<a<<" "<<b<<" "<<start<<" "
                                <<key.lang<<" "<<key.word<<" "<<key.odd<<" "<<h;
                            show(decoded); cout<<"\n";
                        }else s.stopped[len]++;
                    }
                    if(done==9){s.all++;confirmed++;}
                }
            }
            if(double(clock())/CLOCKS_PER_SEC>=1500) return 2;
        }
        if(p.frame) assert(confirmed==1);
        for(int f:{0,1}) for(int l:{0,1}) for(int r:{0,1}) for(int o:{0,1}){
            auto &s=stats[f][l][r][o];
            if(!s.total) continue;
            cout<<"S "<<p.name<<" "<<2*f+1<<" "<<l<<" "<<r<<" "<<o<<" "<<s.total<<" "
                <<s.complete<<" "<<s.all<<" "<<s.prefix<<" "<<s.first<<" "<<s.longest<<" "<<s.shortest;
            show(s.panelmax);show(s.outside);show(s.whole);show(s.fill);show(s.stopped);
            cout<<"\n";
        }
        cout<<"A "<<p.name<<" "<<aliases.size()<<" "<<double(clock())/CLOCKS_PER_SEC-begin<<endl;
    }
}
