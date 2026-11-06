"""Branch-only fork of the frozen1088 puzzle model, plus domain diagnostics."""
from bf1092_common import *
def main():
    clock('stage1_build_before')
    old=ROOT/'scripts/jp1088_solver.cpp';src=old.read_text()
    src=src.replace('// Step1088 puzzle solver, derived from the preserved independent965 snapshot.',
                    '// Step1092 BANKFIRST puzzle solver; branch-only fork of frozen1088.')
    src=src.replace('int head=0,V,MO,RX,RY,bankTask,matchTask,origin=0,physicalOrigin=0;',
       'int head=0,V,MO,RX,RY,AX,AY,bankTask,matchTask,origin=0,physicalOrigin=0;\n'
       ' uint64_t namingBranches=0,bankBranches=0,readerBranches=0,actionBranches=0;\n'
       ' int rootOpenBank=0,deepestOpenBank=0,firstExactDepth=-1;')
    # AX/AY encode branch decisions only. Every legal bank lies in exactly one
    # side of each membership split; no legal layout is removed from the union.
    src=src.replace('return !(rx&bit(p))&&(!(ry&bit(p))||p-k<13);',
       'return !(rx&bit(p))&&(!(ry&bit(p))||p-k<13)&&(!(p-k<13)||bool(dom[AY]&bit(p)));')
    src=src.replace('return k<27&&!prev&&(bd[k]&bit(p))&&!(ry&bit(p))&&(!(rx&bit(p))||k<14);',
       'return k<27&&!prev&&(bd[k]&bit(p))&&!(ry&bit(p))&&(!(rx&bit(p))||k<14)&&(k>=14||bool(dom[AX]&bit(p)));')
    src=src.replace('if(pop(xp)==14&&pop(yp)==13){if(!exactside(a,xp)||!exactside(a,yp))return false;}',
       'if(pop(xp)==14&&pop(yp)==13){if(firstExactDepth<0)firstExactDepth=currentDepth;if(!exactside(a,xp)||!exactside(a,yp))return false;}')
    src=src.replace('int rootOpenBank=0,deepestOpenBank=0,firstExactDepth=-1;',
                    'int rootOpenBank=0,deepestOpenBank=0,firstExactDepth=-1,currentDepth=0;')
    src=src.replace('nodes++;if(!clockok())return false;', 'nodes++;currentDepth=depth;if(!clockok())return false;')
    src=src.replace('if(depth==0){rootOpenLabels=ol;',
       'int ob=pop(xp)>14?pop(xp&~dom[RX]):0;ob+=pop(yp)>13?pop(yp&~dom[RY]):0;\n'
       '   if(depth==0)rootOpenBank=ob;if(depth>=maxDepth)deepestOpenBank=ob;\n'
       '   if(depth==0){rootOpenLabels=ol;')
    a=src.index('   int choice=-1,best=1000000;');b=src.index('   // Unobserved labels need no arbitrary guesses:',a)
    src=src[:a]+'''   int choice=-1,best=1000000;
   // Naming first, then physical bank membership, then readers, then actions.
   // Unobserved naming variables may now be assigned; this changes only order.
   for(int c=0;c<83;c++){int n=pop(dom[I[c]]);
     if(n>1&&n<best){best=n;choice=I[c];}}
   if(choice>=0)namingBranches++;
   vector<int> uses(27*83,0);array<int,83> siteUses{};
   for(auto e:edges)if(e.a>=0){
     Mask s=down(dom[e.u]),d=dom[e.v];
     if(pop(s)==1){uses[e.a*83+first(s)]++;siteUses[first(s)]++;}
     if(pop(d)==1){uses[e.a*83+first(d)]++;siteUses[first(d)]++;}
   }
   if(choice<0&&(pop(xp)>14||pop(yp)>13)){
     int role=-1,site=-1,score=-1;
     for(int r=0;r<2;r++){
       Mask possible=r?yp:xp,required=dom[r?RY:RX];
       if(pop(possible)==(r?13:14))continue;
       Mask opts=possible&~required;
       while(opts){int p=first(opts);opts&=opts-1;
         int value=siteUses[p]*1000+(83-p)*2+(r==0);
         if(value>score){score=value;site=p;role=r;}}
     }
     if(site>=0){
       bankBranches++;int req=role?RY:RX,allow=role?AY:AX;
       for(int yes=1;yes>=0;yes--){size_t mark=trail.size();bool ok=true;
         if(yes){trail.push_back({req,dom[req]});dom[req]|=bit(site);enqueue(bankTask);}
         else ok=narrow(allow,~bit(site));
         if(ok&&dfs(depth+1))return true;undo(mark);if(cubeTimedout)return false;
       }return false;
     }
   }
   if(choice<0){
     best=1000000;
     for(int j=0;j<27;j++){int n=pop(dom[B[j]]);
       if(n>1&&n<best){best=n;choice=B[j];}}
     if(choice>=0)readerBranches++;
   }
   if(choice<0){
     best=1000000;
     for(int a=0;a<27;a++)for(int p=0;p<83;p++)if(uses[a*83+p]){
       int n=pop(dom[mid(a,p)]);if(n>1){int score=n*100-min(uses[a*83+p]+softPriority[a],99);
         if(score<best){best=score;choice=mid(a,p);}}}
     if(choice>=0)actionBranches++;
   }
''' + src[b:]
    src=src.replace('RY=RX+1;bankTask=', 'RY=RX+1;AX=RY+1;AY=AX+1;bankTask=')
    src=src.replace('dom.assign(RY+1,ALL);dom[RX]', 'dom.assign(AY+1,ALL);dom[RX]')
    needle='   int never=0;for(char v:everFixed)never+=!v;'
    src=src.replace(needle,'''   f<<",\\"root_open_bank_coordinates\\":"<<rootOpenBank<<",\\"deepest_open_bank_coordinates\\":"<<deepestOpenBank
     <<",\\"first_exact_matching_depth\\":"<<firstExactDepth<<",\\"naming_branches\\":"<<namingBranches
     <<",\\"bank_branches\\":"<<bankBranches<<",\\"reader_branches\\":"<<readerBranches<<",\\"action_branches\\":"<<actionBranches;
''' + needle)
    path=ROOT/'scripts/bf1092_solver.cpp';path.write_text(src)
    command=['clang++','-O2','-std=c++17',str(path),'-o',str(G/'solver')]
    subprocess.run(command,check=True)
    write(R/'BUILD1092.json',dict(base=pin(old),generator=pin(Path(__file__)),source=pin(path),binary=pin(G/'solver'),command=command,
       constraints='Identical1088 graph, transport, reader DP, affine table, reciprocal/count/exact action matching and physical leaf verification. AX/AY are exhaustive Boolean membership splits of existing legal bank layouts only.',
       branching='naming MRV; bank X/Y membership scored by constrained-edge site use (present before absent); reader MRV; original queried-action MRV. No bank lookahead added.'))
    clock('stage1_build_checkpoint')
if __name__=='__main__':main()
