console.log('769_REBASE_DELIVERY_ENTRY');
process.on('uncaughtException',e=>{console.error(e.stack);process.exit(1)});
const fs=require('fs'),path=require('path'),D=__dirname,root=path.resolve(D,'../..');
const f=JSON.parse(fs.readFileSync(path.join(D,'PENDING_FOLD.json'))),p=path.join(root,'notes/MARATHON40_20261031.md');let note=fs.readFileSync(p,'utf8');const text='Delivery rebase: another lane advanced origin before the first push. The rebase completed without conflicts; two newly committed pending handoffs (767 and768) were folded as opaque text and deleted. Their detailed notes/results were not opened. All769 scientific settings, measured values and NO_ELIGIBLE_ARM remain unchanged; map tests and staged artifact checks were rerun.';
if(!note.includes('Delivery rebase:')){note=note.replace('\nNEXT:','\n'+text+'\n\nNEXT:');fs.writeFileSync(p,note)}
fs.writeFileSync(path.join(D,'REBASE_DELIVERY.json'),JSON.stringify({utc:new Date().toISOString(),initial_push_rejected:true,rebase:'PASS_NO_CONFLICTS',folded:f.folded,opaque:true,scientific_values_unchanged:true},null,2)+'\n');
const menu=JSON.parse(fs.readFileSync(path.join(D,'MENU.json')));for(const c of menu.census)console.log(JSON.stringify({arm:c.arm,joint:c.summary.events.joint}));console.log('769_NODE_CPU',process.cpuUsage());
