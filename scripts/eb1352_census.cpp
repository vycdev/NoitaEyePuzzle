// Complete finite synthetic puzzle census. One worker, no search heuristic.
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Row = array<int, 9>;
struct Case {
    vector<vector<int>> ct;
    vector<vector<vector<int>>> lang;
    vector<vector<int>> crib;
};
int n, a, law;
vector<int> bank;
long long fact[10];

bool rowlegal(const Row& p, int x) {
    for (int r : bank) if ((p[r]+1)%n == bank[x]) return false;
    return true;
}
bool inlaw(const Row& p) {
    int moved=0, cycles=0; array<bool,9> seen{};
    for(int i=0;i<n;++i) {
        moved += p[i]!=i;
        if(!seen[i]) {
            ++cycles; int j=i;
            do { seen[j]=true; j=p[j]; } while(!seen[j]);
        }
    }
    return law==0 ? (n-cycles==0 || n-cycles==2) : moved<=4;
}
int main(int argc,char**argv) {
    if(argc!=3) return 2;
    const auto start=chrono::steady_clock::now();
    ifstream in(argv[1]); ofstream out(argv[2]);
    int messages, choices, fractions;
    in>>n>>a>>law>>messages>>choices>>fractions;
    if(a!=3 || n<6 || n>8) return 3;
    bank.resize(a);for(int&v:bank)in>>v;
    vector<int> lengths(messages);for(int&v:lengths)in>>v;
    vector<vector<vector<int>>> language(choices,vector<vector<int>>(messages));
    for(auto&candidate:language)for(int m=0;m<messages;++m) {
        candidate[m].resize(lengths[m]);for(int&v:candidate[m])in>>v;
    }
    vector<vector<vector<int>>> ciphertexts(2,vector<vector<int>>(messages));
    for(auto&ct:ciphertexts)for(int m=0;m<messages;++m) {
        ct[m].resize(lengths[m]);for(int&v:ct[m])in>>v;
    }
    vector<vector<vector<int>>> cribs(fractions,vector<vector<int>>(messages));
    for(auto&mask:cribs)for(int m=0;m<messages;++m) {
        mask[m].resize(lengths[m]);for(int&v:mask[m])in>>v;
    }
    if(!in) return 4;
    fact[0]=1;for(int i=1;i<=n;++i)fact[i]=fact[i-1]*i;
    Row identity{};iota(identity.begin(),identity.end(),0);
    vector<vector<Row>> options(a);options[0].push_back(identity);
    Row p=identity;
    do {
        if(inlaw(p))for(int j=1;j<a;++j)if(rowlegal(p,j))options[j].push_back(p);
    }while(next_permutation(p.begin(),p.begin()+n));
    vector<vector<unsigned long long>> count(2,vector<unsigned long long>(fractions));
    vector<vector<set<int>>> texts(2,vector<set<int>>(fractions));
    vector<vector<set<string>>> observable_keys(2,vector<set<string>>(fractions));
    vector<Row> key={identity, identity, identity};
    unsigned long long trials=0;
    for(const auto&p1:options[1])for(const auto&p2:options[2]) {
        key[1]=p1;key[2]=p2;
        for(int ti=0;ti<choices;++ti) {
            ++trials;
            // Abstract cards carry initial-position IDs; q is inferred exactly
            // from the physical emissions, with all unused-name completions.
            vector<vector<int>> pattern(messages);
            for(int m=0;m<messages;++m) {
                Row d=identity;
                for(int x:language[ti][m]) {
                    pattern[m].push_back(d[bank[x]]);
                    Row nd=d;
                    for(int r=0;r<n;++r)nd[r]=d[(key[x][r]+1)%n];
                    d=nd;
                }
            }
            for(int kind=0;kind<2;++kind) {
                array<array<bool,9>,3> queried{};
                Row q, inverse; q.fill(-1);inverse.fill(-1);
                bool ok=true;int used=0;
                for(int m=0;m<messages&&ok;++m)for(int t=0;t<lengths[m];++t) {
                    int x=pattern[m][t],y=ciphertexts[kind][m][t];
                    if((q[x]!=-1&&q[x]!=y)||(inverse[y]!=-1&&inverse[y]!=x)) {ok=false;break;}
                    if(q[x]==-1)++used;
                    q[x]=y;inverse[y]=x;
                }
                if(!ok)continue;
                // A diagnostic signature of the queried pull paths. Raw key
                // counts, not these signatures, determine the frozen verdict.
                string signature;for(int v:q)signature.push_back(char(v+1));
                for(int m=0;m<messages;++m) {
                    Row positions;positions.fill(-1);
                    for(int v=0;v<n;++v)if(q[v]!=-1)positions[q[v]]=v;
                    for(int t=0;t<lengths[m];++t) {
                        int x=language[ti][m][t];
                        if(positions[ciphertexts[kind][m][t]]!=bank[x])return 5;
                        Row push{};
                        for(int r=0;r<n;++r)push[(key[x][r]+1)%n]=r;
                        for(int v=0;v<n;++v)if(positions[v]!=-1) {
                            int r=push[positions[v]];
                            positions[v]=r;
                        }
                    }
                    for(int t=0;t<lengths[m];++t) {
                        int r=bank[language[ti][m][t]];
                        for(int u=t-1;u>=0;--u) {
                            int x=language[ti][m][u];
                            queried[x][r]=true;
                            r=(key[x][r]+1)%n;
                        }
                        if(q[r]!=ciphertexts[kind][m][t])return 7;
                    }
                }
                for(int x=0;x<a;++x)for(int r=0;r<n;++r) {
                    signature.push_back(char(queried[x][r]?key[x][r]+1:0));
                }
                for(int f=0;f<fractions;++f) {
                    bool agrees=true;
                    for(int m=0;m<messages;++m)for(int t=0;t<lengths[m];++t)
                        if(cribs[f][m][t]>=0 && cribs[f][m][t]!=language[ti][m][t])agrees=false;
                    if(agrees) {
                        count[kind][f]+=fact[n-used];texts[kind][f].insert(ti);
                        observable_keys[kind][f].insert(signature);
                    }
                }
            }
        }
        if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>290)return 6;
    }
    out<<"{\"status\":\"COMPLETE\",\"row_options\":["<<options[0].size()<<','<<options[1].size()<<','<<options[2].size()
       <<"],\"row_pair_text_trials\":"<<trials<<",\"all_keys\":"<<fact[n]*options[1].size()*options[2].size()<<",\"counts\":[";
    for(int kind=0;kind<2;++kind) {
        if(kind)out<<',';out<<'[';
        for(int f=0;f<fractions;++f) {
            if(f)out<<',';
            out<<"{\"keys\":"<<count[kind][f]<<",\"texts\":"<<texts[kind][f].size()<<",\"read_path_signatures\":"<<observable_keys[kind][f].size()<<'}';
        }
        out<<']';
    }
    out<<"],\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
