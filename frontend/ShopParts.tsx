import { useState, useRef } from "react";
import { Gift, Star, X, Heart, Mic, ArrowUp } from "lucide-react";
import products from "./products.json";
import type { Decision } from "./Shortlist";

export type Item = {
  id: string;
  title: string;
  price: number;
  tile: number;
  tag: string;
  days: number;
};
export const catalog: Record<string, Item> = products;
export const money = (v: number) => "$" + (v / 100).toFixed(2);
export type Person = {
  id: string;
  name: string;
  relationship: string;
  nickname?: string;
  age?: number;
};
export type Session = {
  history: { role: string; text: string }[];
  recipient_id?: string;
  matches: Person[];
  request: {
    possible_categories: string[];
    recipient: {
      name?: string;
      relationship?: string;
      age?: number;
      preferences: { topic: string; polarity: string }[];
    };
    occasion: { kind?: string; on?: string };
    constraints: {
      minimum?: number;
      maximum?: number;
      excluded: string[];
      deadline?: string;
    };
  };
};
export type Run = Decision & {
  run_id: string;
  next: { id: string } | null;
  memory: Record<string, number>;
  history: { product_id: string; action: string }[];
  empty?: { code: string };
};
export type Row = Record<string, string | number | boolean | null>;
export type Detail = Person & {
  gifts: Row[];
  preferences: Row[];
  occasions: Row[];
};
export type EventInfo = {
  name: string;
  event: string;
  recipient: string;
  kind: string;
  on: string;
  due: boolean;
  previous: string[];
  ideas: string[];
};
export type Account = { settings: Row | null; recipients: Person[] };

export function Photo({ item }: { item?: Item }) {
  const [failed, fail] = useState(false);
  const tile = item?.tile ?? 62;
  return (
    <div
      className="photo"
      role="img"
      aria-label={"Representative image of " + (item?.title ?? "a gift")}
    >
      {failed ? (
        <Gift size={54} />
      ) : (
        <img
          alt=""
          draggable={false}
          src={"/art/" + Math.floor(tile / 16) + ".png"}
          style={{
            transformOrigin:
              (tile % 4) * 25 +
              12.5 +
              "% " +
              ((Math.floor(tile / 4) % 4) * 25 + 12.5) +
              "%",
            left: -100 * (tile % 4) + "%",
            top: -100 * (Math.floor(tile / 4) % 4) + "%",
          }}
          onError={() => fail(true)}
        />
      )}
    </div>
  );
}

export function Swipe({
  item,
  act,
  reason,
  busy,
}: {
  item: Item;
  act: (action: string, why?: string) => void;
  reason: string;
  busy: boolean;
}) {
  const [dx, move] = useState(0);
  const [why, setWhy] = useState("");
  const start = useRef<[number, number] | undefined>(undefined);
  return (
    <section className="deck" aria-label="Gift discovery">
      <article
        className="swipe"
        tabIndex={0}
        ref={(el) => {
          if (el && document.activeElement === document.body)
            el.focus({ preventScroll: true });
        }}
        aria-label={
          item.title + ". Left arrow to pass, right to like, up for super-like"
        }
        style={{
          transform: "translateX(" + dx + "px) rotate(" + dx / 20 + "deg)",
        }}
        onKeyDown={(e) => {
          if (e.repeat || busy) return;
          const action: Record<string, string> = {
            ArrowLeft: "pass",
            ArrowRight: "like",
            ArrowUp: "super_like",
          };
          if (action[e.key]) {
            e.preventDefault();
            act(action[e.key], why);
          }
        }}
        onPointerDown={(e) => {
          if (e.isPrimary && !busy && e.button === 0) {
            start.current = [e.clientX, e.clientY];
            e.currentTarget.setPointerCapture(e.pointerId);
          }
        }}
        onPointerMove={(e) => {
          if (start.current && e.isPrimary)
            move(Math.max(-115, Math.min(115, e.clientX - start.current[0])));
        }}
        onPointerCancel={() => {
          move(0);
          start.current = undefined;
        }}
        onPointerUp={(e) => {
          if (!start.current || !e.isPrimary) return;
          const x = e.clientX - start.current[0],
            y = e.clientY - start.current[1];
          start.current = undefined;
          move(0);
          if (Math.abs(x) > 65 && Math.abs(x) > Math.abs(y) && !busy)
            act(x > 0 ? "like" : "pass", why);
        }}
      >
        <Photo item={item} />
        {Math.abs(dx) > 50 && (
          <strong className="stamp">{dx > 0 ? "Like" : "Pass"}</strong>
        )}
        <div className="description">
          <small>
            {item.tag} · {item.days}-day simulated delivery
          </small>
          <h2>{item.title}</h2>
          <b>{money(item.price)}</b>
          <p>{reason}</p>
        </div>
      </article>
      <div className="actions">
        <button onClick={() => act("pass", why)}>
          <X />
          Pass
        </button>
        <button className="gold" onClick={() => act("super_like")}>
          <Star />
          Super-like
        </button>
        <button className="primary" onClick={() => act("like")}>
          <Heart />
          Like
        </button>
      </div>
      <select
        aria-label="Optional pass reason"
        value={why}
        onChange={(e) => setWhy(e.target.value)}
      >
        <option value="">Pass reason (optional)</option>
        <option value="price">Too expensive</option>
        <option value="style">Not their style</option>
        <option value="owned">Already owns it</option>
        <option value="similar">Owns something similar</option>
        <option value="occasion">Wrong occasion</option>
      </select>
    </section>
  );
}

type Dictation = {
  start(): void;
  abort(): void;
  onresult: (e: { results: { transcript: string }[][] }) => void;
  onend: () => void;
  onerror: () => void;
};
export function Composer({
  send,
  value,
  set,
}: {
  send: (v: string) => void;
  value: string;
  set: (v: string) => void;
}) {
  const win = window as Window & {
    SpeechRecognition?: new () => Dictation;
    webkitSpeechRecognition?: new () => Dictation;
  };
  const Voice = win.SpeechRecognition ?? win.webkitSpeechRecognition;
  const [mic, record] = useState<Dictation>();
  const [problem, warn] = useState(false);
  function dictate() {
    if (mic) {
      mic.abort();
      return;
    }
    if (
      !Voice ||
      !confirm("Your browser may process audio externally. Start dictation?")
    )
      return;
    const r = new Voice();
    r.onresult = (e) => set((value + " " + e.results[0][0].transcript).trim());
    r.onerror = () => {
      warn(true);
      record(undefined);
    };
    r.onend = () => record(undefined);
    try {
      record(r);
      r.start();
    } catch {
      warn(true);
      record(undefined);
    }
  }
  return (
    <>
      <form
        className="composer"
        onSubmit={(e) => {
          e.preventDefault();
          if (value.trim() && !mic) send(value);
        }}
      >
        <textarea
          aria-label="Gift request"
          rows={2}
          placeholder="Who are you shopping for?"
          maxLength={2000}
          value={value}
          onChange={(e) => set(e.target.value)}
          onKeyDown={(e) => {
            if (
              e.key === "Enter" &&
              !e.shiftKey &&
              !e.nativeEvent.isComposing
            ) {
              e.preventDefault();
              e.currentTarget.form?.requestSubmit();
            }
          }}
        />
        {Voice && (
          <button
            type="button"
            aria-label={mic ? "Stop dictation" : "Dictate"}
            onClick={dictate}
          >
            {mic ? <X /> : <Mic />}
          </button>
        )}
        <button
          className="primary"
          aria-label="Send message"
          disabled={!value.trim() || !!mic}
        >
          <ArrowUp />
        </button>
      </form>
      {problem && <p>Dictation unavailable. Type your request instead.</p>}
    </>
  );
}
