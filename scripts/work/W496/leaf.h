#include <bitset>
#include <cstring>
// Packed blocks are big-endian byte strings for Python bitsets. Population
// counts and OR are independent of host byte order.
constexpr int L=272;
double time_limit;
uint64_t discrepancy[N][N][L];
int offsets[13],sizes[12],all_size;
long long leaves=0;
bool reverse_ties=false;
void read_data(){
    reverse_ties=getchar()=='R';
    for(int p=0;p<12;++p){
        int l=getchar(),h=getchar();
        sizes[p]=l+256*h;
        assert(sizes[p]>0);
        all_size+=sizes[p];
        offsets[p+1]=offsets[p]+(sizes[p]+63)/64;
    }
    assert(offsets[12]<=L);
    for(int i=0;i<N;++i)for(int j=i+1;j<N;++j)
        assert(fread(discrepancy[i][j],8,offsets[12],stdin)==size_t(offsets[12]));
}
bool reaches(const int *indices,int len){
    uint64_t out[L]={};
    for(int i=0;i<len;++i)for(int j=i+1;j<len;++j){
        auto row=discrepancy[min(indices[i],indices[j])][max(indices[i],indices[j])];
        for(int p=0;p<offsets[12];++p)out[p]|=row[p];
    }
    int good=0,total=0;
    for(int p=0;p<12;++p){
        int hits=0;
        for(int i=offsets[p];i<offsets[p+1];++i)hits+=__builtin_popcountll(out[i]);
        good+=10*hits>=9*sizes[p];
        total+=hits;
    }
    return good>=9&&10*total>=9*all_size;
}

bool grade(int len){
#ifdef FOURTEEN
    assert(len==14);
#else
    assert(len==13);
    fprintf(stderr,"set");
    for(int i=0;i<len;++i)fprintf(stderr," %d",path[i]);
    fprintf(stderr,"\n");
#endif
    ++leaves;
    return reaches(path,len);
}
bool possible_union(int level,const int *available,int size){
    int indices[N];
    copy(path,path+level,indices);
    copy(available,available+size,indices+level);
    return reaches(indices,level+size);
}
