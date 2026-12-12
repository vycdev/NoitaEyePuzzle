#define W513_LIBRARY
#include "compat.cpp"

bool interval(const Mask &rows){
    B inverse[83]={};
    for(int i=0;i<83;i++){
        for(B x=rows[i];x;x&=x-1)
            inverse[low(x)] |= bit(i);
    }
    for(int s=0;s<83;s++){
        B neighbors=0;
        for(int j=0;j<83;j++){
            neighbors|=inverse[(s+j)%83];
            if(neighbors==full) break;
            if(pop(neighbors)<j+1) return false;
        }
    }
    return true;
}
bool distanceCheck(const Mask &rows){
    for(int s=0;s<83;s++){
        int hist[83]={},slack=0;
        for(B x:rows) hist[low(spin(x,83-s))]++;
        for(int n:hist){
            slack+=n-1;
            if(slack<0) return false;
        }
    }
    return true;
}
struct Check{
    B cell[6][83][83],last[83];
    Mask a[6];
    int tot[3];
    bool second;
    void traverse(int r){
        if(r==5){
            B domain=full;
            for(int i=0;i<83 && domain;i++) domain &= add(a[4][i],last[i]);
            for(;domain;domain&=domain-1){
                int k=low(domain);
                B all=0;
                for(int i=0;i<83;i++){
                    a[5][i]=a[4][i]&cell[5][k][i];
                    assert(a[5][i]);
                    all|=a[5][i];
                }
                tot[0]++;
                if(all!=full) continue;
                tot[1]++;
                if(second?distanceCheck(a[5]):interval(a[5])) tot[2]++;
            }
            return;
        }
        for(int k=0;k<83;k++){
            int i=0;
            while(i<83 && (a[r][i]=a[r-1][i]&cell[r][k][i])) i++;
            if(i==83) traverse(r+1);
        }
    }
    void run(Table t,bool alt){
        second=alt;
        sort(t.begin(),t.end(),[](auto &x,auto &y){return weight(x)<weight(y);});
        for(int i=0;i<83;i++){
            if(alt) reverse(t[i].begin(),t[i].end());
            a[0][i]=t[i][0];
            last[i]=reflect(t[i][5]);
            for(int r=1;r<6;r++) for(int k=0;k<83;k++)
                cell[r][k][i]=spin(t[i][r],k);
        }
        traverse(1);
    }
} firstRoute[3],secondRoute[3];

int main(){
    for(int s=0;s<3;s++){
        int d,n;
        cin>>d>>n;
        B p=0;
        for(int i=0;i<n;i++){
            int c; cin>>c; p|=bit(c);
        }
        Table t(83,Block{full,full,full,full,full,full});
        for(int r=0;r<9;r++){
            int size; cin>>size;
            for(int j=0;j<size;j++){
                int x; cin>>x; t[x][j%6]&=spin(p,d*(j/6)%83);
            }
        }
        assert(cin);
        firstRoute[s].run(t,false);
        secondRoute[s].run(t,true);
        for(int i=0;i<3;i++){
            assert(firstRoute[s].tot[i]==secondRoute[s].tot[i]);
            cout<<firstRoute[s].tot[i]<<" ";
        }
        cout<<endl;
    }
    int checks; cin>>checks;
    while(checks--){
        Mask m{};
        for(int i=0;i<83;i++){
            int n; cin>>n;
            while(n--){int j; cin>>j; m[i]|=bit(j);}
        }
        assert(cin && interval(m) && distanceCheck(m));
        for(auto &x:m) x=(x&~bit(82))|1;
        assert(!interval(m) && !distanceCheck(m));
    }
}
