    // Intersection with two points. Try one point of the smallest set,
    // leaving a one-point intersection problem on all sets it misses.
    bool hit(const Mask* row,int len){
        if(len<=2)return true;
        int idx=0;
        for(int i=1;i<len;i++)if(countbits(row[i])<countbits(row[idx]))idx=i;
        for(Mask v=row[idx];v;v&=v-1){
            Mask candidate=bit(n)-1,x=bit(low(v));
            for(int i=0;i<len&&candidate;i++)if(!(row[i]&x))candidate&=row[i];
            if(candidate)return true;
        }
        return false;
    }
    bool check_miss(Mask yes,Mask free,int y,int sign)const{
        // Scan the full trace in reverse relative to the look-up.
        // Set i of occurrences is a bit at position i. Prove that no
        // union of two rank-incidence columns covers all such bits.
        vector<Mask> sets;
        Mask options=0;
        bool required=false;
        for(int j=0;j<int(e.size());j++){
            int i=sign<0?j:int(e.size())-1-j;
            if(sign<0 ? e[i].start==i : i+1==int(e.size())||e[i+1].start==i+1){
                required=false;options=0;
            }
            int z=e[i].y;
            if(z==y&&required)sets.push_back(options);
            if(bit(z)&yes){required=true;options=bit(z);}
            if(bit(z)&free)options|=bit(z);
        }
        if(sets.size()>120){
            for(int a=0;a<n;a++)for(int b=a;b<n;b++){
                bool ok=true;
                for(auto u:sets)if(!(u&(bit(a)|bit(b)))){ok=false;break;}
                if(ok)return false;
            }
            return true;
        }
        Mask cp[N]={};
        for(int j=0;j<int(sets.size());j++)
            for(Mask v=sets[j];v;v&=v-1)cp[low(v)]|=bit(j);
        Mask all=bit(sets.size())-1;
        if(!all)return false;
        for(Mask v=sets.back();v;v&=v-1){
            Mask missing=all^cp[low(v)];
            if(!missing)return false;
            for(Mask w=sets[low(missing)];w;w&=w-1)if(!(missing&~cp[low(w)]))return false;
        }
        return true;
    }
    bool lack(Mask yes,Mask free){
        if(countbits(yes)<3)return false;
        Mask row[1300];
        for(Mask u=yes;u;u&=u-1){
            int y=low(u);
            assert(times[y].size()<1300);
            for(int sign:{-1,1}){
                if(!bijective && sign<0)continue;
                int len=0;
                for(int pos:times[y]){
                    Mask possible=0;
                    for(int i=pos+sign;i>=e[pos].start&&i<int(e.size())&&e[i].start==e[pos].start;i+=sign){
                        Mask z=bit(e[i].y);
                        if(yes&z){row[len++]=possible|z;break;}
                        possible|=free&z;
                    }
                }
                if(!hit(row,len)){
                    assert(check_miss(yes,free,y,sign));
                    return true;
                }
            }
        }
        return false;
    }
