"""
FLOWDESK - Modern Todo & Workflow Management App
Run: pip install flask && python flowdesk_app.py
Then open: http://localhost:5000
"""

from flask import Flask, jsonify, request, render_template_string
import json
from datetime import datetime

app = Flask(__name__)

# ── In-memory data store ───────────────────────────────────────────────────────
_id_counter = 8
TASKS = [
    {"id": 1, "title": "Design system audit", "description": "Review all UI components for consistency", "status": "done", "priority": "medium", "tags": ["Design"], "due": "2026-02-28", "assignee": "AK", "subtasks": [{"text": "Check colors", "done": True}, {"text": "Check typography", "done": True}]},
    {"id": 2, "title": "API integration", "description": "Connect frontend to new REST endpoints", "status": "inprogress", "priority": "high", "tags": ["Dev"], "due": "2026-03-10", "assignee": "JL", "subtasks": [{"text": "Auth endpoints", "done": True}, {"text": "Data endpoints", "done": False}]},
    {"id": 3, "title": "User research interviews", "description": "Conduct 5 user interviews for new feature", "status": "todo", "priority": "medium", "tags": ["Research"], "due": "2026-03-15", "assignee": "SR", "subtasks": []},
    {"id": 4, "title": "Performance optimization", "description": "Reduce bundle size and improve load times", "status": "backlog", "priority": "low", "tags": ["Dev"], "due": "2026-03-20", "assignee": "AK", "subtasks": []},
    {"id": 5, "title": "Release notes v2.1", "description": "Write changelog and release documentation", "status": "review", "priority": "medium", "tags": ["Content"], "due": "2026-03-05", "assignee": "JL", "subtasks": [{"text": "Draft notes", "done": True}, {"text": "QA review", "done": False}]},
    {"id": 6, "title": "Login flow redesign", "description": "Implement new OAuth and magic link login", "status": "todo", "priority": "critical", "tags": ["Dev", "Design"], "due": "2026-03-08", "assignee": "SR", "subtasks": []},
    {"id": 7, "title": "Mobile responsive fixes", "description": "Fix layout issues on small screens", "status": "inprogress", "priority": "high", "tags": ["Dev", "Bug"], "due": "2026-03-07", "assignee": "AK", "subtasks": []},
]

# ── API Routes ─────────────────────────────────────────────────────────────────

@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    return jsonify(TASKS)

@app.route("/api/tasks", methods=["POST"])
def create_task():
    global _id_counter
    data = request.json
    task = {
        "id": _id_counter,
        "title": data.get("title", "Untitled"),
        "description": data.get("description", ""),
        "status": data.get("status", "todo"),
        "priority": data.get("priority", "medium"),
        "tags": data.get("tags", []),
        "due": data.get("due", ""),
        "assignee": data.get("assignee", ""),
        "subtasks": [],
    }
    _id_counter += 1
    TASKS.append(task)
    return jsonify(task), 201

@app.route("/api/tasks/<int:task_id>", methods=["PATCH"])
def update_task(task_id):
    task = next((t for t in TASKS if t["id"] == task_id), None)
    if not task:
        return jsonify({"error": "Not found"}), 404
    for key, value in request.json.items():
        task[key] = value
    return jsonify(task)

@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    global TASKS
    TASKS = [t for t in TASKS if t["id"] != task_id]
    return jsonify({"ok": True})

# ── HTML UI ────────────────────────────────────────────────────────────────────

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Flowdesk</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet"/>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0a0a0f;color:#e2e8f0;font-family:'DM Sans','Segoe UI',sans-serif;min-height:100vh;display:flex;flex-direction:column}
::-webkit-scrollbar{width:6px;height:6px}::-webkit-scrollbar-track{background:#111}::-webkit-scrollbar-thumb{background:#333;border-radius:3px}
input,textarea,select{outline:none;font-family:inherit}
.btn{transition:all .15s;cursor:pointer;border:none;font-family:inherit}
.btn:hover{filter:brightness(1.15)}.btn:active{transform:scale(.97)}
.tag-chip{font-size:10px;padding:2px 7px;border-radius:20px;font-weight:600;letter-spacing:.5px}
.nav-btn{transition:all .15s;cursor:pointer}
.task-card{transition:transform .15s,box-shadow .15s;cursor:grab}
.task-card:hover{transform:translateY(-2px);box-shadow:0 8px 32px rgba(0,0,0,.5)!important}
.task-card:active{cursor:grabbing}
.col-drop{transition:background .2s}
.col-drop.drag-over{background:rgba(96,165,250,.06)!important}
.list-row:hover{background:rgba(255,255,255,.04)!important;cursor:pointer}
.toast-enter{animation:slideUp .3s ease}
.modal-bg{animation:fadeIn .2s ease}
@keyframes slideUp{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}
input::placeholder{color:#4a5568}textarea::placeholder{color:#4a5568}
.progress-bar{transition:width .5s cubic-bezier(.4,0,.2,1)}
</style>
</head>
<body>

<!-- HEADER -->
<header style="border-bottom:1px solid #1e1e2e;padding:0 28px;display:flex;align-items:center;gap:24px;height:60px;background:#0d0d17;position:sticky;top:0;z-index:50">
  <div style="display:flex;align-items:center;gap:10px">
    <div style="width:28px;height:28px;border-radius:8px;background:linear-gradient(135deg,#60a5fa,#a78bfa);display:flex;align-items:center;justify-content:center;font-size:14px">⬡</div>
    <span style="font-family:'Space Mono',monospace;font-weight:700;font-size:15px;letter-spacing:1px;color:#fff">FLOWDESK</span>
  </div>
  <div style="flex:1;max-width:340px;position:relative">
    <span style="position:absolute;left:10px;top:50%;transform:translateY(-50%);font-size:14px;color:#4a5568">⌕</span>
    <input id="search" placeholder="Search tasks..." oninput="renderAll()"
      style="width:100%;background:#141420;border:1px solid #1e1e2e;border-radius:8px;padding:7px 12px 7px 30px;color:#e2e8f0;font-size:13px"/>
  </div>
  <div style="display:flex;gap:6px;margin-left:auto">
    <button class="btn nav-btn" onclick="setView('kanban')" id="btn-kanban" style="background:rgba(96,165,250,.15);border:1px solid rgba(96,165,250,.3);color:#60a5fa;border-radius:8px;padding:6px 14px;font-size:12px;font-weight:600;letter-spacing:.5px">⬛ Board</button>
    <button class="btn nav-btn" onclick="setView('list')" id="btn-list" style="background:transparent;border:1px solid transparent;color:#64748b;border-radius:8px;padding:6px 14px;font-size:12px;font-weight:600;letter-spacing:.5px">☰ List</button>
    <button class="btn nav-btn" onclick="setView('stats')" id="btn-stats" style="background:transparent;border:1px solid transparent;color:#64748b;border-radius:8px;padding:6px 14px;font-size:12px;font-weight:600;letter-spacing:.5px">◎ Stats</button>
  </div>
  <button class="btn" onclick="openNewModal()"
    style="background:linear-gradient(135deg,#3b82f6,#8b5cf6);color:#fff;border-radius:8px;padding:7px 16px;font-size:13px;font-weight:600;display:flex;align-items:center;gap:6px">
    <span style="font-size:16px;line-height:1">+</span> New Task
  </button>
</header>

<!-- FILTER BAR -->
<div style="border-bottom:1px solid #1a1a28;padding:8px 28px;display:flex;align-items:center;gap:10px;background:#0d0d17;flex-wrap:wrap">
  <span style="font-size:11px;color:#4a5568;font-weight:600;letter-spacing:1px;text-transform:uppercase">Priority:</span>
  <div id="priority-filters" style="display:flex;gap:6px;flex-wrap:wrap"></div>
  <span style="width:1px;height:16px;background:#1e1e2e;margin:0 4px"></span>
  <span style="font-size:11px;color:#4a5568;font-weight:600;letter-spacing:1px;text-transform:uppercase">Tag:</span>
  <select id="tag-filter" onchange="renderAll()" style="background:#141420;border:1px solid #1e1e2e;border-radius:6px;color:#94a3b8;font-size:12px;padding:4px 8px;cursor:pointer">
    <option value="all">All Tags</option>
    <option>Design</option><option>Dev</option><option>Research</option><option>QA</option>
    <option>Marketing</option><option>Content</option><option>Bug</option><option>Feature</option>
  </select>
  <span id="task-count" style="margin-left:auto;font-size:11px;color:#4a5568"></span>
</div>

<!-- MAIN CONTENT -->
<div id="content" style="flex:1;overflow:auto;padding:20px 28px"></div>

<!-- NEW TASK MODAL -->
<div id="new-modal" class="modal-bg" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,.75);display:none;align-items:center;justify-content:center;z-index:100">
  <div onclick="event.stopPropagation()" style="background:#111118;border:1px solid #1e1e2e;border-radius:16px;padding:28px;width:480px;max-width:94vw">
    <div style="font-weight:700;font-size:16px;margin-bottom:20px;color:#fff">Create New Task</div>
    <div style="display:flex;flex-direction:column;gap:12px">
      <input id="nf-title" placeholder="Task title *" style="background:#0d0d17;border:1px solid #1e1e2e;border-radius:8px;padding:10px 12px;color:#e2e8f0;font-size:14px"/>
      <textarea id="nf-desc" placeholder="Description" rows="3" style="background:#0d0d17;border:1px solid #1e1e2e;border-radius:8px;padding:10px 12px;color:#e2e8f0;font-size:13px;resize:vertical"></textarea>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
        <div>
          <label style="font-size:11px;color:#64748b;font-weight:600;display:block;margin-bottom:5px;text-transform:uppercase;letter-spacing:.5px">Status</label>
          <select id="nf-status" style="width:100%;background:#0d0d17;border:1px solid #1e1e2e;border-radius:8px;padding:9px 10px;color:#e2e8f0;font-size:13px">
            <option value="backlog">Backlog</option><option value="todo" selected>To Do</option>
            <option value="inprogress">In Progress</option><option value="review">Review</option><option value="done">Done</option>
          </select>
        </div>
        <div>
          <label style="font-size:11px;color:#64748b;font-weight:600;display:block;margin-bottom:5px;text-transform:uppercase;letter-spacing:.5px">Priority</label>
          <select id="nf-priority" style="width:100%;background:#0d0d17;border:1px solid #1e1e2e;border-radius:8px;padding:9px 10px;color:#e2e8f0;font-size:13px">
            <option value="low">Low</option><option value="medium" selected>Medium</option>
            <option value="high">High</option><option value="critical">Critical</option>
          </select>
        </div>
        <div>
          <label style="font-size:11px;color:#64748b;font-weight:600;display:block;margin-bottom:5px;text-transform:uppercase;letter-spacing:.5px">Due Date</label>
          <input id="nf-due" type="date" style="width:100%;background:#0d0d17;border:1px solid #1e1e2e;border-radius:8px;padding:9px 10px;color:#e2e8f0;font-size:13px;color-scheme:dark"/>
        </div>
        <div>
          <label style="font-size:11px;color:#64748b;font-weight:600;display:block;margin-bottom:5px;text-transform:uppercase;letter-spacing:.5px">Assignee</label>
          <input id="nf-assignee" placeholder="Initials (e.g. JD)" maxlength="3" style="width:100%;background:#0d0d17;border:1px solid #1e1e2e;border-radius:8px;padding:9px 10px;color:#e2e8f0;font-size:13px"/>
        </div>
      </div>
      <div>
        <label style="font-size:11px;color:#64748b;font-weight:600;display:block;margin-bottom:8px;text-transform:uppercase;letter-spacing:.5px">Tags</label>
        <div id="nf-tags" style="display:flex;flex-wrap:wrap;gap:6px"></div>
      </div>
    </div>
    <div style="display:flex;gap:10px;margin-top:22px;justify-content:flex-end">
      <button class="btn" onclick="closeNewModal()" style="background:#1a1a28;color:#64748b;border-radius:8px;padding:9px 18px;font-size:13px;font-weight:600">Cancel</button>
      <button class="btn" onclick="submitNewTask()" style="background:linear-gradient(135deg,#3b82f6,#8b5cf6);color:#fff;border-radius:8px;padding:9px 22px;font-size:13px;font-weight:700">Create Task</button>
    </div>
  </div>
</div>

<!-- TASK DETAIL MODAL -->
<div id="detail-modal" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,.8);align-items:center;justify-content:center;z-index:100">
  <div id="detail-inner" onclick="event.stopPropagation()" style="background:#111118;border:1px solid #1e1e2e;border-radius:18px;width:520px;max-width:94vw;max-height:85vh;overflow:hidden;display:flex;flex-direction:column"></div>
</div>

<!-- TOAST -->
<div id="toast" style="display:none;position:fixed;bottom:28px;right:28px;border-radius:10px;padding:12px 20px;font-size:13px;font-weight:600;z-index:999;display:none;align-items:center;gap:8px"></div>

<script>
const COLUMNS = [
  {id:'backlog',label:'Backlog',color:'#94a3b8'},
  {id:'todo',label:'To Do',color:'#60a5fa'},
  {id:'inprogress',label:'In Progress',color:'#f59e0b'},
  {id:'review',label:'Review',color:'#a78bfa'},
  {id:'done',label:'Done',color:'#34d399'},
];
const PRIORITIES = [
  {id:'low',label:'Low',color:'#34d399'},
  {id:'medium',label:'Medium',color:'#f59e0b'},
  {id:'high',label:'High',color:'#f87171'},
  {id:'critical',label:'Critical',color:'#ef4444'},
];
const TAGS = ['Design','Dev','Research','QA','Marketing','Content','Bug','Feature'];

let tasks = [];
let currentView = 'kanban';
let filterPriority = 'all';
let selectedNewTags = [];
let dragId = null;
let openTaskId = null;

// ── API helpers ────────────────────────────────────────────────────────────────
async function api(url, method='GET', body=null){
  const opts = {method, headers:{'Content-Type':'application/json'}};
  if(body) opts.body = JSON.stringify(body);
  const r = await fetch(url, opts);
  return r.json();
}
async function loadTasks(){ tasks = await api('/api/tasks'); renderAll(); }
async function createTask(data){ const t = await api('/api/tasks','POST',data); tasks.push(t); renderAll(); showToast('Task created!'); }
async function patchTask(id, data){
  const t = await api(`/api/tasks/${id}`,'PATCH',data);
  const i = tasks.findIndex(x=>x.id===id); if(i>=0) tasks[i]=t;
  renderAll(); if(openTaskId===id) openDetail(id);
}
async function removeTask(id){
  await api(`/api/tasks/${id}`,'DELETE');
  tasks = tasks.filter(t=>t.id!==id);
  closeDetail(); renderAll(); showToast('Task deleted','error');
}

// ── Filters ────────────────────────────────────────────────────────────────────
function getFiltered(){
  const q = document.getElementById('search').value.toLowerCase();
  const tag = document.getElementById('tag-filter').value;
  return tasks.filter(t=>{
    const ms = t.title.toLowerCase().includes(q)||t.description.toLowerCase().includes(q);
    const mp = filterPriority==='all'||t.priority===filterPriority;
    const mt = tag==='all'||t.tags.includes(tag);
    return ms&&mp&&mt;
  });
}

// ── View switching ─────────────────────────────────────────────────────────────
function setView(v){
  currentView=v;
  ['kanban','list','stats'].forEach(x=>{
    const b=document.getElementById('btn-'+x);
    if(x===v){b.style.background='rgba(96,165,250,.15)';b.style.border='1px solid rgba(96,165,250,.3)';b.style.color='#60a5fa';}
    else{b.style.background='transparent';b.style.border='1px solid transparent';b.style.color='#64748b';}
  });
  renderAll();
}

// ── Priority filter buttons ────────────────────────────────────────────────────
function buildPriorityFilters(){
  const c=document.getElementById('priority-filters');
  c.innerHTML='';
  ['all',...PRIORITIES.map(p=>p.id)].forEach(p=>{
    const pr=PRIORITIES.find(x=>x.id===p);
    const active=filterPriority===p;
    const col=pr?pr.color:'#e2e8f0';
    const b=document.createElement('button');
    b.className='btn';
    b.textContent=p.charAt(0).toUpperCase()+p.slice(1);
    b.onclick=()=>{filterPriority=p;buildPriorityFilters();renderAll();};
    b.style.cssText=`font-size:11px;font-weight:600;padding:4px 10px;border-radius:20px;text-transform:capitalize;
      background:${active?(p==='all'?'#1e1e2e':col+'22'):'transparent'};
      color:${active?(p==='all'?'#e2e8f0':col):'#64748b'};
      border:${active?`1px solid ${p==='all'?'#333':col+'66'}`:'1px solid transparent'};`;
    c.appendChild(b);
  });
}

// ── Helpers ────────────────────────────────────────────────────────────────────
function pColor(p){return (PRIORITIES.find(x=>x.id===p)||{color:'#fff'}).color;}
function sColor(s){return (COLUMNS.find(x=>x.id===s)||{color:'#fff'}).color;}
function sLabel(s){return (COLUMNS.find(x=>x.id===s)||{label:s}).label;}

function showToast(msg,type='success'){
  const t=document.getElementById('toast');
  t.style.display='flex';
  t.style.background=type==='error'?'#1a0a0a':'#0a1a12';
  t.style.border=`1px solid ${type==='error'?'#f8717144':'#34d39944'}`;
  t.style.color=type==='error'?'#f87171':'#34d399';
  t.innerHTML=`<span>${type==='error'?'✕':'✓'}</span> ${msg}`;
  t.className='toast-enter';
  setTimeout(()=>{ t.style.display='none'; },2500);
}

// ── Render all ─────────────────────────────────────────────────────────────────
function renderAll(){
  buildPriorityFilters();
  const filtered=getFiltered();
  document.getElementById('task-count').textContent=`${filtered.length} task${filtered.length!==1?'s':''}`;
  const c=document.getElementById('content');
  if(currentView==='kanban') c.innerHTML=renderKanban(filtered);
  else if(currentView==='list') c.innerHTML=renderList(filtered);
  else c.innerHTML=renderStats();
  attachEvents();
}

// ── Kanban ─────────────────────────────────────────────────────────────────────
function renderKanban(filtered){
  return `<div style="display:flex;gap:14px;min-width:fit-content;align-items:flex-start">
  ${COLUMNS.map(col=>{
    const ct=filtered.filter(t=>t.status===col.id);
    return `<div class="col-drop" data-col="${col.id}"
      style="width:270px;min-height:200px;background:#111118;border-radius:14px;border:1px solid #1a1a28;overflow:hidden;flex-shrink:0">
      <div style="padding:14px 16px 10px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #1a1a28">
        <div style="display:flex;align-items:center;gap:8px">
          <div style="width:8px;height:8px;border-radius:50%;background:${col.color}"></div>
          <span style="font-size:12px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#94a3b8">${col.label}</span>
        </div>
        <span style="background:#1e1e2e;border-radius:20px;padding:2px 8px;font-size:11px;color:#64748b;font-weight:700">${ct.length}</span>
      </div>
      <div style="padding:10px;display:flex;flex-direction:column;gap:8px">
        ${ct.map(t=>taskCard(t)).join('')}
        ${ct.length===0?'<div style="padding:24px 0;text-align:center;color:#2d2d3e;font-size:12px;font-style:italic">Drop tasks here</div>':''}
      </div>
    </div>`;
  }).join('')}
  </div>`;
}

function taskCard(t){
  const done=t.subtasks.filter(s=>s.done).length, total=t.subtasks.length;
  const pct=total>0?Math.round(done/total*100):null;
  return `<div class="task-card" draggable="true" data-id="${t.id}"
    style="background:#0d0d17;border:1px solid #1a1a28;border-radius:10px;padding:12px 14px;box-shadow:0 2px 8px rgba(0,0,0,.3)">
    <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:8px">
      <div style="flex:1;margin-right:8px">
        <div style="font-size:13px;font-weight:500;color:${t.status==='done'?'#4a5568':'#e2e8f0'};line-height:1.4;text-decoration:${t.status==='done'?'line-through':'none'}">${esc(t.title)}</div>
      </div>
      <div style="width:8px;height:8px;border-radius:50%;background:${pColor(t.priority)};flex-shrink:0;margin-top:4px"></div>
    </div>
    ${t.description?`<div style="font-size:11px;color:#4a5568;margin-bottom:8px;line-height:1.5">${esc(t.description.slice(0,60))}${t.description.length>60?'…':''}</div>`:''}
    ${t.tags.length>0?`<div style="display:flex;flex-wrap:wrap;gap:4px;margin-bottom:8px">${t.tags.slice(0,2).map(tg=>`<span class="tag-chip" style="background:#1a1a28;color:#64748b">${tg}</span>`).join('')}${t.tags.length>2?`<span class="tag-chip" style="background:#1a1a28;color:#4a5568">+${t.tags.length-2}</span>`:''}</div>`:''}
    ${pct!==null?`<div style="margin-bottom:8px">
      <div style="display:flex;justify-content:space-between;margin-bottom:4px">
        <span style="font-size:10px;color:#4a5568">${done}/${total} subtasks</span>
        <span style="font-size:10px;color:#64748b">${pct}%</span>
      </div>
      <div style="background:#1a1a28;border-radius:3px;height:3px">
        <div class="progress-bar" style="width:${pct}%;height:100%;background:#34d399;border-radius:3px"></div>
      </div>
    </div>`:''}
    <div style="display:flex;justify-content:space-between;align-items:center">
      <span style="font-size:10px;color:#4a5568">${t.due||''}</span>
      ${t.assignee?`<div style="width:22px;height:22px;border-radius:50%;background:linear-gradient(135deg,#3b82f6,#8b5cf6);display:flex;align-items:center;justify-content:center;font-size:9px;font-weight:700;color:#fff">${esc(t.assignee)}</div>`:''}
    </div>
  </div>`;
}

// ── List ───────────────────────────────────────────────────────────────────────
function renderList(filtered){
  return `<div style="max-width:900px">
  <div style="display:grid;grid-template-columns:1fr 120px 100px 90px 80px 40px;border-bottom:1px solid #1a1a28;padding:8px 16px;margin-bottom:4px">
    ${['Task','Status','Priority','Due','Assignee',''].map(h=>`<span style="font-size:10px;color:#4a5568;font-weight:700;letter-spacing:1px;text-transform:uppercase">${h}</span>`).join('')}
  </div>
  ${filtered.map(t=>`
  <div class="list-row" data-id="${t.id}" style="display:grid;grid-template-columns:1fr 120px 100px 90px 80px 40px;padding:12px 16px;border-bottom:1px solid #1a1a28;align-items:center;border-radius:8px">
    <div>
      <div style="font-weight:500;font-size:13px;color:${t.status==='done'?'#4a5568':'#e2e8f0'};text-decoration:${t.status==='done'?'line-through':'none'}">${esc(t.title)}</div>
      <div style="display:flex;gap:4px;margin-top:4px;flex-wrap:wrap">${t.tags.map(tg=>`<span class="tag-chip" style="background:#1e1e2e;color:#64748b">${tg}</span>`).join('')}</div>
    </div>
    <div><span style="font-size:11px;font-weight:600;color:${sColor(t.status)};background:${sColor(t.status)}22;padding:3px 8px;border-radius:20px">${sLabel(t.status)}</span></div>
    <div><span style="font-size:11px;font-weight:600;color:${pColor(t.priority)}">${t.priority}</span></div>
    <div style="font-size:12px;color:#64748b">${t.due||'—'}</div>
    <div>${t.assignee?`<div style="width:28px;height:28px;border-radius:50%;background:linear-gradient(135deg,#3b82f6,#8b5cf6);display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:700;color:#fff">${esc(t.assignee)}</div>`:''}</div>
    <div><button class="btn del-btn" data-id="${t.id}" style="background:transparent;color:#4a5568;font-size:16px;border-radius:6px;padding:2px 6px;width:28px;height:28px;display:flex;align-items:center;justify-content:center">×</button></div>
  </div>`).join('')}
  </div>`;
}

// ── Stats ──────────────────────────────────────────────────────────────────────
function renderStats(){
  const total=tasks.length, done=tasks.filter(t=>t.status==='done').length,
        inprog=tasks.filter(t=>t.status==='inprogress').length,
        critical=tasks.filter(t=>t.priority==='critical').length;
  const cards=[{l:'Total Tasks',v:total,c:'#60a5fa',i:'⬛'},{l:'Completed',v:done,c:'#34d399',i:'✓'},{l:'In Progress',v:inprog,c:'#f59e0b',i:'◷'},{l:'Critical',v:critical,c:'#f87171',i:'!'}];
  return `<div style="max-width:800px">
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:28px">
    ${cards.map(s=>`<div style="background:#111118;border:1px solid #1a1a28;border-radius:14px;padding:20px 22px">
      <div style="font-size:24px;margin-bottom:4px">${s.i}</div>
      <div style="font-size:32px;font-weight:700;color:${s.c};font-family:'Space Mono',monospace">${s.v}</div>
      <div style="font-size:11px;color:#64748b;font-weight:600;letter-spacing:1px;text-transform:uppercase;margin-top:2px">${s.l}</div>
    </div>`).join('')}
  </div>
  <div style="background:#111118;border:1px solid #1a1a28;border-radius:14px;padding:22px;margin-bottom:14px">
    <div style="font-size:12px;color:#64748b;font-weight:700;letter-spacing:1px;text-transform:uppercase;margin-bottom:16px">Task Flow</div>
    ${COLUMNS.map(col=>{
      const cnt=tasks.filter(t=>t.status===col.id).length;
      const pct=tasks.length?Math.round(cnt/tasks.length*100):0;
      return `<div style="margin-bottom:14px">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px">
          <span style="font-size:12px;color:#94a3b8;font-weight:500">${col.label}</span>
          <span style="font-size:11px;color:${col.color};font-family:'Space Mono',monospace;font-weight:700">${cnt} (${pct}%)</span>
        </div>
        <div style="background:#1a1a28;border-radius:4px;height:6px">
          <div class="progress-bar" style="width:${pct}%;height:100%;background:${col.color};border-radius:4px"></div>
        </div>
      </div>`;
    }).join('')}
  </div>
  <div style="background:#111118;border:1px solid #1a1a28;border-radius:14px;padding:22px">
    <div style="font-size:12px;color:#64748b;font-weight:700;letter-spacing:1px;text-transform:uppercase;margin-bottom:16px">Priority Breakdown</div>
    <div style="display:flex;gap:12px">
      ${PRIORITIES.map(p=>{
        const cnt=tasks.filter(t=>t.priority===p.id).length;
        return `<div style="flex:1;background:#0a0a0f;border-radius:10px;padding:16px 12px;text-align:center;border:1px solid ${p.color}22">
          <div style="font-size:24px;font-weight:700;color:${p.color};font-family:'Space Mono',monospace">${cnt}</div>
          <div style="font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:1px;font-weight:600;margin-top:4px">${p.label}</div>
        </div>`;
      }).join('')}
    </div>
  </div>
  </div>`;
}

// ── Detail modal ───────────────────────────────────────────────────────────────
function openDetail(id){
  openTaskId=id;
  const t=tasks.find(x=>x.id===id); if(!t) return;
  const done=t.subtasks.filter(s=>s.done).length, total=t.subtasks.length;
  document.getElementById('detail-inner').innerHTML=`
    <div style="padding:20px 24px 16px;border-bottom:1px solid #1a1a28">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:10px">
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <span style="font-size:11px;font-weight:700;color:${pColor(t.priority)};background:${pColor(t.priority)}22;padding:3px 10px;border-radius:20px;text-transform:uppercase;letter-spacing:.5px">${t.priority}</span>
          <span style="font-size:11px;font-weight:700;color:${sColor(t.status)};background:${sColor(t.status)}22;padding:3px 10px;border-radius:20px">${sLabel(t.status)}</span>
        </div>
        <button class="btn" onclick="closeDetail()" style="background:#1a1a28;color:#64748b;border-radius:8px;width:28px;height:28px;font-size:16px;display:flex;align-items:center;justify-content:center">×</button>
      </div>
      <input id="dt-title" value="${esc(t.title)}" onblur="patchTask(${t.id},{title:this.value})"
        style="width:100%;background:transparent;border:none;color:#fff;font-size:18px;font-weight:700;line-height:1.3;font-family:inherit"/>
    </div>
    <div style="flex:1;overflow:auto;padding:16px 24px">
      <div style="margin-bottom:20px">
        <label style="font-size:10px;color:#4a5568;font-weight:700;letter-spacing:1px;text-transform:uppercase;display:block;margin-bottom:8px">Description</label>
        <textarea id="dt-desc" rows="3" onblur="patchTask(${t.id},{description:this.value})"
          style="width:100%;background:#0d0d17;border:1px solid #1a1a28;border-radius:8px;padding:10px 12px;color:#94a3b8;font-size:13px;resize:vertical;font-family:inherit">${esc(t.description)}</textarea>
      </div>
      <div style="margin-bottom:20px">
        <label style="font-size:10px;color:#4a5568;font-weight:700;letter-spacing:1px;text-transform:uppercase;display:block;margin-bottom:8px">Move to</label>
        <div style="display:flex;gap:6px;flex-wrap:wrap">
          ${COLUMNS.map(col=>`<button class="btn" onclick="patchTask(${t.id},{status:'${col.id}'})"
            style="font-size:11px;font-weight:600;padding:5px 12px;border-radius:20px;background:${t.status===col.id?col.color+'22':'#1a1a28'};color:${t.status===col.id?col.color:'#64748b'};border:${t.status===col.id?`1px solid ${col.color}44`:'1px solid transparent'}">${col.label}</button>`).join('')}
        </div>
      </div>
      <div style="margin-bottom:20px">
        <label style="font-size:10px;color:#4a5568;font-weight:700;letter-spacing:1px;text-transform:uppercase;display:block;margin-bottom:8px">Subtasks ${total>0?`(${done}/${total})`:''}</label>
        <div style="display:flex;flex-direction:column;gap:4px;margin-bottom:8px">
          ${t.subtasks.map((s,i)=>`<div style="display:flex;align-items:center;gap:8px;padding:7px 10px;background:#0d0d17;border-radius:8px;border:1px solid #1a1a28">
            <input type="checkbox" ${s.done?'checked':''} onchange="toggleSub(${t.id},${i})" style="accent-color:#34d399;cursor:pointer"/>
            <span style="flex:1;font-size:12px;color:${s.done?'#4a5568':'#94a3b8'};text-decoration:${s.done?'line-through':'none'}">${esc(s.text)}</span>
            <button class="btn" onclick="removeSub(${t.id},${i})" style="background:transparent;color:#4a5568;font-size:14px;padding:0 4px">×</button>
          </div>`).join('')}
        </div>
        <div style="display:flex;gap:8px">
          <input id="new-sub" placeholder="Add subtask..." onkeydown="if(event.key==='Enter')addSub(${t.id})"
            style="flex:1;background:#0d0d17;border:1px solid #1a1a28;border-radius:8px;padding:8px 12px;color:#e2e8f0;font-size:12px;font-family:inherit"/>
          <button class="btn" onclick="addSub(${t.id})" style="background:#1a1a28;color:#60a5fa;border-radius:8px;padding:8px 14px;font-size:18px;line-height:1">+</button>
        </div>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
        <div>
          <label style="font-size:10px;color:#4a5568;font-weight:700;letter-spacing:1px;text-transform:uppercase;display:block;margin-bottom:6px">Due Date</label>
          <input type="date" value="${t.due||''}" onchange="patchTask(${t.id},{due:this.value})"
            style="background:#0d0d17;border:1px solid #1a1a28;border-radius:8px;padding:8px 10px;color:#94a3b8;font-size:12px;color-scheme:dark;width:100%;font-family:inherit"/>
        </div>
        <div>
          <label style="font-size:10px;color:#4a5568;font-weight:700;letter-spacing:1px;text-transform:uppercase;display:block;margin-bottom:6px">Priority</label>
          <select onchange="patchTask(${t.id},{priority:this.value})"
            style="width:100%;background:#0d0d17;border:1px solid #1a1a28;border-radius:8px;padding:8px 10px;color:#94a3b8;font-size:12px;font-family:inherit">
            ${PRIORITIES.map(p=>`<option value="${p.id}" ${t.priority===p.id?'selected':''}>${p.label}</option>`).join('')}
          </select>
        </div>
      </div>
    </div>
    <div style="padding:14px 24px;border-top:1px solid #1a1a28;display:flex;justify-content:space-between">
      <button class="btn" onclick="removeTask(${t.id})" style="background:rgba(248,113,113,.1);color:#f87171;border-radius:8px;padding:8px 16px;font-size:12px;font-weight:600;border:1px solid rgba(248,113,113,.2)">Delete Task</button>
      <button class="btn" onclick="closeDetail()" style="background:linear-gradient(135deg,#3b82f6,#8b5cf6);color:#fff;border-radius:8px;padding:8px 22px;font-size:13px;font-weight:700">Done</button>
    </div>`;
  document.getElementById('detail-modal').style.display='flex';
}
function closeDetail(){ document.getElementById('detail-modal').style.display='none'; openTaskId=null; }

// ── Subtask helpers ────────────────────────────────────────────────────────────
async function toggleSub(id,i){
  const t=tasks.find(x=>x.id===id); if(!t) return;
  const subs=t.subtasks.map((s,idx)=>idx===i?{...s,done:!s.done}:s);
  await patchTask(id,{subtasks:subs});
}
async function removeSub(id,i){
  const t=tasks.find(x=>x.id===id); if(!t) return;
  await patchTask(id,{subtasks:t.subtasks.filter((_,idx)=>idx!==i)});
}
async function addSub(id){
  const inp=document.getElementById('new-sub');
  if(!inp||!inp.value.trim()) return;
  const t=tasks.find(x=>x.id===id); if(!t) return;
  await patchTask(id,{subtasks:[...t.subtasks,{text:inp.value.trim(),done:false}]});
}

// ── New task modal ─────────────────────────────────────────────────────────────
function openNewModal(){
  selectedNewTags=[];
  document.getElementById('nf-title').value='';
  document.getElementById('nf-desc').value='';
  document.getElementById('nf-assignee').value='';
  document.getElementById('nf-due').value='';
  buildTagPicker();
  const m=document.getElementById('new-modal');
  m.style.display='flex';
}
function closeNewModal(){ document.getElementById('new-modal').style.display='none'; }
function buildTagPicker(){
  const c=document.getElementById('nf-tags'); c.innerHTML='';
  TAGS.forEach(tg=>{
    const b=document.createElement('button'); b.className='btn'; b.textContent=tg;
    const active=selectedNewTags.includes(tg);
    b.style.cssText=`font-size:11px;font-weight:600;padding:4px 10px;border-radius:20px;background:${active?'rgba(96,165,250,.2)':'#1a1a28'};color:${active?'#60a5fa':'#64748b'};border:${active?'1px solid rgba(96,165,250,.4)':'1px solid #1e1e2e'}`;
    b.onclick=()=>{ if(selectedNewTags.includes(tg)) selectedNewTags=selectedNewTags.filter(x=>x!==tg); else selectedNewTags.push(tg); buildTagPicker(); };
    c.appendChild(b);
  });
}
async function submitNewTask(){
  const title=document.getElementById('nf-title').value.trim();
  if(!title) return;
  await createTask({title, description:document.getElementById('nf-desc').value, status:document.getElementById('nf-status').value, priority:document.getElementById('nf-priority').value, due:document.getElementById('nf-due').value, assignee:document.getElementById('nf-assignee').value, tags:selectedNewTags});
  closeNewModal();
}

// ── Event binding ──────────────────────────────────────────────────────────────
function attachEvents(){
  // Card clicks → detail
  document.querySelectorAll('.task-card,.list-row').forEach(el=>{
    el.addEventListener('click', e=>{ if(e.target.closest('.del-btn')) return; openDetail(+el.dataset.id); });
  });
  // Delete buttons in list
  document.querySelectorAll('.del-btn').forEach(b=>{
    b.addEventListener('click', e=>{ e.stopPropagation(); removeTask(+b.dataset.id); });
  });
  // Drag & drop
  document.querySelectorAll('.task-card[draggable]').forEach(el=>{
    el.addEventListener('dragstart', e=>{ dragId=+el.dataset.id; e.dataTransfer.effectAllowed='move'; });
    el.addEventListener('dragend', ()=>{ dragId=null; document.querySelectorAll('.col-drop').forEach(c=>c.classList.remove('drag-over')); });
  });
  document.querySelectorAll('.col-drop').forEach(col=>{
    col.addEventListener('dragover', e=>{ e.preventDefault(); col.classList.add('drag-over'); });
    col.addEventListener('dragleave', ()=>col.classList.remove('drag-over'));
    col.addEventListener('drop', async e=>{ e.preventDefault(); col.classList.remove('drag-over');
      if(dragId){
        const t=tasks.find(x=>x.id===dragId);
        if(t&&t.status!==col.dataset.col){ await patchTask(dragId,{status:col.dataset.col}); showToast(`Moved to ${sLabel(col.dataset.col)}`); }
        dragId=null;
      }
    });
  });
  // Close modals on backdrop click
  document.getElementById('new-modal').addEventListener('click', e=>{ if(e.target===e.currentTarget) closeNewModal(); });
  document.getElementById('detail-modal').addEventListener('click', e=>{ if(e.target===e.currentTarget) closeDetail(); });
}

function esc(s){ const d=document.createElement('div'); d.textContent=s||''; return d.innerHTML; }

// ── Init ───────────────────────────────────────────────────────────────────────
loadTasks();
</script>
</body>
</html>"""

@app.route("/")
def index():
    return render_template_string(HTML)

if __name__ == "__main__":
    print("\n🚀 FLOWDESK is running!")
    print("   Open: http://localhost:5000\n")
    app.run(debug=True, port=5000)
