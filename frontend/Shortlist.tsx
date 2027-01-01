type Gift = {
  id: string; title: string; price: number; explanation: string; relevance: number;
  quality: number; bonus: number; diversity: number | null;
};
export type Decision = {
  revision: number;
  remaining: number;
  status: {recommended:boolean; reason:string|null; distance:number; cosine:number; overlap:number;
    jaccard:number; uncertainty:number; evidence:number; positive:number; robustness:number};
  shortlist: {items: Gift[]; reason:string; method:string; limitation:string|null} | null;
  selected:string|null;
};

type Props = {
  run: Decision; method:string; change:(value:string)=>void;
  submit:(path:string,id?:string)=>void;
};

export function Shortlist({run,method,change,submit}:Props) {
  const {status:s,shortlist:list} = run;
  return <section aria-label="Stopping and shortlist">
    <p role="status"><strong>{s.recommended ? "Review your options" : "More feedback may help"}</strong>
      {s.reason && " / "+s.reason.replaceAll("_"," ")}</p>
    <p>Top-three overlap {(s.overlap*100).toFixed(0)}% | Top-five Jaccard {s.jaccard.toFixed(2)}
      {" "} | Weight change {s.distance.toFixed(2)} | Cosine {s.cosine.toFixed(2)}</p>
    <p>Evidence {s.evidence.toFixed(2)} | Positive {s.positive}
      {" "} | Uncertainty index {s.uncertainty.toFixed(2)} | Robustness {s.robustness.toFixed(2)}</p>
    <label>Shortlist method <select value={method} onChange={e=>change(e.target.value)}>
      <option value="top">Top three</option><option value="mmr">MMR</option><option value="joint">Joint optimization</option>
    </select></label>{" "}
    <button onClick={()=>submit("finish")}>Show my recommendations</button>{" "}
    {s.recommended && !list && <button onClick={()=>submit("shortlist")}>Accept suggested stop</button>}
    {list && <>
      <h3>Alternatives / {list.method}</h3>
      <p>{list.reason.replaceAll("_"," ")}. Each gift is a separate option.</p>
      {list.limitation && <p role="status">{list.limitation}</p>}
      {list.items.map(p=><article key={p.id} style={{borderTop:"1px solid #bbb",paddingBottom:12}}>
        <h4>{p.title} / USD {(p.price/100).toFixed(2)}</h4>
        <p>{p.explanation}</p>
        <p>Relevance {p.relevance.toFixed(3)} | Bonus {p.bonus.toFixed(2)} | Adjusted {p.quality.toFixed(3)}
          {" "} | Diversity {p.diversity?.toFixed(3) ?? "n/a"}</p>
        <button disabled={run.selected===p.id} onClick={()=>submit("select",p.id)}>
          {run.selected===p.id ? "Selected for this session" : "Select this gift"}</button>
      </article>)}
      <button disabled={run.remaining===0} onClick={()=>submit("continue")}>Continue exploring</button>
      <p>To refine, send a new message above. The current recommendation run will reset.</p>
    </>}
  </section>;
}
