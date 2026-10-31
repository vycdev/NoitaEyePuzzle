'use strict';
const cp=require('child_process'),path=require('path'),P=__dirname,root=path.resolve(P,'../..'),PY='/Users/vycdev/eyeloop/venv/bin/python';
const env={...process.env,OMP_NUM_THREADS:'1',OPENBLAS_NUM_THREADS:'1',MKL_NUM_THREADS:'1',VECLIB_MAXIMUM_THREADS:'1',NUMEXPR_NUM_THREADS:'1',UV_THREADPOOL_SIZE:'1',TMPDIR:P+'/generated/tmp',TMP:P+'/generated/tmp',TEMP:P+'/generated/tmp',XDG_CACHE_HOME:P+'/generated/cache',GIT_CONFIG_COUNT:'4',GIT_CONFIG_KEY_0:'pack.threads',GIT_CONFIG_VALUE_0:'1',GIT_CONFIG_KEY_1:'index.threads',GIT_CONFIG_VALUE_1:'1',GIT_CONFIG_KEY_2:'maintenance.auto',GIT_CONFIG_VALUE_2:'false',GIT_CONFIG_KEY_3:'gc.auto',GIT_CONFIG_VALUE_3:'0'};
function run(cmd,args,timeout=180000){const z=cp.spawnSync(cmd,args,{cwd:root,env,encoding:'utf8',timeout,maxBuffer:8*1024*1024});if(z.stdout)process.stdout.write(z.stdout);if(z.stderr)process.stderr.write(z.stderr);if(z.error)throw z.error;if(z.status!==0)throw Error(cmd+' exit '+z.status);return z.stdout;}
function git(args,t){return run('git',['-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',...args],t);}
run(PY,[P+'/git_delivery752.py']);
run(PY,['scripts/build_research_map.py']);run('node',['--single-threaded','--v8-pool-size=1','tests/test_research_map.cjs']);
git(['add','--','README.md','data/research-map.json','notes/IDEAS.md','notes/MAP_CORNER_CONFIRM_20261031.md','research-map.html','results/map_corner_confirm_20261031']);
// Include tracked pending-row deletions only; no other workspace changes.
const deleted=git(['ls-files','--deleted','-z','--','notes/pending']).split('\0').filter(Boolean);if(deleted.length)git(['add','-u','--',...deleted]);
run(PY,['scripts/check_artifact_budget.py']);git(['commit','-m','Confirm synthetic map corner and real return-site placement effects']);git(['push','origin','main'],180000);
