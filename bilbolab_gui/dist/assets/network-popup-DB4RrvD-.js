import"./modulepreload-polyfill-B5Qt9EMX.js";import{l as A}from"./index-CA1CrNgP.js";const z=document.createElement("style");z.textContent=`
/* Header */
.nm-header {
    height: 28px; min-height: 28px;
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 10px;
    background: #111118;
    border-bottom: 1px solid #1e1e2a;
    font-size: 11px; font-weight: 600; color: #888;
    user-select: none;
}
.nm-header .nm-title { color: #aaa; }
.nm-conn-dot {
    width: 7px; height: 7px; border-radius: 50%;
    background: #555; display: inline-block; margin-left: 6px;
    transition: background 0.3s;
}
.nm-conn-dot.connected { background: #4a4; }

/* Content row */
.nm-content {
    flex: 1; min-height: 0;
    display: flex; gap: 1px;
    background: #0e0e14;
    overflow: hidden;
}

/* Cards / columns */
.nm-card {
    flex: 1; min-width: 0;
    display: flex; flex-direction: column;
    background: #0e0e14;
    overflow: hidden;
}
.nm-card-title {
    padding: 5px 8px;
    font-size: 9px; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.8px;
    color: #556; border-bottom: 1px solid #1a1a24;
    flex-shrink: 0;
}
.nm-card-body {
    flex: 1; overflow-y: auto; padding: 4px 0;
}
.nm-card-body::-webkit-scrollbar { width: 4px; }
.nm-card-body::-webkit-scrollbar-thumb { background: #222; border-radius: 2px; }

/* Internet card */
.nm-internet { max-width: 180px; min-width: 140px; flex: 0 0 auto; }
.nm-inet-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 3px 8px; font-size: 11px;
}
.nm-inet-row .label { color: #667; }
.nm-inet-row .value { color: #aab; font-weight: 500; }
.nm-inet-status {
    padding: 6px 8px; text-align: center;
    font-size: 13px; font-weight: 700;
}
.nm-inet-status.online { color: #5c5; }
.nm-inet-status.offline { color: #c55; }

/* Host / device rows */
.nm-row {
    display: flex; align-items: center; gap: 6px;
    padding: 3px 8px; font-size: 11px;
    border-bottom: 1px solid #12121a;
}
.nm-row:hover { background: #14141e; }
.nm-dot {
    width: 6px; height: 6px; border-radius: 50%; flex-shrink: 0;
}
.nm-dot.online { background: #4a4; }
.nm-dot.offline { background: #a44; }
.nm-dot.unknown { background: #664; }
.nm-row .nm-name { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: #bbc; }
.nm-row .nm-detail { color: #556; font-size: 10px; white-space: nowrap; width: 100px; text-align: right; flex-shrink: 0; }
.nm-row .nm-conn-type { color: #668; font-size: 10px; white-space: nowrap; width: 70px; text-align: right; flex-shrink: 0; overflow: hidden; text-overflow: ellipsis; }

/* Devices card extras */
.nm-devices .nm-card-title {
    display: flex; align-items: center; justify-content: space-between;
}
.nm-scan-btn {
    font-size: 9px; padding: 1px 6px; cursor: pointer;
    background: #1a1a28; color: #779; border: 1px solid #2a2a3a; border-radius: 3px;
    font-family: inherit;
}
.nm-scan-btn:hover { background: #222238; color: #99b; }
.nm-scan-btn:active { background: #2a2a40; }

/* Log */
.nm-log {
    height: 80px; min-height: 60px; max-height: 120px; flex-shrink: 0;
    border-top: 1px solid #1a1a24;
    background: #08080c;
    overflow-y: auto; padding: 3px 0;
}
.nm-log::-webkit-scrollbar { width: 4px; }
.nm-log::-webkit-scrollbar-thumb { background: #222; border-radius: 2px; }
.nm-log-entry {
    padding: 1px 8px; font-size: 10px; color: #556;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.nm-log-entry .ts { color: #334; margin-right: 6px; }
.nm-log-entry.info { color: #668; }
.nm-log-entry.warn { color: #a86; }
.nm-log-entry.error { color: #a55; }
.nm-log-entry.success { color: #5a5; }
`;document.head.appendChild(z);const E=new URLSearchParams(window.location.search),q=E.get("host")||window.location.hostname||"localhost",G=E.get("port")||"8500",T=E.get("title")||"Network Monitor";document.title=T;let x={},d=[],p=[],a=null,g={},_={},b={};const K=200,k=[],H=document.getElementById("network-root"),M=i("div","nm-header"),B=i("span","nm-title");B.textContent=T;const v=i("span","nm-conn-dot"),S=i("span");S.appendChild(document.createTextNode("Socket.io "));S.appendChild(v);M.appendChild(B);M.appendChild(S);H.appendChild(M);const y=i("div","nm-content");H.appendChild(y);const O=I("Internet","nm-internet");y.appendChild(O.wrapper);const F=I("Monitored Hosts");y.appendChild(F.wrapper);const D=I("Network Devices","nm-devices"),f=i("button","nm-scan-btn");f.textContent="Scan";D.titleEl.appendChild(f);y.appendChild(D.wrapper);const w=i("div","nm-log");H.appendChild(w);const U=`http://${q}:${G}`,l=A(U,{transports:["websocket","polling"],reconnection:!0,reconnectionDelay:2e3});l.on("connect",()=>{v.classList.add("connected"),c("Connected to network monitor","success")});l.on("disconnect",()=>{v.classList.remove("connected"),c("Disconnected","warn")});l.on("connect_error",n=>{v.classList.remove("connected"),c(`Connection error: ${n.message}`,"error")});l.on("init",n=>{n.internet&&(x=n.internet,j()),n.monitored&&(d=n.monitored,u()),n.devices&&(p=n.devices,C()),n.openwrt&&(P(n.openwrt),u(),C()),c("Received initial state","info")});l.on("internet_update",n=>{const o=x.connected;x=n,j(),o!==void 0&&o!==n.connected&&c(`Internet ${n.connected?"online":"offline"}`,n.connected?"success":"error")});l.on("ping_update",n=>{const o=d.findIndex(e=>e.hostname===n.hostname);o>=0?(d[o].status!==n.status&&c(`${n.description||n.hostname}: ${n.status}`,n.status==="online"?"success":"warn"),d[o]=n):(d.push(n),c(`New host: ${n.description||n.hostname}`,"info")),u()});l.on("devices_update",n=>{const o=p.length;p=n,C(),o!==n.length&&c(`Devices: ${n.length} found`,"info")});l.on("openwrt_update",n=>{P(n),u(),C()});l.on("host_removed",n=>{d=d.filter(o=>o.hostname!==n.hostname),u(),c(`Host removed: ${n.description||n.hostname}`,"warn")});f.addEventListener("click",()=>{l.emit("request_scan"),c("Scan requested","info"),f.disabled=!0,setTimeout(()=>{f.disabled=!1},3e3)});function P(n){if(a=n,g={},_={},b={},n&&n.clients)for(const o of n.clients)o.mac&&(g[o.mac.toLowerCase()]=o),o.ip&&(_[o.ip]=o),o.hostname&&(b[o.hostname.toLowerCase()]=o)}function L(n){return n?n.toLowerCase().replace(/\.(local|lan|home|localdomain)$/,""):""}function W(n,o){if(n){const e=p.find(t=>t.ip===n);if(e&&e.mac)return e.mac.toLowerCase()}if(o){const e=L(o),t=p.find(r=>r.hostname?L(r.hostname)===e:!1);if(t&&t.mac)return t.mac.toLowerCase()}return null}function R(n,o,e){let t=null;if(n&&(t=_[n]),!t&&o&&(t=g[o.toLowerCase()]),!t&&e){const r=e.toLowerCase();t=b[r],t||(t=b[L(e)])}if(!t){const r=W(n,e)||(o?o.toLowerCase():null);if(r&&(t=g[r],!t&&a&&a.router_online))return"Ethernet"}return t?t.is_wireless&&t.ssid?t.ssid:t.is_wireless?"WiFi":"Ethernet":"--"}function j(){const n=O.body,o=x,e=o.connected;n.innerHTML="";const t=i("div",`nm-inet-status ${e?"online":"offline"}`);t.textContent=e?"ONLINE":"OFFLINE",n.appendChild(t),h(n,"Latency",o.latency_ms!=null?`${Math.round(o.latency_ms)} ms`:"--"),h(n,"DNS",o.dns_working?"OK":o.dns_working===!1?"Fail":"--"),h(n,"Gateway",o.gateway_reachable?"OK":o.gateway_reachable===!1?"Fail":"--"),a&&(a.wireless_clients!=null&&h(n,"WiFi clients",String(a.wireless_clients)),a.connected_clients!=null&&h(n,"All clients",String(a.connected_clients)))}function h(n,o,e){const t=i("div","nm-inet-row"),r=i("span","label");r.textContent=o;const s=i("span","value");s.textContent=e,t.appendChild(r),t.appendChild(s),n.appendChild(t)}function u(){const n=F.body;if(n.innerHTML="",d.length===0){const e=i("div","nm-row");e.style.color="#445",e.textContent="No monitored hosts",n.appendChild(e);return}const o=[...d].sort((e,t)=>e.status==="online"&&t.status!=="online"?-1:e.status!=="online"&&t.status==="online"?1:(e.description||e.hostname).localeCompare(t.description||t.hostname));for(const e of o){const t=i("div","nm-row"),r=i("span",`nm-dot ${e.status||"unknown"}`);t.appendChild(r);const s=i("span","nm-name");s.textContent=e.description||e.hostname,s.title=`${e.hostname}${e.ip?" ("+e.ip+")":""}`,t.appendChild(s);const m=i("span","nm-detail");m.textContent=e.status==="online"&&e.latency_ms!=null?`${Math.round(e.latency_ms)}ms`:"",t.appendChild(m);const N=i("span","nm-conn-type");N.textContent=R(e.ip,null,e.hostname),t.appendChild(N),n.appendChild(t)}}function C(){const n=D.body;if(n.innerHTML="",p.length===0){const e=i("div","nm-row");e.style.color="#445",e.textContent="No devices found",n.appendChild(e);return}const o=[...p].sort((e,t)=>{const r=e.hostname||e.ip||"",s=t.hostname||t.ip||"";return r.localeCompare(s)});for(const e of o){const t=i("div","nm-row"),r=i("span","nm-name");r.textContent=e.hostname||e.ip,r.title=`IP: ${e.ip}
MAC: ${e.mac||"--"}${e.vendor?`
Vendor: `+e.vendor:""}`,t.appendChild(r);const s=i("span","nm-detail");s.textContent=e.hostname?e.ip:"",t.appendChild(s);const m=i("span","nm-conn-type");m.textContent=R(e.ip,e.mac),t.appendChild(m),n.appendChild(t)}}function c(n,o="info"){const e=new Date,t=`${$(e.getHours())}:${$(e.getMinutes())}:${$(e.getSeconds())}`,r=i("div",`nm-log-entry ${o}`),s=i("span","ts");s.textContent=t,r.appendChild(s),r.appendChild(document.createTextNode(n)),w.appendChild(r),k.push(r),k.length>K&&k.shift().remove(),w.scrollTop=w.scrollHeight}function i(n,o){const e=document.createElement(n);return o&&(e.className=o),e}function I(n,o){const e=i("div",`nm-card${o?" "+o:""}`),t=i("div","nm-card-title");t.textContent=n;const r=i("div","nm-card-body");return e.appendChild(t),e.appendChild(r),{wrapper:e,titleEl:t,body:r}}function $(n){return String(n).padStart(2,"0")}
