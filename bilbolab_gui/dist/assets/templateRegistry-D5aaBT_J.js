import{ref as o,computed as l}from"./vue.esm-bundler-B5GE0Dip.js";const u=`id: event_sync
description: Synchronize parallel branches using events
actions:
  - type: parallel
    id: sync_block
    actions:
      - type: group
        id: producer
        actions:
          - type: log
            message: "Producer: preparing data..."
          - type: wait_time
            time: "2.0"
          - type: log
            message: "Producer: data ready, emitting event"
          - type: emit_event
            event: data_ready
      - type: group
        id: consumer
        actions:
          - type: log
            message: "Consumer: waiting for data..."
          - type: wait_for_event
            event: data_ready
            timeout: 10.0
          - type: log
            message: "Consumer: received data, processing"
  - type: log
    message: "Synchronization complete"
`,b=`id: condition_branch
description: If/else branching based on a variable comparison
variables:
  threshold: "10"
  value: "15"
actions:
  - type: compare
    id: check_value
    value_a: "\${value}"
    operator: ">"
    value_b: "\${threshold}"
    transitions:
      then: above
      else: below
  - type: log
    id: above
    trigger: transition
    message: "Value \${value} is above threshold \${threshold}"
    transitions:
      done: end_log
  - type: log
    id: below
    trigger: transition
    message: "Value \${value} is below or equal to threshold \${threshold}"
    transitions:
      done: end_log
  - type: log
    id: end_log
    trigger: transition
    message: "Branch complete"
`,_=`id: loop_counter
description: Loop with a counter variable — runs N iterations
actions:
  - type: loop
    id: main_loop
    count: "5"
    variable: i
    actions:
      - type: log
        message: "Iteration \${i}"
      - type: wait_time
        time: "0.5"
  - type: log
    message: "Loop finished"
`,y=`id: parallel_tasks
description: Run multiple action sequences in parallel
actions:
  - type: log
    message: "Starting parallel tasks"
  - type: parallel
    id: parallel_block
    actions:
      - type: group
        id: task_a
        actions:
          - type: log
            message: "Task A — step 1"
          - type: wait_time
            time: "2.0"
          - type: log
            message: "Task A — step 2"
      - type: group
        id: task_b
        actions:
          - type: log
            message: "Task B — step 1"
          - type: wait_time
            time: "1.0"
          - type: log
            message: "Task B — step 2"
  - type: log
    message: "All parallel tasks completed"
`,f=`id: sequential_steps
description: Simple sequential flow — actions execute one after another
actions:
  - type: log
    message: "Step 1: Starting"
  - type: wait_time
    time: "1.0"
  - type: log
    message: "Step 2: Done waiting"
  - type: log
    message: "Step 3: Finished"
`,h=`id: timed_sequence
description: Execute actions with precise timing between steps
actions:
  - type: log
    message: "T=0s — Start"
  - type: wait_time
    time: "1.0"
  - type: log
    message: "T=1s — First checkpoint"
  - type: wait_time
    time: "2.0"
  - type: log
    message: "T=3s — Second checkpoint"
  - type: wait_time
    time: "0.5"
  - type: log
    message: "T=3.5s — Done"
`,c=Object.assign({"../templates/builtin/events/event_sync.yaml":u,"../templates/builtin/flow/condition_branch.yaml":b,"../templates/builtin/flow/loop_counter.yaml":_,"../templates/builtin/flow/parallel_tasks.yaml":y,"../templates/builtin/flow/sequential_steps.yaml":f,"../templates/builtin/timing/timed_sequence.yaml":h});function d(e,t){const n=e.match(new RegExp(`^${t}:\\s*(.*)$`,"m"));return n?n[1].trim().replace(/^["']|["']$/g,""):""}function m(e){return e.replace(/_/g," ").replace(/\b\w/g,t=>t.toUpperCase())}function v(){const e={};for(const t of Object.keys(c).sort()){const n=c[t],s=t.split("/"),i=s[s.length-1],a=s[s.length-2],p=i.replace(/\.(yaml|yml)$/,"");e[a]||(e[a]={label:m(a),templates:[]}),e[a].templates.push({id:p,label:m(d(n,"id")||p),file:`builtin/${a}/${i}`,description:d(n,"description"),yaml:n})}return{builtin:{label:"Built-in",folders:e}}}const w=o(v()),g=o({}),k=o(!0),r=l(()=>{const e=[];for(const[t,n]of Object.entries(w.value)){const s=[];for(const[i,a]of Object.entries(n.folders||{}))a.templates&&a.templates.length>0&&s.push({id:i,label:a.label||i,templates:a.templates});s.length>0&&e.push({id:t,label:n.label||t,folders:s,editable:!1})}for(const[t,n]of Object.entries(g.value)){const s=[];for(const[i,a]of Object.entries(n.folders||{}))s.push({id:i,label:a.label||i,templates:a.templates||[]});e.push({id:t,label:n.label||t,folders:s,editable:!0})}return e}),$=l(()=>r.value.length>0),I=l(()=>{const e=[];for(const t of r.value)if(t.editable)for(const n of t.folders)e.push({id:n.id,label:n.label,libraryId:t.id});return e}),S=l(()=>{const e=r.value.find(t=>t.editable);return e?e.id:""});async function q(){k.value=!0}function j(e){g.value=e||{}}async function B(e){if(typeof e.yaml=="string")return e.yaml;throw new Error(`Template '${e.id}' has no content`)}export{j as applyManifestUpdate,I as editableFolders,S as editableLibraryId,B as fetchTemplateYaml,$ as hasTemplates,q as loadTemplateManifest,r as templateTree,k as templatesLoaded};
