// Independent convex clipping and forward rejection for the rounding family.
#include "region.hpp"
using namespace report;
using I=long long;
struct Rule {
    I s,c;  // s*x+y=c. s=-1 denotes the vertical x=0.
};
struct Vertex {
    I x,y,w; // (x/w,y/w), y measured in units of 1/p.
    Rule from;
    I sign(Rule h)const{return h.s*x+y-h.c*w;}
};
using Polygon=std::vector<Vertex>;
Vertex intersection(Rule a,Rule b,Rule from){
    if(a.s<0) return {0,b.c,1,from};
    if(a.s<b.s) std::swap(a,b);
    assert(a.s!=b.s);
    I x=a.c-b.c,w=a.s-b.s;
    assert(x>=0&&x<=w);
    return {x,b.c*w-b.s*x,w,from};
}
Polygon clip(const Polygon& old,Rule line,int side){
    Polygon out;
    auto prev=old.back().sign(line)*side;
    for(auto v:old){
        I here=v.sign(line)*side;
        if(prev>0 && here<0) out.push_back(intersection(v.from,line,v.from));
        if(prev<0 && here>0) out.push_back(intersection(v.from,line,line));
        if(prev<0 && !here) v.from=line;
        if(here>=0) out.push_back(v);
        prev=here;
    }
    assert(out.size()>=3);
    return out;
}
struct Move {Rule line;int base;};
std::vector<Move> op;
std::vector<int> active;
std::vector<Card> j;
std::vector<Perm> table[2];
Perm display[2],id;
void visit(Num tag){
    // Split choices specify just the j tape. Invert every permutation
    // using swaps in ascending order, then initialize the card positions.
    for(int r=0;r<=horizon;r++){
        Perm& d=table[1][r];
        d=id;
        for(int i=1;i<=82;i++) std::swap(d[i],d[j[r*82+82-i]]);
        for(int i=0;i<83;i++) table[0][r][d[i]]=i;
    }
    display[1]=table[1][0];
    enter(table[0][0],tag);
    if(control&&tag!=selected) return;
    for(int v=0;v<=1;v++){
        bool stopped=false;
        for(int k=1;k<=horizon;k++){
            maxrows=std::max(maxrows,k);
            int lookup[83]{},seen=0;
            bool last=false;
            for(int i=k;i>=1;i--){
                int t=table[v][i][0];
                last=t && !lookup[t];
                if(last){lookup[t]=i;++seen;}
            }
            if(!last||seen>37){
                stopped=true;break;
            }
            cut(v,k,seen);
            for(int dk=0;dk<2;dk++) for(int f:{1,3}) for(int m=0;m<9;m++){
                Perm pos=display[dk];
                int tokens[256],len=0,fail=-1;
                for(int idx=f;idx<int(data[m].size());idx++){
                    int site=pos[data[m][idx]],row=lookup[site];
                    if(!row){fail=site;break;}
                    tokens[len++]=row;
                    auto& move=table[1-v][row];
                    for(Card& x:pos) x=move[x];
                }
                result(tag,v,k,seen,dk,f,m,len,fail,tokens);
            }
        }
        cap+=!stopped;
    }
}
int classify(const Polygon& poly,Rule l){
    bool lo=false,hi=false;
    for(auto& v:poly){
        I s=v.sign(l);
        hi|=s>0;lo|=s<0;
    }
    assert(hi||lo);
    return lo?(hi?0:-1):1;
}
void branch(const Polygon& poly,int cursor,Num tag){
    for(;cursor<int(active.size());cursor++){
        int i=active[cursor];
        auto l=op[i].line;
        int how=classify(poly,l);
        j[i]=op[i].base+(how==1);
        if(how==1) tag^=hash(i+1);
        if(!how){
            branch(clip(poly,l,-1),cursor+1,tag);
            j[i]=op[i].base+1;
            branch(clip(poly,l,1),cursor+1,tag^hash(i+1));
            return;
        }
    }
    visit(tag);
}
int main(int argc,char**argv){
    init(argc,argv);
    for(int i=0;i<83;i++) id[i]=i;
    for(auto& v:table) v.resize(horizon+1);
    // Construct all rows from one continuous stream via Schrage reduction.
    I state=S;
    I back=1;
    for(I i=0;i<16807;i++) if((1+I(P)*i)%16807==0) back=(1+I(P)*i)/16807;
    assert(back*16807%P==1);
    for(int k=0;k<horizon*stride;k++) state=state*back%P;
    op.resize(samples);j.resize(samples);
    for(int k=horizon;k>=0;k--){
        for(int i=82;i>=(k?83-stride:1);i--){
            state=16807*(state%127773)-2836*(state/127773);
            if(state<=0) state+=P;
            if(!i) continue;
            I v=state*i;
            int base=int(v/P);
            op[82*k+82-i]={{state,I(base+1)*P-v},base};
        }
        if(k==1) assert(state==S);
    }
    assert(state==278659395);
    Polygon poly={{0,0,1,{-1,0}},{1,0,1,{0,0}},{0,P,1,{P,P}}};
    Num tag=0;
    display[0]=id;
    for(int i=0;i<9;i++){
        int label=data[8-i][0];
        int b=display[0][label]-op[i].base;
        assert(b==0||b==1);
        j[i]=b+op[i].base;
        if(b) tag^=hash(i+1);
        for(Card& v:display[0]){
            if(v==j[i]) v=82-i;
            else if(v==82-i) v=j[i];
        }
        int side=2*b-1;
        if(classify(poly,op[i].line)!=side)
            poly=clip(poly,op[i].line,side);
    }
    for(int k=9;k<samples;k++){
        int t=classify(poly,op[k].line);
        if(t==0) active.push_back(k);
        else {
            j[k]=op[k].base+(t==1);
            if(t==1) tag^=hash(k+1);
        }
    }
    branch(poly,0,tag);
    finish();
}
