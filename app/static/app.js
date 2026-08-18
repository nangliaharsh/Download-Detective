const $ = s => document.querySelector(s);
const root = $("#root");
const state = {files:[], analysis:null, selected:new Set()};

root.value = `${location.hostname === "localhost" ? "" : ""}${window.__DEFAULT_ROOT || ""}`;
$("#useDefault").onclick = () => { root.value = ""; toast("Enter your Downloads path, e.g. C:\\Users\\You\\Downloads"); };

function bytes(n){
  if(n<1024) return `${n} B`;
  const u=["KB","MB","GB","TB"]; let i=-1;
  do{n/=1024;i++}while(n>=1024&&i<u.length-1);
  return `${n.toFixed(n>=100?0:1)} ${u[i]}`;
}
function toast(msg){const t=$("#toast");t.textContent=msg;t.classList.add("show");setTimeout(()=>t.classList.remove("show"),2600)}
function item(f, checked=false, reason=""){
  return `<label class="item"><input type="checkbox" data-path="${encodeURIComponent(f.path)}" ${checked?"checked":""}>
  <div class="item-main"><div class="item-title">${escapeHtml(f.name)}</div><div class="meta">${escapeHtml(f.category)} · ${bytes(f.size)}${reason?" · "+escapeHtml(reason):""}</div></div></label>`
}
function escapeHtml(x){return String(x).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}

async function scan(){
  let p=root.value.trim();
  if(!p){toast("Enter the full local path to scan.");return}
  $("#status").textContent="Scanning and analyzing…";
  try{
    const r=await fetch("/api/scan",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({root:p})});
    const d=await r.json(); if(!r.ok) throw new Error(d.detail||"Scan failed");
    state.analysis=d; state.files=[];
    const all=await fetch("/api/files").then(x=>x.json()); state.files=all.files;
    render(d); $("#status").textContent=`Scan complete · ${d.total_files} files analyzed`;
  }catch(e){$("#status").textContent=e.message;toast(e.message)}
}
function render(d){
  $("#fileCount").textContent=d.total_files.toLocaleString();
  $("#storage").textContent=bytes(d.total_bytes);
  $("#duplicateCount").textContent=d.duplicates.length;
  $("#largeCount").textContent=d.large.length;
  $("#staleCount").textContent=d.stale.length;

  const dup=d.duplicates.flatMap(g=>g.files.slice(1).map(f=>({...f,reason:`duplicate group · ${g.count} copies`})));
  $("#duplicates").className="list";
  $("#duplicates").innerHTML=dup.length?dup.slice(0,30).map(f=>item(f,state.selected.has(f.path),f.reason)).join(""):"<div class='empty'>No identical files found.</div>";

  $("#stale").className="list";
  $("#stale").innerHTML=d.stale.length?d.stale.slice(0,12).map(f=>item(f,state.selected.has(f.path),"potentially stale")).join(""):"<div class='empty'>No potentially stale files found.</div>";

  const entries=Object.entries(d.categories).sort((a,b)=>b[1]-a[1]);
  const max=Math.max(...entries.map(x=>x[1]),1);
  $("#categories").className="bars";
  $("#categories").innerHTML=entries.map(([k,v])=>`<div class="bar-row"><span>${escapeHtml(k)}</span><div class="bar"><i style="width:${v/max*100}%"></i></div><span>${v} files</span></div>`).join("");
  document.querySelectorAll('input[data-path]').forEach(cb=>cb.onchange=()=>{const p=decodeURIComponent(cb.dataset.path);cb.checked?state.selected.add(p):state.selected.delete(p)});
}
$("#scanBtn").onclick=scan;
$("#reviewBtn").onclick=async()=>{
  if(!state.selected.size){toast("Select at least one candidate first.");return}
  const action=confirm(`Apply safe archive action to ${state.selected.size} selected file(s)?\n\nFiles are moved to _Detective_Archive and can be restored with Undo.`)?"archive":null;
  if(!action)return;
  const r=await fetch("/api/actions",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({action,paths:[...state.selected]})});
  const d=await r.json(); const ok=d.results?.filter(x=>x.status==="moved").length||0;
  toast(`${ok} file(s) archived. You can undo the latest action.`);
  state.selected.clear(); await scan();
};
$("#selectDup").onclick=()=>{
  document.querySelectorAll("#duplicates input").forEach(cb=>{cb.checked=true;state.selected.add(decodeURIComponent(cb.dataset.path))});
};
