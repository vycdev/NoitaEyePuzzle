// Base conversion and erasure masks for replay.
struct GroupCode{unsigned char x[4];};
static GroupCode known[2][82][82][82];
static void fill_tables(){
    for(int s=0;s<2;s++)
    for(int a=0;a<82;a++)for(int b=0;b<82;b++)for(int c=0;c<82;c++){
        int block[3]={a,b,c},u=0;
        for(int i=0;i<3;i++)u=81*u+(block[s?2-i:i]%81);
        for(int j=0;j<4;j++){
            int k=s?j:3-j;
            bool lost=block[3*k/4]==81 || block[(3*k+2)/4]==81;
            known[s][a][b][c].x[k]=lost?27:u%27;
            u/=27;
        }
    }
}
struct Replay{
    int side=0;
    vector<array<int,4>> seq;
    uint64_t count=0;
    int maximum=0;
    void add(const vector<int> &r,int){
        for(int j=0;j<int(r.size());j+=3){
            int n=min(3,int(r.size())-j);
            seq.push_back({r[j],n<2?82:r[j+1],n<3?82:r[j+2],4*n/3});
        }
    }
    __attribute__((noinline)) void check(const int* code,const int*,const unsigned*){
        int y[83]{},h[28]{};
        copy(code,code+82,y);
        for(auto g:seq){
            auto& w=known[side][y[g[0]]][y[g[1]]][y[g[2]]];
            for(int j=0;j<g[3];j++)h[w.x[j]]++;
        }
        *max_element(h,h+27)+=h[27];
        int ordered=0;
        for(int j=0;j<27;j++)ordered+=h[j]*(h[j]-1);
        maximum=max(maximum,ordered);
        count++;
    }
    void report(){
        cout<<count<<" "<<maximum<<"\n";
    }
};
