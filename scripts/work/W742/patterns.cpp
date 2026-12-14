// Follow-up 12. Clock classes may be of unequal size. Restrict joins by
// same-class name consistency with a dense transposed posting index.
#include "period.cpp"
#include <vector>
#include <ctime>

using Word=uint64_t;
struct Record {
    int pos;
    uint16_t code[64];
};
inline Word mix(Word u){
    u^=u>>30;u*=0xbf58476d1ce4e5b9ULL;
    u^=u>>27;u*=0x94d049bb133111ebULL;
    return u^(u>>31);
}

extern "C" int pattern(int n,int A,const B* data,const int *idx,int num,int t,int p,
         const B *cl,const B *y1,const B *y2,int alt,Word *stat,int cap,double seconds){
    auto start=clock();
    int sz[16]={},group[16][64],order[64];
    for(int i=0;i<t;i++)group[cl[i]][sz[cl[i]]++]=i;
    int tail=0;
    for(int c=0;c<p;c++)for(int j=0;j<sz[c];j++)order[tail++]=group[c][j];
    assert(tail==t&&t<=64&&p<=16&&A<=30);
    vector<Record> list[2];
    for(int h=0;h<2;h++){
        const B* y=h?y2:y1;
        int seen[16*82],owner[16*82];
        fill_n(seen,p*n,-1);
        for(int j=0;j<num;j++){
            const B *s=data+idx[j];
            bool pass=true;
            Record r;r.pos=idx[j];
            if(!alt){
                for(int l=0;l<t;l++){
                    int i=order[l];
                    int key=n*cl[i]+(y[i]+(i?s[i-1]:0))%n;
                    int x=s[i];
                    if(seen[key]==j&&owner[key]!=x){pass=false;break;}
                    seen[key]=j;owner[key]=x;
                    r.code[l]=key*A+x;
                }
            }else{
                for(int c=0,l=0;c<p&&pass;c++){
                    int z[64],letter[64];
                    for(int f=sz[c]-1;f>=0;--f){
                        int i=group[c][f];
                        int curr=(y[i]+(i?s[i-1]:0))%n;
                        z[f]=curr;letter[f]=s[i];
                        for(int v=sz[c]-1;v>f;--v)
                            if(curr==z[v]&&s[i]!=letter[v]){pass=false;break;}
                        if(!pass)break;
                        r.code[l++]=(n*c+curr)*A+s[i];
                    }
                }
            }
            if(pass){
                list[h].push_back(r);
                stat[2+h]+=mix(idx[j]);
            }
        }
        stat[h]=list[h].size();
    }
    auto &left=list[alt],&right=list[1-alt];
    if(left.empty()||right.empty())return 0;
    int width=(right.size()+63)/64;
    vector<Word> by(n*p*A*width),occ(n*p*width);
    for(size_t j=0;j<right.size();j++){
        Word bit=Word(1)<<(j%64);
        for(int l=0;l<t;l++){
            int u=right[j].code[l];
            by[u*width+j/64]|=bit;
            occ[(u/A)*width+j/64]|=bit;
        }
    }
    // Alternate route works with barred rows directly, computed as
    // disjoint unions of all other owners' postings.
    if(alt){
        for(int key=0;key<p*n;key++)for(int j=0;j<width;j++){
            Word all=0;
            for(int x=0;x<A;x++)all+=by[(key*A+x)*width+j];
            assert(all==occ[key*width+j]);
            for(int x=0;x<A;x++){
                Word &z=by[(key*A+x)*width+j];z=all-z;
            }
        }
    }
    int tested=0;
    for(auto &l:left){
        if((++tested&63)==0&&clock()-start>seconds*CLOCKS_PER_SEC)return -2;
        for(int w=0;w<width;w++){
            Word live=~Word(0);
            if(w==width-1&&right.size()%64)live=(Word(1)<<(right.size()%64))-1;
            for(int i=0;i<t&&live;i++){
                int u=l.code[i];
                live&=~(by[u*width+w]^(alt?0:occ[(u/A)*width+w]));
            }
            for(;live;live&=live-1){
                Record& r=right[64*w+__builtin_ctzll(live)];
                if(++stat[4]>Word(cap))return -1;
                int a=alt?r.pos:l.pos,b=alt?l.pos:r.pos;
                Eq e;e.n=n;e.p=p;e.all=one(n)-1;
                int check[16*82];fill_n(check,n*p,-1);
                for(int h=0;h<2;h++){
                    const B* s=data+(h?b:a);
                    const B* y=h?y2:y1;
                    for(int i=0;i<t;i++){
                        int j=i+h*t;
                        int z=(y[i]+(i?s[i-1]:0))%n;
                        int &x=check[cl[i]*n+z];
                        assert(x==-1||x==s[i]);x=s[i];
                        e.z[j]=z;e.name[j]=x;e.group[cl[i]][e.count[cl[i]]++]=j;
                    }
                }
                int score=e.classify(alt);
                stat[5+score]++;
                stat[8]+=mix((Word(a)<<32)+b+Word(score)*(Word(1)<<60));
                stat[9]+=(a==b);
            }
        }
    }
    return 0;
}
