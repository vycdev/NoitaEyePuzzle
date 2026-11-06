 // Switchable singleton-support closure. Only this module and its call sites
 // differ from LATENTBANK1097. Probes are ordinary puzzle-domain operations.
 bool supportOn=true,latentFirst=false,inSupport=false;
 uint64_t supportCalls=0,supportProbes=0,supportFailed=0,supportRemoved=0;
 uint64_t supportActionRemoved=0,supportRefutations=0,supportLimited=0,earlyLatentBranches=0;
 size_t supportCursor=0;
 vector<int> repeatedClasses;
 int probeTaskLimit=2048,classesPerVisit=4;
 void supportInit(){
   supportOn=getenv("LS1101_CUT")==nullptr||string(getenv("LS1101_CUT"))!="0";
   latentFirst=getenv("LS1101_ARM")&&string(getenv("LS1101_ARM"))=="B";
   vector<int> counts(classInitial.size());for(auto row:cls)for(int c:row)counts[c]++;
   for(int c=0;c<(int)counts.size();c++)if(counts[c]>1)repeatedClasses.push_back(c);
 }
 bool supportPrimitive(int task){
   if(task<(int)edges.size())return edges[task].a< -1?latentedge(task):edge(task);
   if(task<bankTask)return action(task-edges.size());
   if(task==bankTask)return bank();if(task==matchTask)return labelmatching();
   if(task<guardTask)return observation(task-obsTask);
   if(task<neqTask)return guard(task-guardTask);return inequality(task-neqTask);
 }
 bool sharedsupport(){
   if(!supportOn||inSupport||repeatedClasses.empty())return true;
   supportCalls++;inSupport=true;
   // Exhaustive class sweep on reduced oracles; bounded work on full puzzles.
   // A work-limited probe retains its partially propagated domains, a sound
   // superset of completions. A global timeout retains the entire parent.
   int limit=ns==5?(int)repeatedClasses.size():min(classesPerVisit,(int)repeatedClasses.size());
   vector<int> order=repeatedClasses;
   if(ns!=5)rotate(order.begin(),order.begin()+supportCursor%order.size(),order.end());
   stable_sort(order.begin(),order.end(),[&](int c,int d){return pop(dom[CO+c])<pop(dom[CO+d]);});
   int visited=0;
   for(int c:order){
     if(pop(dom[CO+c])<=1)continue;if(visited++>=limit)break;
     auto base=dom;auto baseQ=q;auto baseQueued=queued;int baseHead=head;
     size_t mark=trail.size();Mask baseX=xp,baseY=yp,values=dom[CO+c];
     vector<Mask> united(dom.size(),0);bool any=false,interrupted=false;
     while(values){
       int a=first(values);values&=values-1;supportProbes++;
       q.clear();head=0;fill(queued.begin(),queued.end(),0);
       bool ok=narrow(CO+c,bit(a));int tasks=0;
       while(ok&&head<(int)q.size()){
         if(ns!=5&&tasks++>=probeTaskLimit){supportLimited++;break;}
         if((head&255)==0&&!clockok()){interrupted=true;break;}
         int task=q[head++];queued[task]=0;ok=supportPrimitive(task);
       }
       if(interrupted){united=base;any=true;}
       else if(ok){any=true;for(size_t i=0;i<dom.size();i++)united[i]|=dom[i];}
       else supportFailed++;
       // Restore domain trail and role masks EXACTLY, including the pending
       // queue at entry. Required-role masks RX/RY grow, unlike normal domains.
       while(trail.size()>mark){auto t=trail.back();trail.pop_back();dom[t.id]=t.old;}
       xp=baseX;yp=baseY;q.clear();head=0;fill(queued.begin(),queued.end(),0);
       if(interrupted)break;
     }
     q=baseQ;queued=baseQueued;head=baseHead;
     if(!any){supportRefutations++;inSupport=false;return false;}
     // Union conditional ordinary domains, but INTERSECT required-role masks.
     // RX/RY are never projected from probes: ignoring extra required sites is
     // a deliberate relaxation, avoiding reversed mask-order mistakes.
     for(int i=0;i<(int)dom.size();i++)if(i!=RX&&i!=RY){
       uint64_t removed=pop(dom[i])-pop(dom[i]&united[i]);
       supportRemoved+=removed;if(i>=MO&&i<MO+na*ns)supportActionRemoved+=removed;
       if(!narrow(i,united[i])){supportRefutations++;inSupport=false;return false;}
     }
     if(interrupted)break;
   }
   supportCursor+=max(visited,1);inSupport=false;return true;
 }
 void supportOutput(ostream&f){
   f<<",\"support_calls\":"<<supportCalls<<",\"support_probes\":"<<supportProbes
    <<",\"support_failed_hypotheses\":"<<supportFailed<<",\"support_values_removed\":"<<supportRemoved
    <<",\"support_action_images_removed\":"<<supportActionRemoved<<",\"support_refutations\":"<<supportRefutations
    <<",\"support_limited_probes\":"<<supportLimited<<",\"early_latent_branches\":"<<earlyLatentBranches;
 }
