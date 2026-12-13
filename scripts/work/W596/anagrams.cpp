#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;
using V=vector<int>;
using Book=vector<V>;
using Words=vector<string>;
const Words A={"YOU","HAVE","ANGERED","THE","GODS"}, B={"THE","GODS","ARE","VERY","CURIOUS"};

struct Hit { int panel,at; string printed,pattern; };
struct Scanner {
    int fw[128],rv[83];
    Words words;
    bool spaced;
    int wanted;
    vector<Hit> hits;
    Scanner(Words w,bool s):words(w),spaced(s) {
        fill_n(fw,128,-1);fill_n(rv,83,-1);
        wanted=s?25:21;
        for(auto& word:words)sort(word.begin(),word.end());
    }
    void visit(const V& x,int p,int i,int level,string& raw,string& pat){
        if(level==int(words.size())){
            hits.push_back({p,i,raw,pat});
            return;
        }
        auto& w=words[level];
        do {
            size_t before=pat.size();
            int added[9],n=0;
            bool ok=true;
            for(int j=0;j<int(w.size())+(spaced && level!=4);j++){
                char c=j==int(w.size())?'_':w[j];
                if(!pat.empty() && pat.back()==c)c=tolower(c);
                int y=x[i+pat.size()];
                if(fw[int(c)]==-1 && rv[y]==-1){
                    fw[int(c)]=y;rv[y]=c;
                    added[n++]=c;
                } else if(fw[int(c)]!=y || rv[y]!=c){ok=false;break;}
                pat+=c;
            }
            if(ok){
                raw+=w;
                visit(x,p,i,level+1,raw,pat);
                raw.resize(raw.size()-w.size());
            }
            for(int j=0;j<n;j++){
                int c=added[j];rv[fw[c]]=-1;fw[c]=-1;
            }
            pat.resize(before);
        }while(next_permutation(w.begin(),w.end()));
    }
    void run(const Book& xs){
        string raw,pat;
        for(int p=0;p<int(xs.size());p++)
            for(int i=1;i+wanted<=int(xs[p].size());i++)visit(xs[p],p,i,0,raw,pat);
    }
};

// Independent enumeration by last occurrence codes. Only a coarse first
// 32-bit signature is needed for indexing. Compare all pairs on collisions.
template<class T> unsigned sig(const T& t){
    unsigned z=0;
    int last[128]{};
    for(int j=0;j<int(t.size());j++){
        z=z*131+last[int(t[j])];last[int(t[j])]=j+1;
    }
    return z;
}
struct Replay {
    map<unsigned,vector<V>> target;
    long long tested=0,total=0;
    void enumerate(Words& words,int k,string& buf,bool space){
        if(k==int(words.size())){
            tested++;
            auto it=target.find(sig(buf));
            if(it!=target.end()){
                for(auto& v:it->second){
                    bool good=true;
                    for(int i=0;i<int(v.size());i++)for(int j=0;j<i;j++)
                        if((v[i]==v[j])!=(buf[i]==buf[j]))good=false;
                    total+=good;
                }
            }
            return;
        }
        auto& w=words[k];
        int n=buf.size();
        do {
            if(space && n)buf+='_';
            for(char c:w){
                if(!buf.empty() && buf.back()==c)buf+=tolower(c);
                else buf+=c;
            }
            enumerate(words,k+1,buf,space);
            buf.resize(n);
        }while(next_permutation(w.begin(),w.end()));
    }
    void run(const Book& xs,Words words,bool space){
        int n=space?25:21;
        for(auto& row:xs)for(int j=1;j+n<=int(row.size());j++){
            V y(row.begin()+j,row.begin()+j+n);
            target[sig(y)].push_back(y);
        }
        for(auto& w:words)sort(w.begin(),w.end());
        string buf;
        enumerate(words,0,buf,space);
    }
};
int main(){
    auto start=chrono::steady_clock::now();
    Book xs(9);
    for(auto& row:xs){int n;cin>>n;row.resize(n);for(int& c:row)cin>>c;}
    // Within-word adjacent E and U, and doubles straddling a boundary.
    for(auto w:{A,B})for(bool space:{false,true}){
        Words control=w==A?Words{"OYU","HEVA","ANGEERD","THE","GODS"}:
                           Words{"THE","GODS","AER","RYEV","CUURIOS"};
        string raw,pat;
        V wire={66};
        map<char,int> codes;
        for(auto word:control){
            if(space && !raw.empty())pat+='_';
            raw+=word;
            for(char c:word)pat+=(!pat.empty() && c==pat.back())?char(tolower(c)):c;
        }
        for(char c:pat){
            if(!codes.count(c))codes[c]=codes.size();
            wire.push_back(codes[c]);
        }
        Scanner test(w,space);test.run({wire});
        assert(any_of(test.hits.begin(),test.hits.end(),[&](Hit h){return h.printed==raw && h.pattern==pat;}));
        Scanner local(w,space);local.run(xs);
        cout<<(w==A?"A":"B")<<" "<<space<<" "<<local.hits.size()<<"\n";
        for(auto& h:local.hits)cout<<h.panel<<" "<<h.at<<" "<<h.printed<<" "<<h.pattern<<"\n";
        if(w==A){
            Replay other;other.run(xs,w,space);
            assert(other.total==int(local.hits.size()));
            cout<<"checked "<<other.tested<<" A spellings: "<<other.total<<" hits\n";
        } else {
            w.pop_back();
            Scanner training(w,space);training.run(xs);
            cout<<"training "<<space<<" "<<training.hits.size()<<"\n";
            for(auto& h:training.hits)cout<<h.panel<<" "<<h.at<<" "<<h.printed<<" "<<h.pattern<<"\n";
            w=B;
        }
        cout<<flush;
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" seconds\n";
}
