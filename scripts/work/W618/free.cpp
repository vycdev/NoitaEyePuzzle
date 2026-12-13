#define GRID_LIBRARY
#include "classgrid.cpp"

struct Chain{
    Row id,col;vector<Line> lines;
    vector<array<Set,42>> mult;
    void add(Row x){
        array<Set,42> m={};int freq[32]={};
        for(int v:x){
            col.push_back(id.empty()||id.back()!=int(lines.size())?0:col.back()+1);
            id.push_back(lines.size());m[++freq[v]]|=1u<<v;
        }
        lines.emplace_back(x);mult.push_back(m);
    }
};
struct Whole{
    struct Piece{int h[41],length,index,score;Bits masks[4];};
    Piece pieces[12];int n,order[12];
    Set dom[84];
    bool initial(const Chain& b,const Repeat& q,int s){
        fill_n(dom,84,~0u);
        int start=b.id[s],off=-b.col[s],m=q.x.size();
        n=b.id[s+m-1]-start+1;assert(n<=12);
        for(int i=0;i<n;i++){
            int r=start+i;auto& line=b.lines[r];auto& row=pieces[i];
            order[i]=i;row.length=line.n;row.index=r;
            row.score=0;fill_n(row.masks,4,(1ull<<(line.n+1))-1);
            int counts[83]={};
            for(int j=0;j<line.n;j++){
                int t=off+j;
                int h=(t<0||t>=m||q.freq[q.x[t]]==1)?83:q.x[t];
                row.h[j]=h;
                if(h!=83){
                    int cnt=++counts[h];
                    row.score+=(cnt>1?12:1);
                    dom[h]&=b.mult[r][cnt];
                    if(!dom[h])return false;
                }
            }
            off+=line.n;
        }
        sort(order,order+n,[&](int i,int j){return pieces[i].score>pieces[j].score;});
        return true;
    }
    bool paths(const Line& line,const Piece& row,Set* d,Set* out){
#ifdef CHECK
        Grid g;
        return g.check(line,d,out,row.masks);
#else
        return line.support(d,out,row.masks);
#endif
    }
    bool same(const Line& line,const Piece& row,Set* d,Set* accum){
        Set out[41],e[41];if(!paths(line,row,d,out))return false;
        int split=-1,best=33;Set bits=0;
        for(int j=0;j<line.n;j++){
            int h=row.h[j];
            if(h==83){e[j]=~0u;continue;}
            e[j]=out[j];bool repeat=false;
            for(int i=0;i<line.n;i++)if(i!=j && row.h[i]==h){
                repeat=true;e[j]&=out[i];
            }
            if(!e[j])return false;
            int k=__builtin_popcount(e[j]);
            if(repeat && k<best && (k>1 || e[j]!=d[j])){split=h;best=k;bits=e[j];}
        }
        if(split<0){
            for(int i=0;i<line.n;i++)accum[i]|=e[i];
            return true;
        }
        bool ok=false;
        for(Set z=bits;z;z&=z-1){
            for(int j=0;j<line.n;j++)if(row.h[j]==split)e[j]=z&-z;
            ok|=same(line,row,e,accum);
        }
        return ok;
    }
    bool pass(const Chain& b,bool strong){
        bool change;
        do{
            change=false;
            for(int i=0;i<n;i++){
                auto& row=pieces[order[i]];
                if(!row.score)continue;
                auto& line=b.lines[row.index];
                Set d[41],out[41]={};
                for(int j=0;j<line.n;j++)d[j]=dom[row.h[j]];
                if(!(strong?same(line,row,d,out):paths(line,row,d,out)))return false;
                for(int j=0;j<line.n;j++)if(row.h[j]!=83){
                    auto& z=dom[row.h[j]];Set old=z;
                    z&=out[j];if(!z)return false;
                    change|=z!=old;
                }
            }
        }while(change);
        return true;
    }
    int check(const Chain& b,const Repeat& q,int s){
        if(!initial(b,q,s))return 0;
        if(!pass(b,false))return 1;
        if(!pass(b,true))return 2;
        return 3;
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vowel=readrow();vector<Repeat> qs;
    for(int p=0;p<9;p++)qs.emplace_back(readrow());
    int cases;cin>>cases;
    while(cases--){readrow();readrow();int s;cin>>s;}
    for(int r=0;r<100;r++){
        Chain b;int count;cin>>count;Row plant;
        while(count--){
            Row x=readrow();b.add(x);
            Row rails[2];int j=0;
            for(int v:x)rails[((j++*7+count)%11)<count%12].push_back(v);
            for(int a=0;a<2;a++)if(count>>a&1)reverse(rails[a].begin(),rails[a].end());
            for(auto& row:rails)plant.insert(plant.end(),row.begin(),row.end());
        }
        int start=r%3==0?0:r%3==1?int(plant.size())/2:int(plant.size())-135;
        Whole w;
        assert(w.check(b,Repeat(Row(plant.begin()+start,plant.begin()+start+135)),start)==3);
        auto& q=qs[4];int bins[4]={};Row residual;
        for(int s=0;s+int(q.x.size())<=int(b.id.size());s++){
            int k=w.check(b,q,s);bins[k]++;
            if(k>=2)residual.push_back(2*s+(k==3));
        }
        cout<<r;for(int z:bins)cout<<" "<<z;
        for(int z:residual)cout<<" "<<z;cout<<"\n";cout.flush();
    }
    assert(cin);
}
