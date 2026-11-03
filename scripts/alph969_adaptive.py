"""Independent demand-driven keyword traversal; same written physical model."""
from alph969_common import *
for src,dst in [('verify2.cpp','verify3.cpp'),('audit.cpp','audit.cpp')]:
 p=ROOT/f'scripts/alph969_{src}';s=p.read_text();s=s.replace('static vector<unsigned char> acts;', 'static unsigned needed;\nstatic vector<unsigned char> acts;')
 s=s.replace('for(int b=0;b<9;b++){\n  if(onlybody', 'needed=0;for(int bi=0;bi<9;bi++){int b=(bi+4)%9;\n  if(onlybody')
 s=s.replace('if(rule!=2&&(bound&dependency(a))!=dependency(a)){blocked=true;break;}', 'if(rule!=2&&(bound&dependency(a))!=dependency(a)){needed|=dependency(a)&~bound;blocked=true;break;}')
 start=s.index('function<void(int,int,unsigned)>dfs=')
 end=s.index('};dfs(0,0,0);',start)+len('};dfs(0,0,0);')
 emit='if(callback)callback(w,current_mul,current_off,pt);'if src=='audit.cpp'else''
 replacement='''function<void(unsigned)>dfs=[&](unsigned bound){
     if(capped)return;nodes++;
     if((nodes&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-started).count()>seconds){capped=true;return;}
     int lower[6],upper[6],descent[6]={};for(int d=1;d<6;d++)descent[d]=descent[d-1]+(cols[d-1]>cols[d]);
     for(int d=0;d<6;d++){
      int j=cols[d];lower[j]=descent[d];upper[j]=A-1-(descent[5]-descent[d]);
      for(int e=0;e<6;e++)if(bound&(1u<<cols[e])){
       if(e<d)lower[j]=max(lower[j],w[cols[e]]+descent[d]-descent[e]);
       if(e>d)upper[j]=min(upper[j],w[cols[e]]-descent[e]+descent[d]);
      }
      if(lower[j]>upper[j])return;
     }
     if(!admissible(ct,bound,-1,pt,onlybody,best))return;
     if(bound==63){legal++;EMIT return;}
     unsigned choices=needed?needed:63u&~bound;int j=-1;
     for(int k=0;k<6;k++)if((choices&(1u<<k))&&(j<0||upper[k]-lower[k]<upper[j]-lower[j]))j=k;
     for(int x=lower[j];x<=upper[j];x++){w[j]=x;dfs(bound|(1u<<j));if(capped)return;}
    };dfs(0);'''.replace('EMIT',emit)
 s=s[:start]+replacement+s[end:];(ROOT/f'scripts/alph969_{dst}').write_text(s)
p=ROOT/'scripts/alph969_verify.py';p.write_text(p.read_text().replace('verify2969.dylib','verify3969.dylib'))
rep=read(R/'REPAIRS.json');rep['verifier_v2']='15s independent cap still hit before complete proof. Original chronological decoder retained; memoization alone insufficient. Verifier v3 binds requested action dependencies rather than sorted keyword order; no new cohort, solver/model/gate tuning or Eye data.';write(R/'REPAIRS.json',rep)
