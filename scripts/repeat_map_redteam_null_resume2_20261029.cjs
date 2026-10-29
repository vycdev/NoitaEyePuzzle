'use strict';
// Recovery only: identical frozen draws. Preserve all interrupted bytes separately.
const fs=require('fs'),path=require('path');
const R=require('./related_text_models_20261025.cjs'),D=require('./isomorph_selection_matched_20261028.cjs');
const X=require('./repeat_map_20261029.cjs'),K=require('./selection_matched_families_null_20261028.cjs');
const clock=require('./repeat_map_redteam_null_20261029.cjs').clock;
const OUT=path.resolve(__dirname,'../results/repeat_map_redteam_20261029'),GEN=OUT+'/generated',read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const phase='main',cfg=read(GEN+'/main_config.json'),S=read(GEN+'/NULL_INPUT.json'),starts=read(GEN+'/NULL_STARTS.json');
const raw=fs.readFileSync(GEN+'/main_trace_interrupted_2.jsonl','utf8'),lines=raw.match(/[^\n]*\n/g)||[],prefix=lines.map(s=>JSON.parse(s));
const recovery=read(OUT+'/INTERRUPTION_RECOVERY_2.json');R.eq(prefix.length,recovery.valid_rows);
const oldClocks=fs.readFileSync(OUT+'/CLOCK.jsonl','utf8').trim().split('\n').map(s=>JSON.parse(s));
const stageStart=Date.parse(oldClocks.find(q=>q.stage==='2_before_null_preparation').utc),mainStart=Date.parse(oldClocks.find(q=>q.stage==='2_main_before_sampling').utc);
const fd=fs.openSync(GEN+'/main_trace_recovered_2.jsonl','wx'),t0=Date.now(),chains=[];let replayed=0,fullChecked=0;
clock('2_main_resume2_before');
for(let chain=0;chain<cfg.chains;chain++){
 const rng=R.A.rng(202610290201+cfg.seed_offset+chain*1000003),sampler=new K.Sampler(S,starts.allowed,starts.starts[chain],rng);sampler.advance(cfg.burn);
 for(let draw=0;draw<cfg.draws;draw++){
  const idx=chain*cfg.draws+draw,cached=prefix[idx];
  if(draw%128===0){R.assert(Date.now()<Date.parse(recovery.recovery_deadline_utc),'prospectively logged recovery deadline');clock('2_main_resume2_c'+chain+'_d'+draw);if(draw%512===0)console.log(JSON.stringify({chain,draw,seconds_since_resume:(Date.now()-t0)/1000,replayed,appended:Math.max(0,idx-prefix.length)}));}
  sampler.advance(cfg.thin);const q=sampler.draw();
  if(cached){R.eq([cached.chain,cached.draw,cached.changed_positions,cached.attempts],[chain,draw,q.changed,q.attempts]);replayed++;}
  const validate=!cached||draw%128===0||idx===prefix.length-1;
  if(validate){const H=D.detect(q.S).canonical,g=X.graph(q.S.map(s=>s.length),H),hits=X.selfDetect(q.S);let notFully=0,wholly=0;for(const h of hits){const z=X.implied(h,g);notFully+=!z.fully_implied;wholly+=z.implied_positions===0;}
   const row={chain,draw,not_fully_linked_count:notFully,wholly_unlinked_count:wholly,total_self:hits.length,changed_positions:q.changed,attempts:q.attempts,cross_passages:H.length};
   if(cached){R.eq(row,cached);fullChecked++;}else fs.writeSync(fd,JSON.stringify(row)+'\n');
  }
  if(cached)fs.writeSync(fd,lines[idx]);
 }
 chains.push({chain,proposals:sampler.proposals,accepted:sampler.accepted,acceptance:sampler.accepted/sampler.proposals,start:starts.starts[chain],end:sampler.P.slice()});
}
fs.closeSync(fd);
const result={phase,config:cfg,N:cfg.chains*cfg.draws,seconds:(Date.now()-mainStart)/1000,seconds_resumed_process:(Date.now()-t0)/1000,stage2_elapsed_seconds:(Date.now()-stageStart)/1000,stage2_original_allocation_seconds:4000,stage2_allocation_overrun_disclosed:true,recovery_amendment:'INTERRUPTION_RECOVERY_2.json',chains,all_retained_packet_counts_openings_no_doubles_common_block_checks:true,
 recovery:{prefix_rows_preserved:prefix.length,RNG_dependent_changed_and_attempts_replayed:replayed,full_detector_rows_replayed:fullChecked,interruption_charged_to_original_clock:true,original_trace_preserved:'generated/main_trace_interrupted_2.jsonl',settings_and_draw_identities_unchanged:true}};
fs.renameSync(GEN+'/main_trace_recovered_2.jsonl',GEN+'/main_trace.jsonl');fs.writeFileSync(OUT+'/NULL_MAIN_COMPLETION.json',JSON.stringify(result,null,2)+'\n');
clock('2_main_resume2_after');console.log(JSON.stringify({N:result.N,seconds_resume:result.seconds_resumed_process,stage2_seconds:result.stage2_elapsed_seconds,recovery:result.recovery}));
