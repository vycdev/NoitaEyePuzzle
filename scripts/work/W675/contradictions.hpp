    // A cached node failure needs no assumptions about positions outside
    // "used". Child indices are the same card labels, so move the requirement
    // to the parent by taking the union of the child label sets.
    struct Pattern{
        Word used;
        Deck positions;
    };
    map<const Tree *,vector<Pattern>> failed;
    int hits=0,root_size=0;
    bool prove(const Tree &node,const Deck &d,Set &required){
        if(visits==100000){cap=true;return false;}
        visits++;
        Deck pos;
        if(!physical)pos=d;
        else for(int i=0;i<83;++i)pos[d[i]]=i;
        for(auto [c,j]:node.check){
            if(!reach[j][pos[c]]){
                required.set(c);
                return false;
            }
        }
        auto &cache=failed[&node];
        for(auto &entry:cache){
            bool match=true;
            for(int x:entry.used)if(entry.positions[x]!=pos[x]){match=false;break;}
            if(match){
                for(int x:entry.used)required.set(x);
                hits++;
                return false;
            }
        }
        for(auto &kv:node.kids){
            int c=kv.first,r=pos[c];
            Set causes;
            if(allowed[r].size()!=q.size())causes.set(c);
            bool ok=false;
            for(int a:allowed[r]){
                Set child;
                Deck next;
                if(physical)for(int j=0;j<83;++j)next[j]=d[q[a][j]];
                else for(int j=0;j<83;++j)next[j]=inv[a][d[j]];
                if(prove(kv.second,next,child)){ok=true;break;}
                if(cap)return false;
                assert(child.any());causes|=child;
            }
            if(!ok){
                assert(causes.any());
                required=causes;
                Word pins;
                for(int x=0;x<83;++x)if(required[x])pins.push_back(x);
                cache.push_back({pins,pos});
                return false;
            }
        }
        return true;
    }
    bool checked(const Tree &root){
        failed.clear();hits=0;root_size=0;
        Set pins;
        bool ok=prove(root,ident,pins);
        if(!cap&&!ok){
            root_size=pins.count();
            assert(root_size>0);
        }
        return ok;
    }
