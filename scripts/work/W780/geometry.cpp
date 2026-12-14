#define RELAX
#define OVERLAP
#define CONDITION
#define main original_fast_main
#include "fast.cpp"
#undef main

struct Span {int a,b;};
struct Group {int start,end,repeat,conflict,n;};
Group group(int p,int q,int offset) {
    // At right endpoint i, the nearest previous conflicting partner
    // determines whether a left endpoint has to advance.
    vector<Span> active;
    vector<vector<Span>> groups;
    int a=max(21,21-offset), end=min(len[p],len[q]-offset);
    int lastX[83]={},lastY[83]={};
    int literals[144]={};
    int prev[144]={};
    for (int i=a;i<=end+1;i++) {
        int left=i;
        if(i<=end) {
            int x=ct[p][i], y=ct[q][i+offset];
            int b=lastX[x],c=lastY[y];
            prev[i]=b;
            left=b==c?a:max(a,1+max(b,c));
            lastX[x]=lastY[y]=i;
            literals[i]=literals[i-1]+(x==y);
        }
        if(left>a) {
            if (i-a>=24 && 4*(literals[i-1]-literals[a-1])<=i-a) {
                int n=0;
                for(int j=a;j<i;j++) n+=prev[j]>=a;
                if(n>=3) {
                    if(groups.empty() || groups.back().back().b<=a) groups.push_back({});
                    groups.back().push_back({a,i});
                }
            }
            a=left;
        }
    }
    assert(groups.size());
    auto u=max_element(groups.begin(),groups.end(),[](auto& l,auto& r){return l.size()<r.size();});
    int first=u->front().a,last=u->back().b;
    int repeat=0,conflict=0;
    for(int j=first;j<last;j++) {
        for(auto w:*u) if(prev[j]>=w.a && j<w.b) {repeat++;break;}
        for(int k=first;k<j;k++)
            conflict+=((ct[p][j]==ct[p][k])!=(ct[q][j+offset]==ct[q][k+offset]));
    }
    if(p==7) {first-=3;last-=3;}
    return Group{first,last,repeat,conflict,int(u->size())};
}

int main(int argc,char **argv) {
    assert(argc==7);
    read_input(argv[1]);
    ifstream b(argv[2],ios::binary);
    book.assign(istreambuf_iterator<char>(b),istreambuf_iterator<char>());
    gen.seed(stoull(argv[3]));
    activity=stoi(argv[4])/25;
    int n=stoi(argv[5]);
    bool filter=stoi(argv[6]);
    int kept=0;
    for(int i=0;i<n;i++) {
        auto &pl=sample_text();
        sample_key();
        if(filter && !matches()) continue;
        encrypt();
        int e[]={excess(6,7,3),excess(6,8,1),excess(7,8,-2)};
        sort(e,e+3);
        if(e[0]<1 || e[1]<2 || e[2]<3) continue;
        auto a=group(6,7,3),d=group(6,8,1),f=group(7,8,-2);
        int counts[]={a.n,d.n,f.n};
        sort(counts,counts+3);
        for(int j=0;j<3;j++) assert(counts[j]==1+e[j]);
        Record r=score(pl.k[2]);
        if(filter) assert(r.mask1==MASK1 && r.mask2==MASK2 && r.moved==13);
        int values[]={a.end-a.start+d.end-d.start+f.end-f.start,
            max(0,min({a.end,d.end,f.end})-max({a.start,d.start,f.start})),
            a.repeat+d.repeat+f.repeat,a.conflict+d.conflict+f.conflict,
            counts[0],counts[1],counts[2],r.s2};
        fwrite(values,sizeof(int),8,stdout);
        if(kept++<20)
            for(int p=0;p<9;p++) fwrite(ct[p]+1,1,len[p],stdout);
    }
    return 0;
}
