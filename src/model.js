import Papa from 'papaparse';
export const fields = ['calls_handled','first_contact_resolved','handling_seconds','csat_positive','csat_responses','quality_points','quality_reviews'];
export const metricDefs = [
  {key:'calls',label:'Calls handled',suffix:'',target:null,help:'Call volume for the active selection.'},
  {key:'resolution',label:'Resolution',suffix:'%',target:80,help:'First-contact resolved calls ÷ calls handled. Target ≥80%.'},
  {key:'satisfaction',label:'Satisfaction',suffix:'%',target:85,help:'Positive survey responses ÷ all survey responses. Target ≥85%.'},
  {key:'handling',label:'Handling time',suffix:' min',target:8,help:'Talk + hold + after-call seconds ÷ calls handled ÷ 60. Target ≤8 min.'},
  {key:'quality',label:'Quality score',suffix:'/100',target:90,help:'Total quality review points ÷ reviews. Target ≥90/100.'}
];
// Python uses ties-to-even for exact halfway values; preserve the original display.
export const format = (v,suffix='') => {
  if(v==null)return 'N/A';
  const scaled=v*10, floor=Math.floor(scaled);
  const rounded=scaled-floor===0.5 ? (floor%2===0?floor:floor+1)/10 : v;
  return rounded.toFixed(1)+suffix;
};
export function parseCSV(text) {
  const result=Papa.parse(text,{header:true,skipEmptyLines:true});
  if(result.errors.length) throw Error('Could not read sample CSV: '+result.errors[0].message);
  return result.data;
}
export function validateData(agents,performance) {
  const agentFields=['agent_id','agent_name','team_id','team_name'];
  if(!agents.length) throw Error('The agent roster is empty.');
  const roster=new Map(), teams=new Map(), names=new Map();
  for(const a of agents){
    for(const k of agentFields) if(typeof a[k] !== 'string' || !a[k].trim()) throw Error(`Agent field ${k} must not be blank.`);
    const agent=Object.fromEntries(agentFields.map(k=>[k,a[k].trim()]));
    if(roster.has(agent.agent_id)) throw Error('Agent IDs must be unique.');
    if((teams.has(agent.team_id)&&teams.get(agent.team_id)!==agent.team_name)||(names.has(agent.team_name)&&names.get(agent.team_name)!==agent.team_id)) throw Error('Team IDs and names must match uniquely.');
    roster.set(agent.agent_id,agent);teams.set(agent.team_id,agent.team_name);names.set(agent.team_name,agent.team_id);
  }
  const seen=new Set();
  return performance.map(p=>{
    for(const k of ['date','agent_id',...fields]) if(!(k in p)) throw Error(`Performance data is missing ${k}.`);
    const id=String(p.agent_id??'').trim();
    if(!roster.has(id)) throw Error('Performance data contains an unknown agent ID.');
    if(!/^\d{4}-\d{2}-\d{2}$/.test(p.date)||!Number.isFinite(Date.parse(p.date))||new Date(p.date).toISOString().slice(0,10)!==p.date) throw Error('Dates must be valid calendar dates in YYYY-MM-DD format.');
    const key=p.date+id;if(seen.has(key))throw Error('Duplicate agent-date rows are not allowed.');seen.add(key);
    const r={...roster.get(id),date:p.date};
    for(const k of fields){
      const v=p[k]==null||String(p[k]).trim()===''?null:Number(p[k]);
      if(v!==null&&(!Number.isFinite(v)||v<0||(k!=='quality_points'&&!Number.isInteger(v))))throw Error(`${k} must contain finite nonnegative ${k==='quality_points'?'numbers':'whole numbers'}.`);
      r[k]=v;
    }
    if(r.calls_handled===null)throw Error('Calls handled must be present for every row.');
    for(const [n,d,f] of [['first_contact_resolved','calls_handled',1],['csat_positive','csat_responses',1],['quality_points','quality_reviews',100]]){
      if(d!=='calls_handled'&&(r[n]===null)!==(r[d]===null))throw Error(`${n} and ${d} must both be present or both missing.`);
      if(r[n]!==null&&r[d]!==null&&r[n]>r[d]*f)throw Error(`${n} exceeds the allowed total for ${d}.`);
    }
    if(r.calls_handled===0&&r.handling_seconds>0)throw Error('Handling time must be zero when no calls were handled.');
    return r;
  }).sort((a,b)=>a.date.localeCompare(b.date)||a.agent_id.localeCompare(b.agent_id));
}
export function calculate(rows){
  const sum=k=>rows.reduce((s,r)=>s+(r[k]??0),0);
  const ratio=(n,d,f=1)=>!rows.length||rows.some(r=>r[n]==null||r[d]==null)||!sum(d)?null:f*sum(n)/sum(d);
  return {calls:sum('calls_handled'),resolution:ratio('first_contact_resolved','calls_handled',100),satisfaction:ratio('csat_positive','csat_responses',100),handling:ratio('handling_seconds','calls_handled',1/60),quality:ratio('quality_points','quality_reviews'),responses:sum('csat_responses'),reviews:sum('quality_reviews')};
}
export function assess(m){
  const ready={Quality:m.quality!=null&&m.reviews>=3,Resolution:m.resolution!=null&&m.calls>=20,Satisfaction:m.satisfaction!=null&&m.responses>=5,'Handling time':m.handling!=null&&m.calls>=20};
  const insufficient=Object.keys(ready).filter(k=>!ready[k]), priorities=[];
  const add=(key,title,evidence,action,urgent)=>priorities.push({key,title,evidence,action,urgent,urgency:urgent?'Immediate coaching':'Coaching recommended'});
  if(ready.Quality&&m.quality<90)add('quality','Accuracy & communication',`Quality ${format(m.quality)}/100 · Sample target ≥90 · ${m.reviews} reviews`,'Review a recent quality assessment together. Practice accurate answers and a clear call summary.',m.quality<85);
  if(ready.Resolution&&m.resolution<80)add('resolution','Issue resolution',`Resolution ${format(m.resolution,'%')} · Sample target ≥80% · ${m.calls} calls`,'Review repeat-contact scenarios. Practice diagnosis and confirm the issue is resolved before closing.',m.resolution<75);
  if(ready.Satisfaction&&m.satisfaction<85)add('satisfaction','Customer communication',`Satisfaction ${format(m.satisfaction,'%')} · Sample target ≥85% · ${m.responses} responses`,'Review available customer feedback. Practice listening, explaining the next step, and checking understanding.',m.satisfaction<80);
  if(ready['Handling time']&&ready.Quality&&ready.Resolution&&m.handling>8&&m.quality>=90&&m.resolution>=80)add('handling','Workflow efficiency',`Handling time ${format(m.handling)} min · Sample target ≤8 min · ${m.calls} calls`,'Review hold time and after-call work for avoidable steps while maintaining quality and resolution.',m.handling>10);
  return {priorities:priorities.slice(0,3),insufficient,status:priorities.length?`${Math.min(3,priorities.length)} coaching priorities`:insufficient.length?'Not enough data for a complete coaching assessment':'Maintain current performance'};
}
export const filterRecords=(rows,teams,start,end)=>rows.filter(r=>teams.includes(r.team_name)&&r.date>=start&&r.date<=end);
export function weeklyMetrics(rows){
  const weeks=new Map();for(const row of rows){const d=new Date(row.date+'T00:00:00Z');d.setUTCDate(d.getUTCDate()-(d.getUTCDay()+6)%7);const w=d.toISOString().slice(0,10);if(!weeks.has(w))weeks.set(w,[]);weeks.get(w).push(row);}
  return [...weeks].sort(([a],[b])=>a.localeCompare(b)).map(([week,records])=>({week,...calculate(records)}));
}
export function summarize(rows){
  const groups=new Map();for(const r of rows){if(!groups.has(r.agent_id))groups.set(r.agent_id,[]);groups.get(r.agent_id).push(r);}
  return [...groups].sort(([a],[b])=>a.localeCompare(b)).map(([id,records])=>({id,name:records[0].agent_name,team:records[0].team_name,records,metrics:calculate(records),assessment:assess(calculate(records))}));
}
export const urgentCount=a=>a.assessment.priorities.filter(p=>p.urgent).length;
export const coachingQueue=agents=>agents.filter(a=>a.assessment.priorities.length).sort((a,b)=>urgentCount(b)-urgentCount(a)||b.assessment.priorities.length-a.assessment.priorities.length||a.name.localeCompare(b.name));
