import { Shortlist, type Decision } from "./Shortlist";
import { useState } from "react";

type Card = {
  id: string; title: string; price: number; tags: string[]; score: number;
  parts: Record<string, number | null>; scenario: string;
};
type Run = Decision & {
  memory?:Record<string,number>;
  run_id: string; next: Card | null; ranked: Card[]; remaining: number;
  weights: Record<string, number>; history: unknown[];
  empty?: { code: string; counts: Record<string, number>; suggestions: string[] };
};

function Breakdown({item}: {item: Card}) {
  return <details><summary>Score {item.score.toFixed(3)} · inspect inputs</summary>
    {Object.entries(item.parts).map(([name,v]) =>
      <div key={name}>{name} {v == null ? "unknown" : v.toFixed(3)}</div>)}
  </details>;
}

export function Recommendations({token,disabled,recipient,saved}: {recipient?:string; saved?:()=>void; token:string; disabled:boolean}) {
  const [run,setRun] = useState<Run>();
  const [previous,setPrevious] = useState<Record<string, number>>({});
  const [policy,setPolicy] = useState("ucb");
  const [learner,setLearner] = useState("fixed");
  const [method,setMethod] = useState("mmr");
  const [stop,setStop] = useState("hybrid");
  const [ranking,setRanking] = useState("hybrid");
  const [reason,setReason] = useState("");
  const [trend,setTrend] = useState(.06);
  const [error,setError] = useState("");
  const [busy,setBusy] = useState(false);
  const item = run?.next;
  const choice = run?.shortlist?.items.find(p=>p.id===run.selected);
  async function remember(){
    if (!choice || !run || !recipient) return;
    setBusy(true);
    try {
      const res=await fetch("/api/memory/capture",{
        method:"POST",headers:{"Content-Type":"application/json","X-Session":token},
        body:JSON.stringify({run_id:run.run_id,revision:run.revision})
      });
      if(!res.ok) throw Error();
      saved?.();
    } catch {setError("Could not save this selection.");}
    finally {setBusy(false);}
  }
  async function submit(path:string, action?:string) {
    if (busy) return;
    setBusy(true);
    setError("");
    const version = {run_id:run?.run_id,revision:run?.revision};
    const data = path === "init" ? {policy,learner,trend,ranking,controls:{stop}}
      : path==="swipe" ? {...version,action,product_id:item?.id,reason:action==="pass" && reason ? reason : null}
      : path==="select" ? {...version,product_id:action}
      : path==="continue" ? version : {...version,options:{method}};
    try {
      const res = await fetch("/api/recommendations/"+path, {
        method:"POST",headers:{"Content-Type":"application/json","X-Session":token},
        body:path==="reset"?JSON.stringify(version):JSON.stringify(data),
      });
      if (!res.ok) throw Error();
      if (path==="swipe" && run) setPrevious(run.weights);
      if (path==="reset") setPrevious({});
      setRun(path==="reset"?undefined:await res.json());
      setReason("");
    } catch { setError("Could not update. Reset recommendations and retry."); }
    finally { setBusy(false); }
  }
  return <fieldset disabled={busy || disabled} style={{marginTop:24, minWidth:0}}>
    <legend>Recommendation lab</legend>
    <p>Fictional products, USD prices, availability and trend scenarios. Sending another chat message clears this run.</p>
    <fieldset disabled={!!run}>
      <label>Ranking <select value={ranking} onChange={e=>setRanking(e.target.value)}>
        {["hybrid","content","popularity","random"].map(v=><option key={v}>{v}</option>)}</select></label>{" "}
      <label>Learner <select value={learner} onChange={e=>setLearner(e.target.value)}>
        {["beta","fixed","logistic","none"].map(v=><option key={v}>{v}</option>)}</select></label>{" "}
      <label>Policy <select value={policy} onChange={e=>setPolicy(e.target.value)}>
        {["epsilon","greedy","ucb","thompson","random"].map(v=><option key={v}>{v}</option>)}</select></label>
      <label> Stop rule <select value={stop} onChange={e=>setStop(e.target.value)}>
        {["hybrid","ranking","preference","confidence","fixed"].map(v=><option key={v}>{v}</option>)}</select></label>
      <p><label>Trend cap {trend.toFixed(2)} <input type="range" min="0" max=".15" step=".01" value={trend}
        onChange={e=>setTrend(Number(e.target.value))}/></label></p>
      <button onClick={()=>submit("init")}>Start recommendations</button>
    </fieldset>
    {error && <p role="alert">{error}</p>}
    {run && <p>{run.history.length} swipes · {run.remaining} unseen candidates</p>}
    {run?.empty && <p role="status">{run.empty.code} {JSON.stringify(run.empty.counts)} {run.empty.suggestions.join(" ")}</p>}
    {run && <Shortlist run={run} method={method} change={setMethod} submit={submit}/>}
    {run?.memory && <p>Historical signals {JSON.stringify(run.memory)}</p>}
    {choice && recipient && <button onClick={remember}>Save selected gift and suggestions, then close run</button>}
    {item && <article style={{background:"#eff6f5",padding:16,marginBottom:16}}>
      <h3>{item.title} · ${(item.price/100).toFixed(2)}</h3>
      <p>{item.tags.join(", ")} · Simulated trend {item.scenario}</p>
      <Breakdown item={item}/>
      <p><label>Pass reason <select value={reason} onChange={e=>setReason(e.target.value)}>
        <option value="">Optional</option>
        {Object.entries({price:"Too expensive",owned:"Already owns",style:"Not their style",category:"Wrong category",
          occasion:"Wrong occasion",similar:"Too similar",other:"Other"}).map(([k,v])=><option key={k} value={k}>{v}</option>)}
      </select></label></p>
      <button onClick={()=>submit("swipe","pass")}>Pass</button>{" "}
      <button onClick={()=>submit("swipe","like")}>Like</button>{" "}
      <button onClick={()=>submit("swipe","super_like")}>Super-like</button>
    </article>}
    {run && <>
      <strong>Session weights and latest change</strong>
      <div aria-live="polite">{Object.entries(run.weights).filter(([,v])=>v!==0).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1])).map(([key,v])=>
        <div key={key}>{key} <meter min={-1} max={1} value={v}/> {v.toFixed(3)} (change {(v-(previous[key]??0)).toFixed(3)})</div>)}
        {!Object.values(run.weights).some(Boolean) && <p>No preference evidence yet.</p>}</div>
      <details><summary>Ranked candidates (up to 20)</summary>
        <ol>{run.ranked.map(p=><li key={p.id}>{p.title} · ${(p.price/100).toFixed(2)} <Breakdown item={p}/></li>)}</ol>
      </details>
    </>}
    {(run || error) && <button onClick={()=>submit("reset")}>Reset recommendations</button>}
  </fieldset>;
}
