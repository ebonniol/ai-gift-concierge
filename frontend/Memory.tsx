import {useEffect,useState,useRef} from "react";
import type {Session} from "./App";

type Row=Record<string,string|number|boolean|null>;
type Person=Row & {id:string;name:string;relationship:string};
type Detail=Person & Record<"preferences"|"gifts"|"occasions",Row[]>;
type Summary={settings:Row|null;recipients:Person[]};
type Upcoming={name:string;event:string;recipient:string;kind:string;due:boolean;on:string;remind_on:string;ideas:string[];saved_ideas:string[];previous:string[]};
type Props={session?:Session;token:string;disabled:boolean;update:(session:Session|undefined,token:string)=>void};
const base="/api/memory";
async function api<T>(path:string,method="GET",data?:Row,token=""):Promise<T>{
  const res=await fetch(path,{method,headers:{"Content-Type":"application/json",...(token?{"X-Session":token}:{})},
    body:data?JSON.stringify(data):undefined});
  if(!res.ok) throw Error("Request failed ("+res.status+"). Check fields, dates and session.");
  return res.json();
}
const schemas={
  settings:"memory reminders zone mode weight half_life",
  recipients:"name nickname relationship age",
  preferences:"topic polarity strength",
  gifts:"description product_id occasion status day notes reaction",
  occasions:"kind month day year annual lead reminder"
};
const choices:Record<string,string[]>={mode:["none","confirmed","equal","weighted","decay"],
  polarity:["1","-1"],status:["selected","saved","planned","given","cancelled"]};
const defaults:Row={annual:true,reminder:true,lead:14,strength:1,polarity:1};
export function Editor({kind,row={},save}:{kind:keyof typeof schemas;row?:Row;save:(data:Row)=>void}){
  const request=useRef("");
  return <form style={{padding:8,background:"#f3f6fa"}} onSubmit={e=>{
    e.preventDefault();
    const data:Row={};
    const fields=new FormData(e.currentTarget);
    for(const name of schemas[kind].split(" ")){
      const field=e.currentTarget.elements.namedItem(name) as HTMLInputElement;
      data[name]=field.type==="checkbox"?field.checked:!fields.get(name)?null:
        field.type==="number"||name==="polarity"?Number(field.value):field.value;
    }
    if(kind==="gifts"&&!row.id) data.request_id=request.current ||= crypto.randomUUID();
    if(kind==="preferences"&&row.id) data.decision="confirm";
    save(data);
  }}>
    {schemas[kind].split(" ").map(name=>{
      const value=row[name]??defaults[name]??"";
      const type=["memory","reminders","annual","reminder"].includes(name)?"checkbox":
        name==="day"&&kind==="gifts"?"date":
        "age month day year lead strength weight half_life".split(" ").includes(name)?"number":"text";
      return <label key={name} style={{display:"inline-block",margin:5}}>{{product_id:"Demo listing ID",kind:"Occasion",lead:"Days before",annual:"Repeat yearly",day:"Day",reminder:"In-app reminder",polarity:"Preference",strength:"Strength (0 to 1)",year:"Year (optional if annual)"}[name]??name} {choices[name]?
        <select name={name} defaultValue={String(value)}>{choices[name].map(v=><option key={v} value={v}>{name==="polarity"?(v==="1"?"like":"dislike"):v}</option>)}</select>:
        type==="checkbox"?<input type="checkbox" name={name} defaultChecked={!!value}/>:
        <input name={name} type={type} step="any" defaultValue={String(value)}
          required={!"nickname age year notes reaction product_id occasion".split(" ").includes(name)}/>}</label>;
    })}
    <button>{kind==="preferences"?"Confirm preference":"Save"}</button>
  </form>;
}

export function MemoryPanel({session,token,disabled,update}:Props){
  const [summary,setSummary]=useState<Summary>();
  const [person,setPerson]=useState<Detail>();
  const [events,setEvents]=useState<Upcoming[]>([]);
  const [id,setId]=useState("");
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState("");
  const [version,refresh]=useState(0);
  const active=session?.recipient_id;
  useEffect(()=>{setId(active||"");},[active]);
  useEffect(()=>{
    let live=true;
    async function load(){
      const s=await api<Summary>(base);
      const p=id&&s.recipients.some(r=>r.id===id)?await api<Detail>(base+"/recipients/"+id):undefined;
      const upcoming=s.settings?.reminders?await api<Upcoming[]>(base+"/upcoming"):[];
      if(live){setSummary(s);setPerson(p);setEvents(upcoming);}
    }
    load().catch(()=>{if(live){setPerson(undefined);setEvents([]);setSummary(undefined);setError("Memory unavailable. Check the local server.");}});
    return ()=>{live=false;};
  },[id,version,session]);
  async function act(task:()=>Promise<void>){
    setBusy(true);setError("");
    try {await task();refresh(n=>n+1);}
    catch(e){setError(String(e));}
    finally {setBusy(false);}
  }
  function change(path:string,method:string,data?:Row){
    if(method==="DELETE"&&!confirm("Permanently remove this data?"))return;
    void act(async()=>{
      const result=await api<Row>(base+path,method,data,token);
      if(path==="/consent"&&!(await api<Summary>(base)).settings)throw Error("Cookie blocked. Open in a new tab.");
      if(path==="/recipients")setId(String(result.id));
      if(!path||path==="/consent"||path==="/settings"||path===root||path.includes("/occasions/")){
        update(undefined,"");
        if(method==="DELETE"&&(!path||path===root)){setId("");setPerson(undefined);setEvents([]);setSummary(undefined);}
      }else update(session?{...session}:undefined,token);
    });
  }
  function start(recipient?:string,event?:string){
    void act(async()=>{
      const key=(await api<{token:string}>("/api/sessions","POST")).token;
      const state=await api<Session>(base+"/start","POST",{recipient:recipient||null,event:event||null},key);
      setId(recipient||"");update(state,key);
    });
  }
  const root="/recipients/"+id;
  const s=summary?.settings;
  return <fieldset disabled={busy||disabled} style={{minWidth:0}}>
    <legend>Recipient memory</legend>
    <p role="status">{error}</p>
    {!s?<><p>Optional. Store fictional profiles and saved evidence on this server with a 30-day browser cookie. Enabling starts a fresh session.</p>
      <button onClick={()=>change("/consent","POST",{consent:true})}>Enable recipient memory</button>{" "}
      <a target="_blank" rel="noopener" href="/">Open in a new tab</a></>:<>
      <details><summary>Memory and reminder settings</summary>
        <p>Use an IANA zone. Half-life in days. Weight 0 to 0.45. Saving resets chat. Pausing keeps saved data.</p>
        <Editor kind="settings" row={s} key={version} save={data=>change("/settings","PUT",data)}/>
        <a download="gift-memory.json" href={base+"/export"}>Export my data</a>{" "}
        <button onClick={()=>change("","DELETE")}>Delete all guest data and reset</button>
      </details>
      {!!s.memory&&<>
        <h3>Upcoming occasions</h3>
        {!events.length&&<p>Enable reminders in settings and on an occasion to see ideas.</p>}
        {events.map(e=><article key={e.event}><strong>{e.name} · {e.kind} · {e.on}</strong>
          <p>{e.due?"Due now":"Reminder from "+e.remind_on} · Previous gifts {e.previous.join(", ")||"—"}</p>
          {!!e.saved_ideas.length&&<p>Saved ideas {e.saved_ideas.join(", ")}</p>}
          <p>Ideas {e.ideas.join(", ")}</p><button onClick={()=>start(e.recipient,e.event)}>Start gifting</button>{" "}
          <a href={base+"/calendar/"+e.event}>Calendar</a></article>)}
        <p>Shopping for {summary?.recipients.find(p=>p.id===active)?.name||"an unsaved recipient"}</p>
        {session?.matches?.map(p=><button key={p.id} onClick={()=>start(p.id)}>Choose {p.name} ({p.relationship})</button>)}
        <button onClick={()=>start()}>Start without saving</button>{" "}
        {active&&<button onClick={()=>change("/capture","POST")}>Save suggestions and close run</button>}
        <details><summary>New recipient</summary><Editor key={version} kind="recipients" save={d=>change("/recipients","POST",d)}/></details>
        <label>Review <select value={id} onChange={e=>setId(e.target.value)}>
          <option value="">Choose a profile</option>
          {summary?.recipients.map(p=><option key={p.id} value={p.id}>{p.name} ({p.relationship})</option>)}
        </select></label>
        {person&&person.id===id&&<section key={id+version}>
          <button onClick={()=>start(id)}>Start gifting for {person.name}</button>
          <details><summary>Edit profile</summary><Editor kind="recipients" row={person} save={d=>change(root,"PUT",d)}/>
            <button onClick={()=>change(root,"DELETE")}>Delete profile</button></details>
          {(["preferences","gifts","occasions"] as const).map(kind=><section key={kind}>
            <h4>{{preferences:"Confirmed and suggested preferences",gifts:"Gift history",occasions:"Occasions"}[kind]}</h4>
            {person[kind].map(row=>{
              const path=root+"/"+kind+"/"+row.id;
              const fact=kind==="preferences";
              if(fact&&!["pending","confirmed"].includes(String(row.status)))return null;
              const repeated=kind==="gifts"&&person.gifts.some(g=>g.id!==row.id&&g.description===row.description);
              return <details key={String(row.id)}><summary>{fact?
                [row.status,Number(row.polarity)>0?"likes":"dislikes",row.topic,row.source,row.confidence].join(" "):
                kind==="gifts"?[row.status,row.description,row.day,repeated?"· repeated idea":""].join(" "):
                row.kind+" · "+row.month+"/"+row.day}</summary>
                <Editor kind={kind} row={row} save={d=>change(path,"PUT",d)}/>
                {fact&&<button onClick={()=>change(path,"PUT",{decision:"reject",topic:row.topic})}>Reject or withdraw</button>}
                {kind==="occasions"&&<a href={base+"/calendar/"+row.id}>Export next event</a>}
                <button onClick={()=>change(path,"DELETE")}>Delete</button>
              </details>;
            })}
            <details><summary>Add to {kind}</summary><Editor kind={kind} save={d=>change(root+"/"+kind,"POST",d)}/></details>
          </section>)}
        </section>}
      </>}
    </>}
  </fieldset>;
}
