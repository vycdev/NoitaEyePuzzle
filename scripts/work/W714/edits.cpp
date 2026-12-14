#include "alignment.hpp"
bool join(Record &a,Record &b,Budget &budget,int width,bool audit){
    if(a.rows.empty() || b.rows.empty()) return false;
    if(!audit) {
        Directory index(b.rows);
        for(auto &x:a.rows) if(index.query(x,[&](const Hit &y){
            budget.join();
            assert(mergeable(x.key,y.key));
            return ok(mask(x.key,a.extra[x.off]),mask(y.key,b.extra[y.off]),width);
        })) return true;
        return false;
    }
    Group first,second;
    unordered_map<const Code*,int> hidden;
    for(auto &x:a.rows) {first.push_back(&x.key);hidden[&x.key]=a.extra[x.off];}
    for(auto &x:b.rows) {second.push_back(&x.key);hidden[&x.key]=b.extra[x.off];}
    Divide cert{budget};
    cert.extra=[&](const Code *x,const Code *y){
        int seen[83]={},distinct=0;
        for(auto p:{x,y}) for(int c=0;c<=30;++c) {
            int v=c==30?hidden.at(p):(*p)[c];
            if(!v) continue;
            if(seen[v/2] && seen[v/2]!=v) return false;
            distinct+=!seen[v/2];
            seen[v/2]=v;
        }
        return distinct<=width;
    };
    return cert.cross(first,second);
}

void report(int l,int c,Record &a,Record &b,Budget &budget,int width,bool audit){
    bool yes=join(a,b,budget,width,audit);
    cout<<l<<' '<<c<<' '<<budget.visits<<' '<<budget.joins<<' '<<yes;
    a.show(); b.show(); cout<<endl;
}
int main(int argc,char **argv){
    assert(argc==3);
    int audit=stoi(argv[1]);
    auto menu=settings();
    if(stoi(argv[2])) {
        int l,c,m,n,sep,avail;
        string source,a,b;
        while(cin>>l>>c>>m>>n>>sep>>avail>>source>>a>>b) {
            Text x,y,txt;
            for(auto v:source) txt.push_back(v-'A');
            for(auto v:a) x.push_back(v-'!');
            for(auto v:b) y.push_back(v-'!');
            Record r,t;
            Budget budget;
            Engine(Index(txt,m,sep,avail,audit),menu[c],x,budget,r);
            Engine(Index(txt,n,sep,avail,audit),menu[c],y,budget,t);
            report(l,c,r,t,budget,sep+1,audit);
        }
    } else for(int l=0;l<2;++l) {
        auto book=readtext(lang[l]);
        Record data[2][12];
        Budget budget[12];
        for(int p=0;p<2;++p) {
            Index index(book,p?20:24,spaceCode[l],64,audit);
            for(int c=0;c<12;++c)
                Engine(index,menu[c],excerpt(c,p),budget[c],data[p][c]);
        }
        for(int c=0;c<12;++c) report(l,c,data[0][c],data[1][c],budget[c],spaceCode[l]+1,audit);
    }
}
