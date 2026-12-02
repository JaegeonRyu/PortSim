import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createDashboardServer} from '../server.mjs';
import {equipmentPerformance,renderEquipmentPerformance,performanceColumnsFor,renderAGVAverageUtilization} from '../public/equipment-performance.mjs';
const actor=(type='sts')=>({type,performance:{schema_version:2,crane_containers_per_hour:30,nmph:36,gross_moves:30,productive_moves:25,rehandle_moves:5,productive_mph:50,observed_seconds:3600,working_seconds:1800,handled_containers:30,berth:{berth_id:1,handled_containers:80,operation_seconds:7200}}});
test('utilization and crane productivity use gross observation hours',()=>{
 assert.deepEqual(equipmentPerformance(actor()),{utilization:50,crane:30,berth:null});
 const a=actor();a.performance.observed_seconds=7200;a.performance.crane_containers_per_hour=15;assert.deepEqual(equipmentPerformance(a),{utilization:25,crane:15,berth:null});
});
test('only applicable equipment and berth rows receive each metric',()=>{
 assert.deepEqual(equipmentPerformance(actor('agv')),{utilization:50,crane:null,berth:null});
 assert.deepEqual(equipmentPerformance(actor('rmg')),{utilization:50,crane:30,berth:null});
 assert.deepEqual(equipmentPerformance(actor('rs')),{utilization:50,crane:null,berth:null});
 assert.deepEqual(equipmentPerformance(actor('vessel')),{utilization:null,crane:null,berth:40});
 assert.deepEqual(equipmentPerformance(actor('sts')),{utilization:50,crane:30,berth:null});
 assert.deepEqual(equipmentPerformance(actor('container')),{utilization:null,crane:null,berth:null});
});
test('missing and zero duration stay unknown, while an observed idle crane has valid zeros',()=>{
 assert.deepEqual(equipmentPerformance({type:'sts'}),{utilization:null,crane:null,berth:null});
 const a=actor();a.performance.observed_seconds=0;a.performance.crane_containers_per_hour=null;a.performance.berth.operation_seconds=0;
 assert.deepEqual(equipmentPerformance(a),{utilization:null,crane:null,berth:null});
 a.performance.observed_seconds=3600;a.performance.working_seconds=0;a.performance.handled_containers=0;a.performance.crane_containers_per_hour=0;
 assert.deepEqual(equipmentPerformance(a),{utilization:0,crane:0,berth:null});
 a.performance.working_seconds=4000;assert.equal(equipmentPerformance(a).utilization,null);
});
test('rendered cells explain the denominators and escape engine labels',()=>{
 const a=actor();a.performance.berth.berth_id='<script>';
 const html=renderEquipmentPerformance(a),compact=renderEquipmentPerformance(a,{compact:true}),
  vesselCompact=renderEquipmentPerformance(actor('vessel'),{compact:true});
 assert.equal((html.match(/<td /g)||[]).length,3);assert.equal((compact.match(/<td /g)||[]).length,2);
 assert.match(vesselCompact,/40\.0/);
 assert.match(html,/50\.0/);assert.match(html,/30\.0/);assert.match(html,/<td class="performance-cell"><\/td>/);
 assert.doesNotMatch(html,/선석 1:/);
 assert.doesNotMatch(html,/&lt;script&gt;|<script>/);
 const vessel=actor('vessel');vessel.performance.berth.berth_id='<script>';
 assert.match(renderEquipmentPerformance(vessel),/&lt;script&gt;/);
});
test('both tables show utilization and vessel-only berth productivity; explorer adds crane productivity',async t=>{
 const app=await readFile(new URL('../public/app.mjs',import.meta.url),'utf8');
 assert.match(app,/performanceColumnsFor\(all,/);
 assert.match(app,/\$\{showCrane\?'<th/);assert.match(app,/\$\{showBerth\?'<th/);
 assert.match(app,/renderEquipmentPerformance\(a,\{showCrane,showBerth\}\)/);
 assert.match(app,/colspan="\$\{columnCount\}"/);
 assert.match(app,/b\.dataset\.view==='equipment'&&view!=='equipment'\)filter='all'/);
 assert.match(app,/setInterval\(poll,1000\)/);
 const server=createDashboardServer();await new Promise(r=>server.listen(0,'127.0.0.1',r));
 t.after(()=>server.close());const response=await fetch(`http://127.0.0.1:${server.address().port}/equipment-performance.mjs`);
 assert.equal(response.status,200);assert.match(await response.text(),/export function equipmentPerformance/);
});

test('productivity columns follow equipment type and old observations are not relabeled',()=>{
 for(const type of ['sts','rmg','vessel','agv','rs','container','yard','other']){
  const columns=performanceColumnsFor([actor(type)]);
  assert.equal(columns.showCrane,['sts','rmg'].includes(type));assert.equal(columns.showBerth,type==='vessel');
  assert.equal((renderEquipmentPerformance(actor(type),columns).match(/<td /g)||[]).length,1+Number(columns.showCrane)+Number(columns.showBerth));
 }
 const old=actor();old.performance.schema_version=1;assert.equal(equipmentPerformance(old).crane,null);
 assert.match(renderEquipmentPerformance(actor()),/GMPH/);assert.match(renderEquipmentPerformance(actor()),/NMPH 36.0/);
 assert.match(renderEquipmentPerformance(actor('rmg')),/유효 50.0/);
});

test('AGV average uses all working AGVs with valid observations only',()=>{
 const working=(percent)=>({...actor('agv'),state:'working',performance:{schema_version:2,observed_seconds:100,working_seconds:percent}});
 const fleet=[working(20),working(80),{...working(100),state:'idle'},{...working(100),state:'fault'},{...working(100),type:'sts'},{type:'agv',state:'working'}];
 assert.ok(renderAGVAverageUtilization(fleet).includes('AGV 평균 50.0% (2대)'));
 assert.ok(renderAGVAverageUtilization([]).includes('AGV 평균 — (0대)'));
 assert.ok(renderAGVAverageUtilization([working(0)]).includes('AGV 평균 0.0% (1대)'));
});
