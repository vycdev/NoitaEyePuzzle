// Labels of different equality components are free to agree when they
// never have distinct readings on the same segment. Search those mergers.
// Cost on components held apart = rank on shared components plus one per
// alternating path with two template endpoints. See WORK_W815.
struct Charts {
    Byte at[8][96]={};  // 0 absent, otherwise 1+card
    int neq[4][2], q=0, size=0;
    bool identify(int x,int y) {
        assert(x!=y);
        for(int s=0;s<8;s++){
            if(!at[s][y]) continue;
            if(at[s][x]) return false;
            at[s][x]=at[s][y]; at[s][y]=0;
        }
        for(int i=0;i<q;i++){
            for(int& v:neq[i]) if(v==y) v=x;
            if(neq[i][0]==neq[i][1]) return false;
        }
        return true;
    }
    bool possible(bool reverse) const {
        for(int i=0;i<4;i++){
            int p=reverse?6-2*i:2*i;
            const Byte* a=at[p+reverse];
            const Byte* b=at[p+!reverse];
            // Compose the observed arrows, and trace the open ends.
            int forward[84]={},inv[84]={},degree[84]={},cost=0;
            for(int z=0;z<size;z++) {
                if(b[z]) inv[b[z]]=z+1;
                if(a[z] && b[z]) {
                    forward[a[z]]=b[z];
                    degree[b[z]]++;
                    cost++;
                }
            }
            auto erase=[&](int x){
                while(forward[x]){
                    int y=forward[x]; forward[x]=0; x=y;
                }
            };
            for(int x=1;x<=83;x++) if(!degree[x]) erase(x);
            for(int x=1;x<=83;x++) if(forward[x]) {erase(x); --cost;}
            if(cost>2) return false;
            int left[90],right[90],n=0;
            for(int z=0;z<size;z++) if(a[z]&&!b[z]){
                int t=z;
                while(a[t] && inv[a[t]]) t=inv[a[t]]-1;
                if(!a[t]) {left[n]=z;right[n++]=t;}
            }
            if(cost+n<=2) continue;
            // A reduction requires closing a cycle. At least one join
            // must connect opposite ends among these n paths. Do not
            // require that the ends come from the same path.
            for(int j=0;j<n;j++) for(int k=0;k<n;k++){
                // Connecting two paths increases the forced rank by one.
                if(k && cost==2) break;
                Charts next=*this;
                if(next.identify(left[j],right[(j+k)%n]) && next.possible(reverse)) return true;
            }
            return false;
        }
        return true;
    }
};
