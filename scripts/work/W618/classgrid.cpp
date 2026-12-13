#define CUT_LIBRARY
#include "classes.cpp"
// Independent support calculation by scalar grid traversal for every allowed cut.
struct Grid{
    signed char memo[41][41];
    int a[41],b[41];Set *d,*out;const int* x;
    bool visit(int i,int j){
        if(!i && !j)return true;
        auto& m=memo[i][j];if(m!=-1)return m;
        Set z=1u<<x[i+j-1];m=0;
        if(i && (d[a[i-1]]&z) && visit(i-1,j)){
            out[a[i-1]]|=z;m=1;
        }
        if(j && (d[b[j-1]]&z) && visit(i,j-1)){
            out[b[j-1]]|=z;m=1;
        }
        return m;
    }
    bool check(const Line& line,Set* allow,Set* letters,const Bits* masks){
        x=line.x.data();d=allow;out=letters;int n=line.n;
        fill_n(out,n,0u);bool any=false;
        for(int p=0;p<4;p++)for(Bits z=masks[p];z;z&=z-1){
            int k=__builtin_ctzll(z);
            for(int j=0;j<k;j++)a[j]=(p&1)?k-1-j:j;
            for(int j=0;j<n-k;j++)b[j]=(p&2)?n-1-j:k+j;
            memset(memo,-1,sizeof(memo[0])*(k+1));
            any|=visit(k,n-k);
        }
        return any;
    }
};
struct Range{
    int off,len,priority,index;
};
struct Window{
    const CBook& book;const vector<Line>& lines;
    Window(const CBook& b,const vector<Line>& v):book(b),lines(v){}
    bool check(const Repeat& q,int s){
        Cuts c;assert(c.build(book,q,s));
        Set possible[83];fill_n(possible,83,~0u);
        int m=q.x.size();Range order[12];
        int off=-book.cols[s];
        for(int i=0;i<c.n;i++){
            int n=lines[c.base+i].n;
            int k=0;
            for(int a=0;a<4;a++)k+=__builtin_popcountll(c.valid[i][a]);
            order[i]={off,n,k,i};
            for(int t=max(0,off);t<min(m,off+n);t++)
                if(!(possible[q.x[t]]&=lines[c.base+i].inventory))return false;
            off+=n;
        }
        sort(order,order+c.n,[](Range a,Range b){return a.priority<b.priority;});
        bool change;
        do{
            change=false;
            for(int j=0;j<c.n;j++){
                auto r=order[j];Set d[41],out[41];int i=r.index;
                for(int t=0;t<r.len;t++){
                    int u=t+r.off;
                    d[t]=(u<0||u>=m||q.freq[q.x[u]]==1)?~0u:possible[q.x[u]];
                }
#ifdef CHECK
                Grid g;
                if(!g.check(lines[c.base+i],d,out,c.valid[i]))return false;
#else
                if(!lines[c.base+i].support(d,out,c.valid[i]))return false;
#endif
                for(int t=0;t<r.len;t++)if(d[t]!=~0u){
                    Set& z=possible[q.x[t+r.off]];Set old=z;
                    z&=out[t];if(!z)return false;
                    change|=old!=z;
                }
            }
        }while(change);
        return true;
    }
};
#ifndef GRID_LIBRARY
int main(int argc,char** argv){
    assert(argc==2);ifstream inputs(argv[1]);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vowel=readrow();vector<Repeat> qs;
    for(int p=0;p<9;p++)qs.emplace_back(readrow());
    int cases;cin>>cases;
    while(cases--){readrow();readrow();int s;cin>>s;}
    for(int r=0;r<100;r++){
        CBook b;vector<Line> lines;int count;cin>>count;b.lines.reserve(count);Row plant;
        while(count--){
            Row x=readrow();b.add(x);lines.emplace_back(x);
            Row rails[2];for(int v:x)rails[(v*7+count)%5<2].push_back(v);
            for(int a=0;a<2;a++)if(count>>a&1)reverse(rails[a].begin(),rails[a].end());
            for(auto& row:rails)plant.insert(plant.end(),row.begin(),row.end());
        }
        int start=r%3==0?0:r%3==1?int(plant.size())/2:int(plant.size())-135;
        Window w(b,lines);
        assert(w.check(Repeat(Row(plant.begin()+start,plant.begin()+start+135)),start));
        while(true){
            int id,p,s;inputs>>id>>p>>s;assert(inputs && id==r);
            if(p<0)break;
            if(w.check(qs[p],s))cout<<r<<" "<<p<<" "<<s<<"\n";
        }
        cout<<r<<" -1 -1\n";cout.flush();
    }
}
#endif
