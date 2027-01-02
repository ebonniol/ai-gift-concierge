import { useState, useEffect } from "react";
import {
  Check,
  Copy,
  Share2,
  Gift,
  ArrowRight,
  PenLine,
  Users,
} from "lucide-react";
import { catalog, money, Photo, type Run, type Session } from "./ShopParts";
import { openings, limits, suggest, type Tone } from "./notes";
import "./journey.css";

async function call<T>(
  token: string,
  path: string,
  body?: object,
  method = body ? "POST" : "GET",
): Promise<T> {
  const res = await fetch("/api/" + path, {
    method,
    headers: { "Content-Type": "application/json", "X-Session": token },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok)
    throw Error(
      res.status === 409
        ? "This gift or session changed. Refresh and review your picks."
        : res.status === 422
          ? "Use a generic question without names, contact details or amounts."
          : res.status === 429
            ? "Invitation limit reached."
            : "Request unavailable. Check your session and try again.",
    );
  return res.json();
}
const revision = (run: Run) => ({ run_id: run.run_id, revision: run.revision });
const problem = (e: unknown) =>
  e instanceof TypeError
    ? "Connection interrupted. Retry the same request."
    : (e as Error).message;
type Props = { run: Run; token: string };
type Invitation = {
  id: string;
  expires: string;
  choices: { title: string }[];
  revoked: number;
  votes: { choice: number; comment: string }[];
};

export function SaveIdea({
  run,
  token,
  id,
  refresh,
}: { id: string; refresh: () => Promise<void> } & Props) {
  const [state, set] = useState("Save idea");
  return (
    <button
      className="full"
      disabled={state !== "Save idea" && state !== "Retry save"}
      onClick={async () => {
        set("Saving…");
        try {
          await call(token, "checkout/idea", {
            ...revision(run),
            product_id: id,
          });
          await refresh();
          set("Saved to My Gifts");
        } catch {
          set("Retry save");
        }
      }}
    >
      {state}
    </button>
  );
}

export function Opinions({ run, token }: { run?: Run; token: string }) {
  const [polls, set] = useState<Invitation[]>([]),
    [link, remember] = useState<{ id: string; url: string }>();
  const [busy, wait] = useState(false),
    [msg, tell] = useState("");
  const [message, write] = useState("Which would you choose?"),
    [days, expire] = useState(7);
  async function task(fn: () => Promise<void>) {
    wait(true);
    tell("");
    try {
      await fn();
    } catch (e) {
      tell(problem(e));
    } finally {
      wait(false);
    }
  }
  async function refresh() {
    set(await call<Invitation[]>(token, "consult"));
  }
  useEffect(() => {
    void task(refresh);
  }, [token]);
  async function create() {
    const result = await call<{ id: string; invitation: string }>(
      token,
      "consult",
      { ...revision(run!), days, message: message.trim() || null },
    );
    remember({
      id: result.id,
      url: location.origin + "/consult.html#" + result.invitation,
    });
    await refresh();
  }
  return (
    <div className="journey">
      {run && (
        <>
          <h2>
            <Users /> Help me decide
          </h2>
          <p>
            Invite someone to vote on these gifts. Only the illustrated options
            and your question are shared. Anyone with the link can vote.
          </p>
          <label>
            Question (optional)
            <input
              maxLength={160}
              value={message}
              onChange={(e) => write(e.target.value)}
            />
          </label>
          <small>
            Use generic words only. Try “Which gift looks most useful?”
          </small>
          <label>
            Expires in days
            <input
              type="number"
              min="1"
              max="30"
              value={days}
              onChange={(e) => expire(Number(e.target.value))}
            />
          </label>
          <button
            className="primary full"
            disabled={busy || days < 1 || days > 30}
            onClick={() => task(create)}
          >
            Create invitation
          </button>
          <p>
            Localhost links work only on this device unless the server is made
            accessible. Copy before leaving. Without memory, keep this shopping
            session open to manage the link.
          </p>
        </>
      )}
      {link && (
        <div className="welcome">
          <label>
            Invitation link
            <input
              readOnly
              value={link.url}
              onFocus={(e) => e.target.select()}
            />
          </label>
          <div className="chips">
            <button
              onClick={async () => {
                try {
                  await navigator.clipboard.writeText(link.url);
                  tell("Link copied.");
                } catch {
                  tell("Select the link and copy it manually.");
                }
              }}
            >
              <Copy />
              Copy link
            </button>
            {typeof navigator.share === "function" && (
              <button
                onClick={async () => {
                  try {
                    await navigator.share({ url: link.url });
                  } catch {
                    tell("Share closed. You can copy the link.");
                  }
                }}
              >
                <Share2 />
                Share
              </button>
            )}
            <a href={"sms:?body=" + encodeURIComponent(link.url)}>
              Open SMS draft
            </a>
          </div>
        </div>
      )}
      <button disabled={busy} onClick={() => task(refresh)}>
        Refresh votes
      </button>
      <span role="status">{busy ? " Loading…" : msg}</span>
      {!busy && !polls.length && <p>No current invitations.</p>}
      {polls.map((p) => (
        <section className="panel" key={p.id}>
          <small>
            {p.revoked
              ? "Revoked"
              : "Expires " + new Date(p.expires).toLocaleString()}
          </small>
          {p.choices.map((c, i) => (
            <div key={i}>
              <b>{c.title}</b> · {p.votes.filter((v) => v.choice === i).length}{" "}
              votes
              {p.votes
                .filter((v) => v.choice === i && v.comment)
                .map((v, j) => (
                  <p key={j}>“{v.comment}”</p>
                ))}
            </div>
          ))}
          {!p.revoked && (
            <button
              className="danger"
              disabled={busy}
              onClick={() =>
                task(async () => {
                  await call(token, "consult/" + p.id, undefined, "DELETE");
                  if (p.id === link?.id) remember(undefined);
                  await refresh();
                })
              }
            >
              Revoke invitation
            </button>
          )}
        </section>
      ))}
      <small>
        Anonymous votes are advisory. Clearing browser storage can allow another
        vote.
      </small>
    </div>
  );
}

type Review = { price: number; days: number; options: string[] };
type Receipt = { persistent: boolean; title: string; fulfillment: string };
export function Checkout({
  run,
  token,
  session,
  name,
  refresh,
}: { session: Session; name: string; refresh: () => Promise<void> } & Props) {
  const [step, go] = useState(-1),
    [info, set] = useState<Review>(),
    [receipt, done] = useState<Receipt>();
  const [method, choose] = useState("delivery"),
    [note, write] = useState(""),
    [detail, personal] = useState("");
  const [tone, style] = useState<Tone>("Warm and casual"),
    [length, size] = useState<keyof typeof limits>("Medium");
  const [v, bump] = useState(0),
    [busy, wait] = useState(false),
    [error, warn] = useState("");
  const item = catalog[run.selected!];
  const body = { ...revision(run), product_id: item.id };
  const occasion = session.request.occasion.kind || "";
  const relationship = session.request.recipient.relationship || "";
  function next(n: number) {
    go(n);
    requestAnimationFrame(() =>
      document.getElementById("order")?.scrollIntoView({ block: "start" }),
    );
  }
  async function submit(confirm = false) {
    wait(true);
    warn("");
    try {
      if (confirm) {
        const result = await call<Receipt>(token, "checkout/confirm", {
          ...body,
          fulfillment: method,
        });
        done(result);
        next(4);
        await refresh();
      } else {
        const review = await call<Review>(token, "checkout/review", body);
        set(review);
        choose(review.options.includes("delivery") ? "delivery" : "pickup");
        next(0);
      }
    } catch (e) {
      warn(problem(e));
    } finally {
      wait(false);
    }
  }
  return (
    <section className="journey" id="order" data-open={step >= 0}>
      {step < 0 ? (
        <button
          className="primary full"
          disabled={busy}
          onClick={() => submit()}
        >
          Simulated checkout <ArrowRight />
        </button>
      ) : (
        <fieldset disabled={busy}>
          <div className="line">
            <strong>
              <Gift /> Simulation only
            </strong>
            {step < 4 && <small>Step {step + 1} of 4</small>}
          </div>
          <h2>
            {
              [
                "Review your gift",
                "How should it arrive?",
                "Add a personal note",
                "Review simulated order",
                "Simulation complete",
              ][step]
            }
          </h2>
          {step !== 2 && (
            <div className="orderItem">
              <Photo item={item} />
              <div>
                <b>{item.title}</b>
                <p>
                  {money(info!.price)} · {name}
                  {occasion ? " · " + occasion : ""}
                </p>
              </div>
            </div>
          )}
          {step === 0 && (
            <p>
              No payment or address required. Nothing will be reserved or sent.
            </p>
          )}
          {step === 1 &&
            info?.options.map((x) => (
              <label className="ballot" key={x}>
                <input
                  type="radio"
                  checked={x === method}
                  name="method"
                  onChange={() => choose(x)}
                />
                {x === "pickup"
                  ? "Pickup · Today"
                  : "Delivery · " + info.days + " days"}
              </label>
            ))}
          {step === 2 && (
            <>
              <p>
                Write your own message or try an editable local template. No AI
                service is used.
              </p>
              <div className="line">
                <label>
                  Tone
                  <select
                    value={tone}
                    onChange={(e) => style(e.target.value as Tone)}
                  >
                    {Object.keys(openings).map((x) => (
                      <option key={x}>{x}</option>
                    ))}
                  </select>
                </label>
                <label>
                  Length
                  <select
                    value={length}
                    onChange={(e) =>
                      size(e.target.value as keyof typeof limits)
                    }
                  >
                    {Object.keys(limits).map((x) => (
                      <option key={x}>{x}</option>
                    ))}
                  </select>
                </label>
              </div>
              <label>
                Personal line (optional)
                <input
                  placeholder="For your next garden project!"
                  maxLength={90}
                  value={detail}
                  onChange={(e) => personal(e.target.value)}
                />
              </label>
              <button
                onClick={() => {
                  write(
                    suggest(tone, length, v, occasion, relationship, detail),
                  );
                  bump(v + 1);
                }}
              >
                <PenLine />
                {v ? "Try another template" : "Suggest a note"}
              </button>
              <label>
                Your message
                <textarea
                  rows={5}
                  maxLength={500}
                  value={note}
                  onChange={(e) => write(e.target.value)}
                />
              </label>
              <small>
                {note.length}/500 · Templates replace the draft and skip lines
                that don’t fit. Review before continuing.
              </small>
            </>
          )}
          {step >= 3 && (
            <>
              <p>
                Simulated {method} ·{" "}
                {method === "pickup" ? "Today" : info!.days + " days"}
              </p>
              <div className="line">
                <b>Item subtotal</b>
                <b>{money(info!.price)}</b>
              </div>
              <small>
                Taxes and fees unavailable. No charge, reservation or delivery.
              </small>
              {note && <blockquote>{note}</blockquote>}
            </>
          )}
          {step === 3 && (
            <p>
              {session.recipient_id
                ? "Adds one planned gift to history."
                : "Temporary only. No profile will be created."}{" "}
              The note stays in this view.
            </p>
          )}
          {receipt ? (
            <div className="welcome" role="status">
              <Check />{" "}
              {receipt.persistent
                ? "Recorded as planned in My Gifts."
                : "Temporary demo complete."}{" "}
              Nothing was purchased or sent.
            </div>
          ) : (
            <div className="line">
              <button onClick={() => next(step - 1)}>
                {step === 0 ? "Close" : "Back"}
              </button>
              <button
                className="primary"
                onClick={() => (step === 3 ? submit(true) : next(step + 1))}
              >
                {step === 3 ? "Confirm simulated order" : "Continue"}
              </button>
            </div>
          )}
        </fieldset>
      )}
      {busy && <p role="status">Checking…</p>}
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
