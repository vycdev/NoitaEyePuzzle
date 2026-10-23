/** Headless pinned Noita seed screen. Upstream code/assets stay ignored. */
import fs from 'node:fs/promises';
import path from 'node:path';
import vm from 'node:vm';
import crypto from 'node:crypto';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';
const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const OUT=ROOT+'/results/eyes_as_seed_20261023', GEN=OUT+'/generated';
const TEL=GEN+'/noita-telescope', NT=GEN+'/noita-tools/src/services/SeedInfo/';
const read=async p=>JSON.parse(await fs.readFile(p,'utf8'));
const save=async(p,v)=>fs.writeFile(p,JSON.stringify(v,null,2)+'\n');
const hash=v=>crypto.createHash('sha256').update(typeof v==='string'||ArrayBuffer.isView(v)?v:JSON.stringify(v)).digest('hex');
const imp=f=>import(pathToFileURL(TEL+'/js/'+f));
const argv=process.argv.slice(2);
if(argv.includes('--prepare')){
  const patches=[['png_sanitizer.js',"return (await fs.readFile(fileURLToPath(fileUrl))).buffer;","const b = await fs.readFile(fileURLToPath(fileUrl));\n    return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);"],['biome_hacks.js','\npreloadOverlays();','\nexport const overlaysReady = preloadOverlays();']];
  for(const [f,a,b0] of patches){const b=b0;const a2=a;let s=await fs.readFile(TEL+'/js/'+f,'utf8');if(s.includes(a2)){s=s.replace(a2,b);await fs.writeFile(TEL+'/js/'+f,s);}else if(!s.includes(b))throw Error('Unrecognized patch source '+f);}
  const bridge=`import {genRandom} from './noita-tools/src/services/SeedInfo/random/random.ts';
import {loadMapWasmModule} from './noita-tools/src/services/SeedInfo/noita_random/mapWasm.ts';
import {withRngWasm,loadRngModule} from './noita-tools/src/services/SeedInfo/random/rngWasm.ts';
import {BiomeModifierInfoProvider} from './noita-tools/src/services/SeedInfo/infoHandler/InfoProviders/BiomeModifier.ts';
export {materialName} from './noita-tools/src/services/SeedInfo/wasm/materials.ts';
export async function create(mapBytes,rngBytes){const r=await genRandom(withRngWasm(await loadMapWasmModule(mapBytes),await loadRngModule(rngBytes)));const bm=new BiomeModifierInfoProvider(r);await bm.ready();return {r,bm};}`;
  await fs.writeFile(GEN+'/noitool_bridge.ts',bridge);
  createRequire(pathToFileURL(GEN+'/package.json'))('esbuild').buildSync({entryPoints:[GEN+'/noitool_bridge.ts'],bundle:true,platform:'node',format:'esm',outfile:GEN+'/noitool_bridge.mjs'});
  console.log('Prepared two IO/preload patches and Noitool adapter.');process.exit(0);
}
// No native graphics dependency is needed for generation: tile_generator only
// creates RGBA buffers and discards its canvas. Actual previews use Pillow.
const context=()=>({createImageData:(w,h)=>({width:w,height:h,data:new Uint8ClampedArray(w*h*4)}),putImageData(){}});
globalThis.document={createElement:()=>({width:0,height:0,getContext:context})};
globalThis.Image=class {src='';naturalWidth=0;};
const logs={};const nativeLog=console.log;
console.log=(...xs)=>{const s=xs.join(' ');const key=s.replace(/\d+(\.\d+)?/g,'#');logs[key]=(logs[key]??0)+1;};
console.warn=console.log;
const {pickAlchemyMaterials}=await imp('alchemy.js');
const perks=await imp('perks.js');
const {getFungalShifts}=await imp('fungal_shifts.js');
const {generateHolyMountainShops}=await imp('temple_generation.js');
const {appSettings}=await imp('settings.js');Object.assign(appSettings,{skipCosmeticScenes:false,visitedCoalmineAltShrine:false,date:{year:2026,month:10,day:23,hour:12,minute:0}});
const {loadPNG}=await imp('png_sanitizer.js');
const base=await loadPNG('../data/biome_maps/biome_map.png');
const {generateBiomeData}=await imp('biome_generator.js');
const {GENERATOR_CONFIG}=await imp('generator_config.js');
const {generateBiomeTiles}=await imp('tile_generator.js');
const pix=await imp('pixel_scene_generation.js');const poi=await imp('poi_scanner.js');
const {addStaticPixelScenes}=await imp('static_spawns.js');
const {findEyeMessages}=await imp('eye_messages.js');
const colors=await imp('image_processing.js');await colors.initBiomeColors();await pix.loadPixelSceneData();
await (await imp('biome_hacks.js')).overlaysReady;
for(const c of Object.values(GENERATOR_CONFIG)){c.enabled=!!c.wangFile;if(c.wangFile)c.wangData=await loadPNG(c.wangFile);}
const bridge=await import(pathToFileURL(GEN+'/noitool_bridge.mjs'));
const noitool=await bridge.create(await fs.readFile(NT+'noita_random/noita_random.wasm'),await fs.readFile(NT+'wasm/rng.wasm'));
const alchemyWasm=(await WebAssembly.instantiate(await fs.readFile(NT+'infoHandler/InfoProviders/Alchemy/Alchemy.wasm'),{})).instance.exports;
const fungalWasm=(await WebAssembly.instantiate(await fs.readFile(NT+'infoHandler/InfoProviders/FungalShift/FungalShift.wasm'),{})).instance.exports;
// Use upstream translation parsing, with a local-only fetch adapter.
const realFetch=globalThis.fetch;globalThis.fetch=async u=>String(u).startsWith('file:')?new Response(await fs.readFile(fileURLToPath(u))):realFetch(u);
const translations=await imp('translations.js');await translations.loadTranslations();globalThis.fetch=realFetch;
const perkNames=Object.fromEntries(perks.PERKS.map(p=>[p.id,p.name]));
const initial=(ids,display=false)=>ids.map(id=>{const name=display?(perkNames[id]??translations.getDisplayName(id)??id):id;return String(name).match(/[A-Za-z]/)?.[0]?.toUpperCase()??'';}).join('');
function noitaAlchemy(seed){alchemyWasm.PickAlchemy(seed);return {livelyConcoction:[0,1,2].map(i=>bridge.materialName(alchemyWasm.GetAlchemyMaterial(i))),alchemicPrecursor:[3,4,5].map(i=>bridge.materialName(alchemyWasm.GetAlchemyMaterial(i)))};}
function noitaFungal(seed){const n=fungalWasm.PickFungal(seed,20);return Array.from({length:n},(_,i)=>({flaskTo:!!fungalWasm.GetFungalFlaskTo(i),flaskFrom:!!fungalWasm.GetFungalFlaskFrom(i),fromMaterials:Array.from({length:fungalWasm.GetFungalFromCount(i)},(_,j)=>bridge.materialName(fungalWasm.GetFungalFromMaterial(i,j))),toMaterial:bridge.materialName(fungalWasm.GetFungalTo(i))}));}
const coreFungal=f=>f.map(({flaskTo,flaskFrom,fromMaterials,toMaterial})=>({flaskTo,flaskFrom,fromMaterials,toMaterial}));
const binHtml=await fs.readFile(GEN+'/lymms-binoculars-web/index.html','utf8');
const noop={addEventListener(){},style:{}};
const bin=vm.createContext({document:{addEventListener(){},querySelectorAll:()=>[]},main_img:noop,nglus_img:noop,tooltip:noop,body:noop,ng_switch_button:noop,seed_input:{value:'1'}});
vm.runInContext(binHtml.match(/<script>([\s\S]*?)<\/script>/)[1],bin);
const binCoords=seed=>{bin.seed_input.value=String(seed);return vm.runInContext('calc_seed()',bin);};
function basic(seed){
  const alchemy=pickAlchemyMaterials(seed), perkRows=perks.getAllTemplePerks(seed,0,0).allTemplePerks.map(row=>row.map(p=>p.perk));
  const fungal=getFungalShifts(seed),shops=generateHolyMountainShops(seed,0,0);
  noitool.r.SetWorldSeed(seed);const modifiers=Object.fromEntries(Object.entries(noitool.bm.provide()).filter(([,v])=>v).map(([k,v])=>[k,v.id]));
  const shopIDs=[];function collect(v){if(Array.isArray(v)){v.forEach(collect);return;}if(!v||typeof v!=='object')return;for(const [k,x]of Object.entries(v)){if(['cards','always_casts','spell'].includes(k)){if(typeof x==='string')shopIDs.push(x);else if(Array.isArray(x))shopIDs.push(...x.filter(t=>typeof t==='string'));else if(x?.id)shopIDs.push(x.id);}else if(k==='item'&&typeof x==='string')shopIDs.push(x);else collect(x);}}collect(shops);
  const spellIDs=[];function spellOnly(v){if(Array.isArray(v)){v.forEach(spellOnly);return;}if(!v||typeof v!=='object')return;for(const [k,x]of Object.entries(v)){if(['cards','always_casts','spell'].includes(k)){if(typeof x==='string')spellIDs.push(x);else if(Array.isArray(x))spellIDs.push(...x.filter(t=>typeof t==='string'));}else spellOnly(x);}}spellOnly(shops);
  const channels={shopspells:spellIDs,alchemy:[...alchemy.alchemicPrecursor,...alchemy.livelyConcoction],perks:perkRows.flat(),fungal:fungal.flatMap(x=>[x.fromMaterials[0],x.toMaterial]),shops:shopIDs};
  const initials={};for(const [k,ids]of Object.entries(channels)){initials[k+'_internal']=initial(ids);initials[k+'_english']=initial(ids,true);}
  return {alchemy,perkRows,fungal,shops,modifiers,initials,binoculars:binCoords(seed),crosscheck:{alchemy:JSON.stringify(alchemy)===JSON.stringify(noitaAlchemy(seed)),fungalCore:JSON.stringify(coreFungal(fungal))===JSON.stringify(noitaFungal(seed))}};
}
function mapStats(layers){let n=0,solid=0,adj=0,edges=0,reflect=0,rn=0;const sha=crypto.createHash('sha256');
 for(const l of layers){if(!l.buffer)continue;const b=l.buffer,w=l.width,h=l.mapH;sha.update(l.biomeName+':'+l.minX+','+l.minY+':');sha.update(b);const v=(x,y)=>((b[((y+4)*w+x)*3]<<16)|(b[((y+4)*w+x)*3+1]<<8)|b[((y+4)*w+x)*3+2]);
  // Fixed stride4 grid is a cheap declared spatial statistic, not OCR.
  for(let y=0;y<h;y+=4)for(let x=0;x<w;x+=4){const c=v(x,y);n++;solid+=c!==0;if(x+4<w){edges++;adj+=c===v(x+4,y);}if(y+4<h){edges++;adj+=c===v(x,y+4);}rn++;reflect+=c===v(w-1-x,y);}}
 return {tileHash:sha.digest('hex'),nonzeroFraction:solid/n,neighbourAgreement:adj/edges,reflectionAgreement:reflect/rn,sampledCells:n};}
const strip=(k,v)=>['imgElement','data','variants','pixels','bitmap'].includes(k)?undefined:v;
async function world(seed,render=false){
 const logBefore={...logs};
 for(const s of Object.values(pix.PIXEL_SCENE_DATA))s.variants={};
 const biome=generateBiomeData(seed,0,'normal',base.data,70,48);
 const layers=await generateBiomeTiles(biome.pixels,70,48,GENERATOR_CONFIG,seed,0,0,'normal');
 const sp=poi.prescanSpawnFunctions(layers,false,'normal');const scan=poi.scanSpawnFunctions(biome,sp,seed,0,0,0,false,{},'normal');
 const stat=addStaticPixelScenes(seed,0,0,0,biome,false,{},false,'normal');
 const scenes=scan.finalPixelScenes.concat(stat.pixelScenes);const sceneCounts={};for(const s of scenes)sceneCounts[s.key]=(sceneCounts[s.key]??0)+1;
 const objects=scan.generatedSpawns.concat(poi.getSpecialPoIs(biome,seed,0,0,0,{},'normal'),stat.pois);
 const eye=findEyeMessages(biome.pixels,seed,0);const eyeCoords={east:eye.east.map(({x,y})=>[x,y]),west:eye.west.map(({x,y})=>[x,y])};
 const summary={...mapStats(layers),biomeHash:hash(biome.pixels),sceneCount:scenes.length,sceneKinds:Object.keys(sceneCounts).length,sceneCounts,sceneHash:hash(JSON.stringify(scenes,strip)),objectCount:objects.length,objectHash:hash(JSON.stringify(objects,strip)),eyeCoords,layerCount:layers.length};
 summary.pathfindingFallbacks=Object.fromEntries(Object.entries(logs).filter(([k,v])=>k.includes('Failed to generate valid tile buffer')&&v>(logBefore[k]??0)).map(([k,v])=>[k,v-(logBefore[k]??0)]));
 if(render){const dir=GEN+'/previews/'+seed;await fs.mkdir(dir,{recursive:true});await fs.writeFile(dir+'/biome.rgba',Buffer.from(biome.pixels.buffer));let meta={seed,width:70,height:48,layers:[],scenes:JSON.parse(JSON.stringify(scenes,strip)),eyeCoords};
  for(let i=0;i<layers.length;i++){const l=layers[i];if(!l.buffer)continue;await fs.writeFile(dir+'/layer_'+i+'.rgb',l.buffer);meta.layers.push({file:'layer_'+i+'.rgb',biome:l.biomeName,minX:l.minX,minY:l.minY,width:l.width,mapH:l.mapH,bufferHeight:l.buffer.length/(l.width*3)});}
  meta.assets={};let assetIndex=0;for(const scene of scenes){const key=scene.key+'/'+(scene.variantKey||'');if(meta.assets[key])continue;const source=pix.PIXEL_SCENE_DATA[scene.key];if(!source)continue;const data=source.variants[scene.variantKey||'']??source.imgElement;if(!data)continue;const file='scene_'+(assetIndex++)+'.rgba';await fs.writeFile(dir+'/'+file,data);meta.assets[key]={file,width:source.width,height:source.height};}
  await save(dir+'/metadata.json',meta);await save(dir+'/summary.json',summary);
 }
 return summary;
}
async function validate(){const checks=[];const ck=(label,got,expected)=>checks.push({label,pass:JSON.stringify(got)===JSON.stringify(expected),got,expected});
 ck('alchemy123',pickAlchemyMaterials(123),{livelyConcoction:['lava','magic_liquid_invisibility','diamond'],alchemicPrecursor:['swamp','magic_liquid_movement_faster','wax']});
 ck('perks123',basic(123).perkRows,[['LOW_HP_DAMAGE_BOOST','PROJECTILE_HOMING','MOLD'],['BLEED_GAS','RADAR_ENEMY','FASTER_LEVITATION'],['GLASS_CANNON','PROJECTILE_REPULSION_SECTOR','ORBIT'],['TELEPORTITIS','REMOVE_FOG_OF_WAR','SAVING_GRACE'],['RESPAWN','PERSONAL_LASER','TELEKINESIS'],['FAST_PROJECTILES','BOUNCE','BLEED_OIL'],['HOMUNCULUS','PEACE_WITH_GODS','PROJECTILE_EATER_SECTOR']]);
 const sceneList=(await imp('pixel_scene_config.js')).PIXEL_SCENE_BIOME_MAP.coalmine.g_pixel_scene_02;const sc=pix.loadRandomPixelScene(generateBiomeData(1674055821,0,'normal',base.data,70,48),'coalmine',sceneList,1674055821,0,645,77,false,'normal');ck('pixel-scene1674055821at645,77',sc?.name,'wandtrap_h_06');
 ck('shop_spells123_mountain3_rowmajor',generateHolyMountainShops(123,0,0).filter(x=>x.type==='holy_mountain_shop')[2].items.toSorted((a,b)=>a.y-b.y||a.x-b.x).map(x=>x.spell),['RECHARGE','CLOUD_ACID','TELEPORT_PROJECTILE_CLOSER','MANA_REDUCE','EXPLOSION_TINY','ROCKET_OCTAGON','PROPANE_TANK','GRENADE_TRIGGER','BULLET_TIMER','LIGHTNING']);
 ck('biome_modifier_keys123',Object.keys(basic(123).modifiers),['mountain_top','mountain_floating_island','winter','lavalake','desert','pyramid_entrance','pyramid_left','pyramid_top','pyramid_right','watercave']);
 const {NollaPrng}=await imp('nolla_prng.js');const old=await read(ROOT+'/results/native_rng_source_20261016/CONTROL.json');
 for(const row of old.checks.filter(r=>r.kind==='published_draws')){const rng=new NollaPrng(0);rng.SetRandomSeed(row.ws,row.x,row.y);noitool.r.SetWorldSeed(row.ws);noitool.r.SetRandomSeed(row.x,row.y);ck('Noitool rng '+row.ws+','+row.x+','+row.y,[[1,100],[1,1000],[0,100000],[0,1000]].map(([a,b])=>noitool.r.Random(a,b)),row.expected);ck('Telescope rng '+row.ws+','+row.x+','+row.y,[[1,100],[1,1000],[0,100000],[0,1000]].map(([a,b])=>rng.Random(a,b)),row.expected);}
 const ftest=await fs.readFile(NT+'infoHandler/InfoProviders/FungalShift/Fungal.spec.ts','utf8');const arr=ftest.slice(ftest.indexOf('ans:')+4,ftest.indexOf('\n      ],')+8);const expected=vm.runInNewContext('('+arr+')');ck('fungal123_core',coreFungal(getFungalShifts(123)),expected.map(f=>({flaskTo:f.flaskTo,flaskFrom:f.flaskFrom,fromMaterials:f.from,toMaterial:f.to})));
 ck('Binoculars published overlap239847392',binCoords(239847392),Array.from({length:5},()=>[53296,16960]));ck('Telescope published overlap239847392',findEyeMessages(generateBiomeData(239847392,0,'normal',base.data,70,48).pixels,239847392,0).east.map(({x,y})=>[x,y]),Array.from({length:5},()=>[53296,16960]));
 const w=await world(123);ck('binoculars_telescope_seed123',binCoords(123),w.eyeCoords.east);ck('deterministic_world123',await world(123),w);
 const knownFailures=new Map([['Telescope rng 1,5000,-610',[42,257,95584,653]],['Telescope rng 1,-3694,-610',[86,532,57262,941]]]);const unexpected=checks.filter(c=>!c.pass&&JSON.stringify(knownFailures.get(c.label))!==JSON.stringify(c.got));
 await save(OUT+'/VALIDATION.json',{unexpected_failures:unexpected,known_deviations:checks.filter(c=>!c.pass&&knownFailures.has(c.label)).map(c=>c.label),utc:new Date().toISOString(),checks,pass:checks.every(c=>c.pass),limits:'Provider vectors and inter-tool agreement only; no live game or October2020 validation.',logs});
 nativeLog(JSON.stringify({validation_pass:checks.every(c=>c.pass),checks:checks.length,failures:checks.filter(c=>!c.pass),unexpected_failures:unexpected.length}));if(unexpected.length)process.exitCode=1;
}
if(argv.includes('--validate'))await validate();
if(argv.includes('--run')){
 const eyes=(await read(OUT+'/SEEDS.json')).seeds.map(x=>x.seed), controls=(await read(GEN+'/control_seeds.json')).seeds;
 const all=[...eyes.map(seed=>({seed,group:'eye'})),...controls.map(seed=>({seed,group:'random'}))];
 const limitIndex=argv.indexOf('--limit');const limit=limitIndex>=0?Number(argv[limitIndex+1]):all.length;
 const file=GEN+(limit<all.length?'/pilot.jsonl':'/outputs.jsonl');const handle=await fs.open(file,'w');let count=0,failed=[];const start=Date.now();
 for(const item of all.slice(0,limit)){
  if(Date.now()>Date.parse('2026-10-23T15:45:00Z')){failed.push({stop:'time budget',remaining:all.length-count});break;}
  try{const b=basic(item.seed);const w=await world(item.seed);await handle.write(JSON.stringify({...item,...b,world:w})+'\n');}
  catch(e){failed.push({...item,error:e.stack});}
  count++;if(count%25===0){nativeLog(JSON.stringify({count,total:limit,elapsed_s:(Date.now()-start)/1000,failed:failed.length}));await save(GEN+'/progress.json',{count,total:limit,elapsed_s:(Date.now()-start)/1000,failed});}
 }
 await handle.close();await save(limit<all.length?GEN+'/PILOT.json':OUT+'/GENERATION.json',{count,requested:all.length,eyeSeeds:eyes.length,randomSeeds:controls.length,failed,elapsed_s:(Date.now()-start)/1000,logs,utc:new Date().toISOString()});
 nativeLog(JSON.stringify({finished:count,failed:failed.length}));
}
if(argv.includes('--render')){const i=argv.indexOf('--render');const selected=await read(argv[i+1]);for(const seed of selected.seeds){await world(seed,true);nativeLog('Rendered data '+seed);}}

if(argv.includes('--alchemy-spacing')){
 const eye=(await read(OUT+'/SEEDS.json')).seeds.map(x=>x.seed), offsets=(await read(GEN+'/control_seeds.json')).seeds.slice(0,999);
 const counts=(seeds)=>{const maps=Array.from({length:4},()=>new Map());let pairs=[0,0,0,0];for(const seed of seeds){alchemyWasm.PickAlchemy(seed);const m=Array.from({length:6},(_,i)=>alchemyWasm.GetAlchemyMaterial(i));const ap=m.slice(3),lc=m.slice(0,3),sa=ap.toSorted((a,b)=>a-b),sl=lc.toSorted((a,b)=>a-b);const keys=[ap+':'+lc,sa+':'+sl,sa.toString(),sl.toString()];for(let i=0;i<4;i++){const n=maps[i].get(keys[i])??0;pairs[i]+=n;maps[i].set(keys[i],n+1);}}return pairs;};
 const observed=counts(eye),nulls=[];for(const offset of offsets)nulls.push(counts(eye.map(seed=>(seed+offset)>>>0)));
 const pairGroups=(await read(OUT+'/ANALYSIS.json')).tests.find(t=>t.test==='collision alchemy_ordered_both').eye_collision_groups;const signatures=pairGroups.map(seeds=>({seeds,signature:seeds.map(seed=>[Math.floor(seed*0.17127+1323.5903),seed>>>1])}));
 await save(OUT+'/ALCHEMY_SPACING_CONTROL.json',{posthoc:true,offset_menus:offsets.length,seeds_per_menu:eye.length,alchemy_evaluations:offsets.length*eye.length,observed,metrics:['ordered_both','unordered_both','AP_unordered','LC_unordered'],null:observed.map((v,i)=>({mean:nulls.reduce((a,x)=>a+x[i],0)/nulls.length,min:Math.min(...nulls.map(x=>x[i])),max:Math.max(...nulls.map(x=>x[i])),p_ge:(1+nulls.filter(x=>x[i]>=v).length)/1000})),ordered_pairs:signatures,all_ordered_pairs_share_initializers:signatures.every(x=>JSON.stringify(x.signature[0])===JSON.stringify(x.signature[1]))});nativeLog('Alchemy spacing control complete');
}
