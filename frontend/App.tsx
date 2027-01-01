import { Recommendations } from "./Recommendations";
import { useRef, useState } from "react";

import { MemoryPanel } from "./Memory";
export type Session = {
  recipient_id?:string;
  matches?:{id:string;name:string;relationship:string}[];
  history: { role: string; text: string }[];
  request: { constraints: object };
  result: { clarification?: { optional: boolean } } | null;
};
type Recognition = {
  start(): void;
  abort(): void;
  onend(): void;
  onerror(): void;
  onresult(event: { results: { transcript: string }[][] }): void;
};
type SpeechWindow = Window & {
  SpeechRecognition?: new () => Recognition;
  webkitSpeechRecognition?: new () => Recognition;
};

export function App() {
  const [state, setState] = useState<Session>();
  const [text, setText] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [recording, setRecording] = useState(false);
  const [revision,setRevision] = useState(0);
  const token = useRef("");
  const mic = useRef<Recognition | null>(null);
  const browser = typeof window === "undefined" ? undefined : window as SpeechWindow;
  const Speech = browser?.SpeechRecognition ?? browser?.webkitSpeechRecognition;

  async function send(path: string, value?: string) {
    setBusy(true);
    setError("");
    try {
      if (!token.current) {
        const init = await fetch("/api/sessions", {method:"POST"});
        if (!init.ok) throw Error();
        token.current = (await init.json()).token;
      }
      const response = await fetch("/api/" + path, {
        method: "POST",
        headers: {"Content-Type":"application/json", "X-Session":token.current},
        body: value ? JSON.stringify({text:value}) : undefined,
      });
      if (response.status === 404) {
        token.current = "";
        setState(undefined);
      }
      if (!response.ok) throw Error();
      setState(await response.json());
      setRevision(n=>n+1);
      setText("");
    } catch {
      setError("Session unavailable. Check the local API and retry.");
    } finally {
      setBusy(false);
    }
  }

  function dictate() {
    if (!Speech) return;
    if (mic.current) {
      mic.current.abort();
      return;
    }
    if (!window.confirm("Allow microphone dictation? Your browser may send audio to an external speech service. This app does not save audio.")) return;
    const rec = new Speech();
    mic.current = rec;
    rec.onresult = e => setText(old => (old + " " + e.results[0][0].transcript).trim());
    rec.onend = () => { mic.current = null; setRecording(false); };
    rec.onerror = () => { setError("Dictation unavailable. Type your message instead."); rec.onend(); };
    try { setRecording(true); rec.start(); } catch { rec.onerror(); }
  }

  return <section style={{maxWidth:760, margin:"auto", fontFamily:"system-ui", padding:16}}>
    <h1>AI Gift Concierge</h1>
    <small>Development console · Frontend ready ({import.meta.env.MODE})</small>
    <p>Who are you shopping for? Use fictional details for testing.</p>
    <MemoryPanel token={token.current} session={state} disabled={busy || recording}
      update={(next,key)=>{setState(next); token.current=key; setRevision(n=>n+1); setText("");}}/>
    <div aria-live="polite">{state?.history.map((m,i) =>
      <p key={i} style={{overflowWrap:"anywhere"}}><strong>{m.role === "user" ? "You" : "Concierge"}</strong> {m.text}</p>)}</div>
    <form onSubmit={e=>{e.preventDefault(); if (text.trim() && !busy && !recording) void send("messages",text);}}>
      <textarea aria-label="Gift request" maxLength={2000} rows={3} style={{width:"100%"}}
        value={text} disabled={busy} onChange={e=>setText(e.target.value)} />
      <button disabled={busy || recording || !text.trim()}>Send</button>{" "}
      {Speech && <button type="button" disabled={busy} onClick={dictate}>{recording ? "Recording · cancel" : "Dictate and edit"}</button>}{" "}
      {state?.result?.clarification?.optional && <button type="button" disabled={busy || recording} onClick={()=>send("messages","skip")}>Skip</button>}{" "}
      <button type="button" disabled={busy || recording} onClick={()=>send("reset")}>Reset session</button>
    </form>
    <p role="alert">{error}</p>
    {state && <><h2>Constraints (USD cents)</h2><pre style={{overflow:"auto"}}>{JSON.stringify(state.request.constraints,null,2)}</pre>
      <details><summary>Inspect extraction and preferences</summary><pre style={{overflow:"auto"}}>{JSON.stringify(state.result ?? state.request,null,2)}</pre></details></>}
    {state && <Recommendations recipient={state.recipient_id} saved={()=>setRevision(n=>n+1)} key={revision} token={token.current} disabled={busy || recording}/>}
  </section>;
}
