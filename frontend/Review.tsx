import { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import { Gift, Check } from "lucide-react";
import "@fontsource-variable/dm-sans/index.css";
import "./shop.css";
import "./journey.css";

type PublicCard = { title: string; description: string; tile: number };
type Poll = { message: string; choices: PublicCard[] };
const invitation = location.hash.slice(1);
const fresh = () =>
  Array.from(crypto.getRandomValues(new Uint8Array(16)), (x) =>
    x.toString(16).padStart(2, "0"),
  ).join("");
const reviewer = (() => {
  try {
    const id = localStorage.getItem("ribbon.ballot") || fresh();
    localStorage.setItem("ribbon.ballot", id);
    return id;
  } catch {
    return fresh();
  }
})();

async function submit(vote?: { choice: number; comment: string | null }) {
  const res = await fetch("/api/consult/" + (vote ? "vote" : "open"), {
    method: "POST",
    cache: "no-store",
    credentials: "omit",
    referrerPolicy: "no-referrer",
    headers: {
      "Content-Type": "application/json",
      "X-Invite": invitation,
      "X-Reviewer": reviewer,
    },
    body: vote ? JSON.stringify(vote) : undefined,
  });
  if (!res.ok) {
    const code = (await res.json()).detail;
    throw Error(
      res.status === 410
        ? code === "Revoked"
          ? "The shopper revoked this invitation."
          : "This invitation expired."
        : res.status === 404
          ? "This invitation is unavailable or has expired."
          : res.status === 409
            ? "This browser has already voted."
            : res.status === 422
              ? "Please remove numbers and contact details."
              : res.status === 429
                ? "Voting has closed."
                : "Could not load this invitation.",
    );
  }
  return res.json();
}
function Review() {
  const [poll, setPoll] = useState<Poll>(),
    [choice, pick] = useState(-1),
    [comment, write] = useState("");
  const [busy, wait] = useState(true),
    [done, finish] = useState(false),
    [error, warn] = useState("");
  async function send(vote = false) {
    wait(true);
    warn("");
    try {
      const result = await submit(
        vote ? { choice, comment: comment.trim() || null } : undefined,
      );
      if (vote) finish(true);
      else setPoll(result);
    } catch (e) {
      warn(
        e instanceof TypeError
          ? "Connection failed. Please retry."
          : (e as Error).message,
      );
    } finally {
      wait(false);
    }
  }
  useEffect(() => {
    void send();
  }, []);
  return (
    <div className="shop journey">
      <section className="wrap narrow">
        <div className="brand">
          <span>
            <Gift />
          </span>
          Ribbon
        </div>
        {done ? (
          <div role="status" className="welcome">
            <Check />
            <h1>Vote recorded</h1>
            <p>Thanks for helping. The shopper makes the final choice.</p>
          </div>
        ) : (
          <>
            <h1>Which gift would you pick?</h1>
            {busy && <p role="status">Just a moment…</p>}
            {error && <p role="alert">{error}</p>}
            {!poll && !busy && (
              <button onClick={() => send()}>Try again</button>
            )}
            {poll && (
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  void send(true);
                }}
              >
                <p>
                  {poll.message ||
                    "Choose your favorite to help someone decide."}
                </p>
                <fieldset disabled={busy}>
                  <legend>Pick one gift</legend>
                  {poll.choices.map(({ title, description, tile }, i) => (
                    <label className="ballot" key={i}>
                      <input
                        type="radio"
                        name="choice"
                        required
                        checked={choice === i}
                        onChange={() => pick(i)}
                      />
                      <span className="photo">
                        <img
                          alt=""
                          draggable={false}
                          src={"/art/" + Math.floor(tile / 16) + ".png"}
                          style={{
                            left: -100 * (tile % 4) + "%",
                            top: -100 * (Math.floor(tile / 4) % 4) + "%",
                          }}
                        />
                      </span>
                      <span>
                        <b>{title}</b>
                        <br />
                        <small>{description}</small>
                      </span>
                    </label>
                  ))}
                  <label>
                    Why this one? (optional)
                    <textarea
                      maxLength={240}
                      value={comment}
                      onChange={(e) => write(e.target.value)}
                      placeholder="No names, numbers or contact details"
                    />
                  </label>
                  <button className="primary full" disabled={choice < 0}>
                    Submit vote
                  </button>
                </fieldset>
              </form>
            )}
          </>
        )}
        <small>
          Independent demo · Illustrative images. One vote per browser storage
          profile. Comments go to the shopper.
        </small>
      </section>
    </div>
  );
}
createRoot(document.getElementById("review")!).render(<Review />);
