// Rebuild intersections from each packet's list of failed predictions.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <vector>
int main(int argc,char**argv){
    int n,m;
    assert(fread(&n,4,1,stdin)==1&&fread(&m,4,1,stdin)==1);
    std::vector<uint32_t> counts(size_t(m)*m);
    std::vector<unsigned char> row(225);
    std::vector<int> a(m),b(m),vote(m),bad;
    for(int k=0;k<m;k++){
        a[k]=getchar();b[k]=getchar();vote[k]=getchar();
    }
    for(int i=0;i<n;i++){
        assert(fread(row.data(),1,225,stdin)==225);
        if(row[0]==255) continue;
        bad.clear();
        for(int k=0;k<m;k++)if((row[a[k]]==row[b[k]])!=vote[k])bad.push_back(k);
        for(int j:bad){
            auto *base=counts.data()+j*m;
            for(int k:bad){
                if(k>j)break;
                ++base[k];
            }
        }
    }
    assert(fwrite(counts.data(),4,counts.size(),stdout)==counts.size());
}
