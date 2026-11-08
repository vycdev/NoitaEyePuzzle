 // Chunk DFS includes every single-letter fallback. Word paths only set unit facts.
 set<vector<int>> doneChunks;vector<vector<int>> leafPrefixes;bool leafStop=false;
 bool chunkdfs(){
  check();if((int)path.size()==target){
   if(doneChunks.count(path))return false;doneChunks.insert(path);leafPrefixes.push_back(path);
   if(enumerate){keys.clear();auto mk=mark();auto saved=s;dfs(0);undo(mk);s=saved;if(!keys.empty())survivors.push_back({path,keys});}
   if(!enumerate&&leafPrefixes.size()>=16){leafStop=true;return true;}return false;
  }
  vector<vector<int>> chunks=words;for(int a:children(path))chunks.push_back({a});if(reverseChildren)reverse(chunks.begin(),chunks.end());
  for(auto w:chunks){
   int old=path.size();bool bad=false;for(int a:w){if((int)path.size()>=target)break;check();auto tick=chrono::steady_clock::now();int reason=pushLetter(a);int d=path.size();auto& st=levels[d];st.seen++;if(reason==1)st.ng++;else if(reason==2)st.fp++;else if(reason==3)st.search++;else st.open++;
    if(reason>1)learn();double sec=chrono::duration<double>(chrono::steady_clock::now()-tick).count();st.seconds+=sec;emit(d,path,reason==1?"nogood":reason==2?"fixed_point":reason==3?"bounded_search":"open",sec);if(reason){bad=true;break;}
   }
   if(!bad&&!doneChunks.count(path)){bool stop=chunkdfs();if(stop)return true;doneChunks.insert(path);}
   while((int)path.size()>old)pop();
  }return false;
 }
