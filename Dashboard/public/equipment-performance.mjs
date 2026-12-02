const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const time=n=>Number.isFinite(n)&&n>0;
const count=n=>Number.isInteger(n)&&n>=0;
export function equipmentPerformance(actor){
 const p=actor?.performance;
 if(![1,2].includes(p?.schema_version))return {utilization:null,crane:null,berth:null};
 const observed=p.observed_seconds,working=p.working_seconds,b=p.berth;
 return {
  utilization:['sts','rmg','agv','rs'].includes(actor.type)&&time(observed)&&Number.isFinite(working)&&working>=0&&working<=observed?working/observed*100:null,
  crane:['sts','rmg'].includes(actor.type)&&p.schema_version===2&&Number.isFinite(p.crane_containers_per_hour)&&p.crane_containers_per_hour>=0?p.crane_containers_per_hour:null,
  berth:actor.type==='vessel'&&time(b?.operation_seconds)&&count(b?.handled_containers)?b.handled_containers*3600/b.operation_seconds:null
 };
}
export function performanceColumnsFor(actors,{compact=false}={}){
 return {showCrane:!compact&&actors.some(a=>['sts','rmg'].includes(a.type)),showBerth:actors.some(a=>a.type==='vessel')};
}
export function renderEquipmentPerformance(actor,{compact=false,showCrane=!compact,showBerth=true}={}){
 const result=equipmentPerformance(actor),p=actor?.performance;
 const cell=(value,title)=>`<td class="performance-cell mono ${value===null?'muted':''}" title="${esc(title)}">${value===null?'—':value.toLocaleString('ko-KR',{minimumFractionDigits:1,maximumFractionDigits:1})}</td>`;
 const utilization=Number.isFinite(p?.observed_seconds)?`실제 작업 ${p.working_seconds?.toFixed(1)??'—'}초 ÷ 관측 운용 ${p.observed_seconds.toFixed(1)}초 × 100. 대기·고장은 작업시간에서 제외합니다.`:'관측 작업시간 기록이 없습니다. 새 엔진 실행부터 측정합니다.';
 const utilizationCell=cell(result.utilization,utilization);
 const crane=actor?.type==='sts'?`GMPH: ${p?.gross_moves??'—'} Moves ÷ 첫 잠금부터 마지막 해제까지. NMPH: 고장·정지 지연 제외. AGV 대기는 포함.`:`RMG MPH: ${p?.gross_moves??'—'} Moves ÷ 실제 가동시간. 유효 ${p?.productive_moves??'—'}, 재조작 ${p?.rehandle_moves??'—'} Moves.`;
 const secondary=actor?.type==='sts'?`GMPH · NMPH ${Number.isFinite(p?.nmph)?p.nmph.toFixed(1):'—'}`:`MPH · 유효 ${Number.isFinite(p?.productive_mph)?p.productive_mph.toFixed(1):'—'}`;
 const craneCell=cell(result.crane,crane).replace('</td>',`<small class="productivity-basis">${esc(secondary)}</small></td>`);
 const berth=actor?.type==='vessel'&&p?.berth?`선석 ${p.berth.berth_id}: 하역 인계·선박 적재 완료 ${p.berth.handled_containers}개 ÷ 해당 선석 작업시간.`:'선석 생산성은 선박 행에서 확인합니다.';
 const empty='<td class="performance-cell"></td>';
 const berthCell=actor?.type==='vessel'?cell(result.berth,berth):empty;
 return utilizationCell+(showCrane?(['sts','rmg'].includes(actor?.type)?craneCell:empty):'')+(showBerth?berthCell:'');
}

export function renderAGVAverageUtilization(actors){
 const values=actors.filter(a=>a.type==='agv'&&a.state==='working').map(a=>equipmentPerformance(a).utilization).filter(v=>v!==null);
 const average=values.length?values.reduce((sum,v)=>sum+v,0)/values.length:null;
 return '<span class="agv-average-utilization" title="전체 AGV 중 현재 작업 중인 AGV의 가동률 산술평균입니다. 검색·페이지와 무관하며 미관측 값은 제외합니다.">AGV 평균 '+(average===null?'—':average.toLocaleString('ko-KR',{minimumFractionDigits:1,maximumFractionDigits:1})+'%')+' ('+values.length+'대)</span>';
}
