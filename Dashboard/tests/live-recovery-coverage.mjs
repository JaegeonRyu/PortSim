// Start a disposable PortSim game with 3 vessels of 200 containers and
// -PortSimAutoStart -PortSimPlayback=4. Do not submit unrelated commands.
// Pass its absolute log path and the report output path. This runner starts its own local dashboard.
import assert from 'node:assert/strict';
import {readFile, writeFile, rename} from 'node:fs/promises';
import {setTimeout as sleep} from 'node:timers/promises';
import {createDashboardServer} from '../server.mjs';
import {incidentActions} from '../public/incident-model.mjs';

const [engineLog, output] = process.argv.slice(2);
if (!engineLog || !output) throw Error('Usage: node live-recovery-coverage.mjs <engine-log> <report-json>');
const started = Date.now(), endTime = 3600;
const makePlan = (type, action, earliest, trigger = 'immediate', variant = '') =>
 ({type, action, earliest, trigger, variant, key: [type, action, variant].filter(Boolean).join('/')});
const plan = [
 makePlan('agv','fail_reboot',220), makePlan('agv','fms_disconnect',220), makePlan('agv','fms_delay',220),
 makePlan('agv','fail',300,'immediate','loaded'), makePlan('agv','misdelivery',360),
 makePlan('agv','localization_loss',470), makePlan('agv','road_block',550,'moving'),
 makePlan('agv','fail_sensor_repair',700), makePlan('agv','worker_enter',850,'moving'),
 makePlan('agv','fail',950,'immediate','empty'),
 makePlan('sts','fail_release',250,'release'), makePlan('sts','restart_controller',320),
 makePlan('sts','fail_pickup',390,'pickup'), makePlan('sts','equipment_failure',500),
 makePlan('sts','agv_unavailable',680,'handover'), makePlan('sts','fail_reboot',820),
 makePlan('sts','fail_sensor_repair',1060), makePlan('sts','fail_gantry',1850), makePlan('sts','fail_hoist',2100),
 makePlan('rmg','fail_release',310,'release'), makePlan('rmg','fail_placement',360,'placing'),
 makePlan('rmg','restart_controller',430), makePlan('rmg','equipment_failure',510),
 makePlan('rmg','slot_occupied',600,'placing'), makePlan('rmg','height_mismatch',720,'placing'),
 makePlan('rmg','fail_pickup',800,'pickup'), makePlan('rmg','fail_reboot',900),
 makePlan('rmg','fail_sensor_repair',1120), makePlan('rmg','fail_gantry',2000)
].sort((a,b)=>a.earliest-b.earliest);
for (const type of ['agv','sts','rmg'])
 assert.deepEqual(new Set(plan.filter(p=>p.type===type).map(p=>p.action)),
  new Set(incidentActions[type].map(([action])=>action)), 'Incident coverage has drifted from the dashboard');
const report = {requested_rate:4, target_seconds:endTime, started_at:new Date(started).toISOString(),
 cases:plan.map(p=>({...p,attempts:[]})), batches:[], samples:[], events:[], checks:{individual_timers:[], isolated_agvs:{}}};
const server = createDashboardServer();
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const origin = 'http://127.0.0.1:'+server.address().port;
const done = new Set(['verified','rejected','timeout','not_exercised','cancelled']);
const retry = new Set(['rejected','timeout','not_exercised']);
let nextBatch = 0, lastCapture, lastSample = -Infinity, stale = 0, firstSequence, previousActors;
const seen = new Set();

const loaded = a=>a.stage===3 && a.on_deck_count>0 && a.cargo_actor;
const distance = (a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
function straightDistance(a) {
 let start=a.position_m, direction, straight=0;
 for(const waypoint of a.route??[]) {
  const end=waypoint.position_m, len=distance(start,end);
  if(len<.05)continue;
  const current=[(end[0]-start[0])/len,(end[1]-start[1])/len];
  if(direction&&direction[0]*current[0]+direction[1]*current[1]<.999)break;
  direction=current;straight+=len;start=end;
 }
 return straight;
}
function choose(c, actors, reserved) {
 let candidates=actors.filter(a=>a.type===c.type&&!reserved.has(a.id)&&!a.fault_scope&&!a.drive_failure&&!(a.incident_faults??[]).length);
 if(c.type==='agv'){
  candidates=candidates.filter(a=>a.speed_mps>.15&&a.position_m&&a.route?.length);
  if(c.action==='fail')candidates=candidates.filter(a=>c.variant==='loaded'?loaded(a):[5,6,7].includes(a.stage)&&!a.on_deck_count);
  if(c.action==='misdelivery')candidates=candidates.filter(loaded).sort((a,b)=>straightDistance(b)-straightDistance(a));
  if(['worker_enter','road_block'].includes(c.action))
   candidates=candidates.filter(a=>straightDistance(a)>45&&a.speed_mps<5).sort((a,b)=>straightDistance(b)-straightDistance(a));
  return candidates[0];
 }
 candidates=candidates.filter(a=>a.busy&&a.cargo&&a.cargo!=='None');
 if(c.trigger==='pickup')candidates=candidates.filter(a=>a.stage===1||a.stage===2&&!a.retained_load);
 else if(c.trigger==='release')candidates=candidates.filter(a=>[4,5].includes(a.stage)&&a.retained_load&&a.destination_ready);
 else if(c.trigger==='placing')candidates=candidates.filter(a=>[3,4,5].includes(a.stage)&&a.retained_load);
 else if(c.trigger==='handover')candidates=candidates.filter(a=>[4,5].includes(a.stage)&&a.retained_load&&a.destination_ready);
 else if(c.action==='fail_hoist')candidates=candidates.filter(a=>a.retained_load);
 else if(['equipment_failure','restart_controller','fail_gantry'].includes(c.action))
  candidates.sort((a,b)=>Number(a.retained_load)-Number(b.retained_load)||a.stage-b.stage);
 return candidates[0];
}
async function command(s, body) {
 const response=await fetch(origin+'/api/equipment-command',{method:'POST',signal:AbortSignal.timeout(8000),
  headers:{Origin:origin,'Content-Type':'application/json'},
  body:JSON.stringify({run_id:s.run_id,control_session:s.control_session,...body})});
 const value=await response.json();
 return {...value,httpStatus:response.status};
}
async function schedule(s) {
 if(s.simulation_seconds<nextBatch||report.batches.length>=23||s.simulation_seconds>3100)return;
 const active=report.cases.flatMap(c=>c.attempts.filter(a=>!a.step||a.step.recovered_at<0&&!done.has(a.step.state)));
 const reserved=new Set(active.map(a=>a.actor_id));
 const unavailableSTS=active.filter(a=>a.type==='sts').length;
 let newSTS=0;
 const selected=[];
 for(const c of report.cases){
  const previous=c.attempts.at(-1);
  if(c.earliest>s.simulation_seconds||c.attempts.length>=2||previous&&!retry.has(previous.step?.state))continue;
  if(c.type==='sts'&&newSTS+unavailableSTS>=4)continue;
  const a=choose(c,s.actors,reserved);
  if(!a)continue;
  selected.push([c,a]);reserved.add(a.id);newSTS+=Number(c.type==='sts');
  if(selected.length===7)break;
 }
 if(!selected.length)return;
 const steps=selected.map(([c,a])=>({actor_id:a.id,action:c.action,trigger:c.trigger,delay:0,
  ...(c.action==='worker_enter'?{worker_distance_m:35}:c.action==='fail'?{control_radius_m:1.5}:{})}));
 const result=await command(s,{action:'scenario_start',name:'Recovery coverage '+(report.batches.length+1),steps});
 if(result.httpStatus===409)return;
 if(result.httpStatus!==202)throw Error(result.message);
 report.batches.push({id:result.id,queued_at:s.simulation_seconds,keys:selected.map(([c])=>c.key)});
 for(const [c,a] of selected)c.attempts.push({run_id:result.id,actor_id:a.id,actor_name:a.name,type:c.type,queued_at:s.simulation_seconds,stage_at_selection:a.stage});
 nextBatch=s.simulation_seconds+140;
 console.log('QUEUED',Math.round(s.simulation_seconds),selected.map(([c,a])=>c.key+'@'+a.name).join(', '));
}
async function observe(s, byId) {
 const runs=new Map((s.incident_scenarios??[]).map(r=>[r.id,r]));
 for(const c of report.cases)for(const a of c.attempts){
  const accepted=s.command_results?.find(q=>q.id===a.run_id);
  if(accepted?.status==='rejected'&&!a.step){a.step={state:'rejected',message:accepted.message};continue;}
  const step=runs.get(a.run_id)?.steps.find(q=>q.actor_id===a.actor_id&&q.action===c.action);
  if(!step)continue;
  const previous=a.step?.state;
  a.step={...step,cargo_name:byId.get(step.cargo)?.name,cargo_state:byId.get(step.cargo)?.state};
  if(step.applied_at>=0&&!a.application) {
   a.application={time:step.applied_at,delivered:s.delivered,stage:byId.get(a.actor_id)?.stage};
   console.log('APPLIED',c.key,a.actor_name,step.applied_at.toFixed(1));
  }
  if(step.recovered_at>=0&&!a.recovery){
   const duration=step.recovered_at-step.applied_at;
   a.recovery={time:step.recovered_at,elapsed:duration,planned:step.recovery_seconds};
   if(step.recovery_seconds>0&&duration+.15<step.recovery_seconds)
    report.checks.individual_timers.push({key:c.key,actor:a.actor_name,elapsed:duration,planned:step.recovery_seconds});
  }
  if(done.has(step.state)&&previous!==step.state)console.log('OUTCOME',c.key,a.actor_name,step.state,step.message);
  if(['worker_enter','road_block'].includes(c.action)&&step.state==='active'&&step.response_observed&&
    s.simulation_seconds-step.applied_at>=40&&!a.manual_clear) {
   const result=await command(s,{action:'incident_clear',actor_id:a.actor_id,fault_action:c.action});
   if(result.httpStatus===202)a.manual_clear={at:s.simulation_seconds,id:result.id};
   else if(result.httpStatus!==409)a.manual_clear={error:result.message,at:s.simulation_seconds};
  }
  if(a.manual_clear?.id){
   const result=s.command_results?.find(q=>q.id===a.manual_clear.id);
   if(result?.status==='rejected'){a.manual_clear_attempts??=[];a.manual_clear_attempts.push(result.message);delete a.manual_clear;}
  }
 }
 const observedAGVs=s.actors.filter(a=>a.type==='agv');
 for(const a of observedAGVs)assert(!a.loaded_recovery_active,'Reach stacker recovery was activated');
 for(const zone of s.incident_road_closures??[])if(zone.kind==='agv_drive_failure') {
  const actor=byId.get(zone.cause_actor);
  const row=report.checks.isolated_agvs[zone.cause_actor]??={name:actor?.name,start:s.simulation_seconds,
   delivered_at_start:s.delivered,stopped:true,other_agvs:[]};
  row.last=s.simulation_seconds;row.delivered_at_last=s.delivered;row.stopped&&=(actor?.speed_mps??Infinity)<.02;
  for(const a of observedAGVs)if(a.id!==actor?.id&&a.position_m&&previousActors?.get(a.id)?.position_m&&
   distance(a.position_m,previousActors.get(a.id).position_m)>.1&&!row.other_agvs.includes(a.name))row.other_agvs.push(a.name);
 }
 for(const [id,row] of Object.entries(report.checks.isolated_agvs))if(!row.reopened&&
   !(s.incident_road_closures??[]).some(z=>z.kind==='agv_drive_failure'&&z.cause_actor===id))
   row.reopened={time:s.simulation_seconds,delivered:s.delivered,drive_fault:!!byId.get(id)?.drive_failure};
 for(const e of s.recovery_events??[])if(e.sequence>firstSequence&&!seen.has(e.sequence)){
  seen.add(e.sequence);
  report.events.push({...e,cause_name:byId.get(e.cause_actor)?.name,to_name:byId.get(e.to_actor)?.name});
 }
 const cargo=s.incident_timing.cargo;
 assert.equal(cargo.length,600,'Manifest count changed');
 assert.equal(new Set(cargo.map(c=>c.actor_id)).size,cargo.length,'Duplicate manifest cargo');
 let owners={};
 for(const c of cargo){const owner=byId.get(c.actor_id)?.state??'missing';owners[owner]=(owners[owner]??0)+1;}
 assert(!owners.missing&&!owners.ReachStacker,'Missing cargo or R/S ownership');
 return owners;
}
async function persist() {
 await writeFile(output+'.tmp',JSON.stringify(report,null,2),'utf8');
 await rename(output+'.tmp',output);
}
try {
 for(let polls=0;polls<21600;polls++){
  const {state:s,live}=await fetch(origin+'/api/state',{signal:AbortSignal.timeout(8000)}).then(r=>r.json());
  if(!live||!s||Date.parse(s.generated_at)<started||s.generated_at===lastCapture){
   if(++stale%20===0){
    const log=await readFile(engineLog,'utf8').catch(()=>'');
    const fault=log.match(/(?:PORTSIM_SITE_FAIL:|SITE_LOGISTICS_FAIL:|Fatal error:)[^\r\n]*/g)?.at(-1);
    if(fault)throw Error(fault);
   }
   if(stale>(previousActors?180:400))throw Error('Engine telemetry stopped publishing');
   await sleep(250);continue;
  }
  stale=0;lastCapture=s.generated_at;
  if(!report.run_id&&s.simulation_seconds<10){await sleep(250);continue;}
  assert.equal(s.playback_rate,4);
  assert(s.incident_control_version>=4&&s.incident_timing?.cargo);
  assert(!report.run_id||report.run_id===s.run_id,'Simulation reset');
  report.run_id=s.run_id;
  firstSequence??=Math.max(0,...(s.recovery_events??[]).map(e=>e.sequence));
  const byId=new Map(s.actors.map(a=>[a.id,a]));
  report.last={time:s.simulation_seconds,observed:s.incident_timing.clock_seconds,delivered:s.delivered,
   rate:s.actual_playback_rate,fault:s.fault,owners:await observe(s,byId),
   cranes:s.actors.filter(a=>['sts','rmg'].includes(a.type)&&a.performance).map(a=>({name:a.name,type:a.type,...a.performance}))};
  if(s.fault)throw Error(s.fault);
  previousActors=byId;
  if(s.simulation_seconds>=endTime){report.reached_target=true;break;}
  await schedule(s);
  if(s.simulation_seconds-lastSample>=30){
   if(Math.floor(lastSample/300)<Math.floor(s.simulation_seconds/300))
    console.log('PROGRESS',Math.floor(s.simulation_seconds),'yard',s.delivered,'cases applied',report.cases.filter(c=>c.attempts.some(a=>a.application)).length);
   lastSample=s.simulation_seconds;report.samples.push({time:lastSample,delivered:s.delivered,rate:s.actual_playback_rate});await persist();
  }
  await sleep(250);
 }
 if(!report.reached_target)throw Error('Observation window ended before one hour');
}catch(error){report.error=error.message;process.exitCode=1;}
finally {
 report.finished_at=new Date().toISOString();
 report.summary=report.cases.map(c=>{
  const a=c.attempts.find(x=>x.step?.state==='verified')??c.attempts.at(-1);
  const step=a?.step;
  return {key:c.key,actor:a?.actor_name,state:step?.state??'unattempted',observed:!!step?.response_observed,applied:step?.applied_at,
   recovered:step?.recovered_at,duration:step?.recovery_seconds,cargo:a?.step?.cargo_name,cargo_state:a?.step?.cargo_state,
   message:step?.message,within_observation:step?.applied_at>=0&&step.applied_at+step.recovery_seconds<=endTime};
 });
 report.coverage_pass=!!report.reached_target&&!report.error&&!report.checks.individual_timers.length&&
  Object.values(report.checks.isolated_agvs).every(row=>row.stopped&&(!row.reopened||!row.reopened.drive_fault))&&
  report.summary.every(s=>s.state==='verified'||(
    s.observed&&s.duration>=endTime&&s.state==='active'&&!s.within_observation));
 if(!report.coverage_pass)process.exitCode=1;
 await persist();
 console.log('FINAL',JSON.stringify({reached:report.reached_target,error:report.error,time:report.last?.time,
  delivered:report.last?.delivered,batches:report.batches.length,summary:report.summary}));
 server.closeAllConnections();server.close();
}
