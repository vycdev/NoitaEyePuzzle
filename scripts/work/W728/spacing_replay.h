// Base conversion on all possible final and full blocks. For the wildcard
// certificate, take the union over all possible replacements (even different
// values at multiple 81s within one block).
using Mask=uint32_t;
struct Block {
    Mask letter[4]{};
};
static Block table[2][82][82][82];
static void fill_tables(){
    for(int low=0;low<2;low++){
        for(int a=0;a<81;a++)for(int b=0;b<81;b++)for(int c=0;c<81;c++){
            int u=low?a+81*b+6561*c:c+81*b+6561*a;
            Mask bits[4];
            for(int j=0;j<4;j++) {
                bits[low?j:3-j]=1u<<(u%27); u/=27;
            }
            for(int x:{a,81})for(int y:{b,81})for(int z:{c,81}){
                Block& block=table[low][x][y][z];
                for(int j=0;j<4;j++)block.letter[j]|=bits[j];
            }
        }
    }
}
struct Replay {
    int lengths[9]{},n=0,all=0,side=0;
    int input[500][3]{};
    int ceiling[2]{},floor[2]={10000,10000};
    long long admitted=0,both[2]{};
    void add(const vector<int> &r,int panel){
        lengths[panel]=4*r.size()/3;
        all+=lengths[panel];
        for(size_t t=0;t<r.size();t+=3){
            for(int k=0;k<3;k++)input[n][k]=(t+k<r.size()?r[t+k]:82);
            n++;
        }
    }
    template<bool wild> bool measure(const int* code,bool* ok){
        int count[27]{},longest[27]{};
        unsigned banned=0;
        int idx=0;
        for(int panel=0;panel<9;panel++){
            int prev[27];fill(prev,prev+27,-1);
            Mask previous=0;
            int len=lengths[panel];
            for(int j=0;j<len;j+=4){
                auto* a=input[idx++];
                const Block &block=table[side][code[a[0]]][code[a[1]]][code[a[2]]];
                for(int k=0;k<4&&j+k<len;k++){
                    Mask m=block.letter[k];
                    if(!wild || __builtin_popcount(m)==1){
                        banned|=previous&m;
                        previous=m;
                    }else previous=0;
                    while(m){
                        int i=31-__builtin_clz(m);
                        longest[i]=max(longest[i],j+k-1-prev[i]);
                        prev[i]=j+k;
                        count[i]++;
                        m^=1u<<i;
                    }
                }
            }
            for(int i=0;i<27;i++)longest[i]=max(longest[i],len-1-prev[i]);
        }
        for(int z=0;z<2;z++){
            int max_n=0,min_d=10000;
            bool joint=false;
            for(int r=0;r<27;r++){
                if(z && (banned&(1u<<r)))continue;
                max_n=max(max_n,count[r]);min_d=min(min_d,longest[r]);
                joint|=count[r]>=(all+9)/10 && longest[r]<=40;
            }
            if(wild){
                if(joint || max_n>ceiling[z] || min_d<floor[z])return true;
            }else{
                ceiling[z]=max(ceiling[z],max_n);
                floor[z]=min(floor[z],min_d);
                ok[z]|=joint;
            }
        }
        return false;
    }
    __attribute__((noinline)) void check(const int* code,const int* rank,const unsigned* permitted){
        int row[83]{};
        copy(code,code+82,row);
        bool ok[2]{};
        admitted++;
        if(measure<true>(row,ok)){
            for(int v=80;v>=0;v--) if(permitted[v]){
                row[rank[81]]=v;
                measure<false>(row,ok);
            }
            for(int z=0;z<2;z++)both[z]+=ok[z];
        }
    }
    void report(){
        cout<<admitted;
        for(int z=0;z<2;z++)cout<<" "<<ceiling[z]<<" "<<floor[z]<<" "<<both[z];
        cout<<"\n";
    }
};
