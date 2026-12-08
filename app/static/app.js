let chart;
const $ = id => document.getElementById(id);
function stateClass(state){return String(state||"unknown").toLowerCase().replaceAll(" ","_");}
function showEmpty(el,message){el.innerHTML="";const p=document.createElement("p");p.textContent=message;p.style.color="#8fa1ba";el.appendChild(p);}
function addText(parent,text,tag="span",className=""){const node=document.createElement(tag);node.textContent=text??"—";if(className)node.className=className;parent.appendChild(node);return node;}
async function loadDashboard(){
  $("refresh").disabled=true;$("refresh").textContent="Refreshing…";
  try{
    const response=await fetch("/api/dashboard");
    if(!response.ok)throw new Error("Unable to retrieve dashboard data ("+response.status+")");
    const data=await response.json();render(data);
  }catch(error){$("warnings").classList.remove("hidden");$("warnings").textContent=error.message;}
  finally{$("refresh").disabled=false;$("refresh").textContent="Refresh data";}
}
function render(data){
  $("mode").textContent=data.mode==="demo"?"DEMO MODE":"LIVE AWS";
  $("region").textContent="Region: "+data.region;
  $("checked").textContent="Last checked: "+new Date(data.checked_at).toLocaleString();
  $("ec2-total").textContent=data.summary.ec2_total;$("ec2-running").textContent=data.summary.ec2_running+" running";
  $("s3-total").textContent=data.summary.s3_buckets;$("alarm-count").textContent=data.summary.alarms_in_alarm;
  $("alarm-ok").textContent=data.summary.alarms_ok+" OK";$("ec2-stopped").textContent=data.summary.ec2_stopped;
  const warnings=data.warnings||[];
  $("warnings").classList.toggle("hidden",warnings.length===0);
  $("warnings").textContent=warnings.join(" · ");
  $("instance-count").textContent=data.ec2.length;
  const rows=$("instances");rows.innerHTML="";
  if(!data.ec2.length)showEmpty(rows,"No EC2 instances returned.");
  data.ec2.forEach(item=>{
    const tr=document.createElement("tr");
    const name=document.createElement("td");name.textContent=item.name;
    const id=document.createElement("td");id.textContent=item.instance_id;
    const type=document.createElement("td");type.textContent=item.instance_type;
    const state=document.createElement("td");addText(state,item.state,"span","state "+stateClass(item.state));
    tr.append(name,id,type,state);rows.appendChild(tr);
  });
  $("bucket-count").textContent=data.s3.length;
  const buckets=$("buckets");buckets.innerHTML="";
  if(!data.s3.length)showEmpty(buckets,"No buckets returned.");
  data.s3.forEach(item=>{const row=document.createElement("div");row.className="bucket";addText(row,item.name);addText(row,item.created||"Date unavailable");buckets.appendChild(row);});
  $("alarm-total").textContent=data.alarms.length;
  const alarms=$("alarms");alarms.innerHTML="";
  if(!data.alarms.length)showEmpty(alarms,"No CloudWatch alarms returned.");
  data.alarms.forEach(item=>{const row=document.createElement("div");row.className="alarm-item";const left=document.createElement("div");addText(left,item.name,"strong");addText(left,item.reason||"No reason provided","small");addText(row,item.state,"span","state "+stateClass(item.state));row.prepend(left);alarms.appendChild(row);});
  if(chart)chart.destroy();
  chart=new Chart($("instance-chart"),{type:"doughnut",data:{labels:["Running","Stopped","Other"],datasets:[{data:[data.summary.ec2_running,data.summary.ec2_stopped,Math.max(0,data.summary.ec2_total-data.summary.ec2_running-data.summary.ec2_stopped)]}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:"bottom",labels:{color:"#c6d3e5"}}}}});
}
$("refresh").addEventListener("click",loadDashboard);
loadDashboard();
