// Special-case sums of circular intervals. For other sets stop
// accumulating when the entire target domain has support.
Wide rot(Wide x,int d)const{return (x<<d&all)|(x>>(mod-d));}
Wide covered(Wide a,Wide b,Wide target){
    sums++;
    int ca=bitcount(a),cb=bitcount(b);
    if(ca+cb>mod)return all;
    if(ca>cb){swap(a,b);swap(ca,cb);}
    if(ca==1)return rot(b,lowbit(a));
    Wide aa=a&~rot(a,1),bb=b&~rot(b,1);
    if(!(aa&(aa-1)) && !(bb&(bb-1))){
        int n=lowbit(aa)+lowbit(bb);
        return rot((Wide(1)<<(ca+cb-1))-1,n>=mod?n-mod:n);
    }
    Wide out=0;
    for(;a && (target&~out);a&=a-1)out|=rot(b,lowbit(a));
    return out;
}
bool fast=false;
bool closure(size_t mark){
    Wire pending;
    vector<unsigned char> dirty(domain.size());
    do{
        if(!Solver::propagate()){byPair++;return false;}
        while(mark<trail.size() || !pending.empty()){
            while(mark<trail.size()){
                int k=-1-trail[mark++].code;
                if(k>=0 && !dirty[k]){dirty[k]=1;pending.push_back(k);}
            }
            if(pending.empty())break;
            int k=pending.back();pending.pop_back();dirty[k]=0;
            auto [i,j]=ends[k];
            Wide d=domain[k],r=neg(d);
            for(int t:vertices)if(t!=i && t!=j){
                // If both summands are pending the later pop will
                // inspect this triangle in the reverse orientation.
                if((!dirty[label[j][t]] && !extend(i,j,t,d)) ||
                   (!dirty[label[i][t]] && !extend(j,i,t,r))){
                    byGraph++;return false;
                }
            }
        }
    }while(!queue.empty());
    return true;
}
