import { CalendarDays, ArrowRight, Plus, Download } from "lucide-react";
import { Editor } from "./Memory";
import {
  Photo,
  catalog,
  type Account,
  type Detail,
  type Row,
  type EventInfo,
} from "./ShopParts";

type Change = (path: string, method: string, data?: Row) => void;
export function Events({
  events,
  start,
  open,
}: {
  events: EventInfo[];
  start: (id: string, event?: string) => void;
  open: () => void;
}) {
  return (
    <section>
      <div className="line">
        <h2>Coming up</h2>
        <button onClick={open}>
          <Plus />
          Occasion
        </button>
      </div>
      {!events.length && (
        <div className="empty">
          <CalendarDays />
          <div>
            <strong>Keep track of important dates</strong>
            <p>Add a date to a profile and turn on in-app reminders.</p>
          </div>
        </div>
      )}
      {events.map((e) => (
        <article className="panel" key={e.event}>
          <small>
            {e.due ? "Coming soon · " : ""}
            {new Date(e.on + "T12:00:00").toLocaleDateString("en-US", {
              dateStyle: "long",
            })}
          </small>
          <h3>
            {e.name} · {e.kind}
          </h3>
          {!!e.previous.length && (
            <p>Previously given · {e.previous.join(", ")}</p>
          )}
          <p>Ideas · {e.ideas.join(", ") || "No eligible gifts"}</p>
          <button
            className="primary"
            onClick={() => start(e.recipient, e.event)}
          >
            Start gifting <ArrowRight />
          </button>{" "}
          <a href={"/api/memory/calendar/" + e.event}>Calendar file</a>
        </article>
      ))}
    </section>
  );
}

export function History({
  person,
  change,
}: {
  person: Detail;
  change: Change;
}) {
  const root = "/recipients/" + person.id + "/gifts";
  return (
    <>
      <h3>{person.name}’s gifts</h3>
      {!person.gifts.length && (
        <p>Saved ideas and past gifts will appear here.</p>
      )}
      {person.gifts.map((g) => (
        <details key={String(g.id)}>
          <summary>
            <span className="mini">
              <Photo item={catalog[String(g.product_id)]} />
            </span>
            {g.description} · {g.status === "saved" ? "Saved idea" : g.status === "selected" ? "Saved · Selected" : g.status} ·{" "}
            {g.day}
          </summary>
          <p>
            {g.occasion} {g.reaction}
          </p>
          <Editor
            kind="gifts"
            row={g}
            save={(d) => change(root + "/" + g.id, "PUT", d)}
          />
          <button
            className="danger"
            onClick={() => change(root + "/" + g.id, "DELETE")}
          >
            Delete gift
          </button>
        </details>
      ))}
      <details>
        <summary>Add a gift by hand</summary>
        <Editor kind="gifts" save={(d) => change(root, "POST", d)} />
      </details>
    </>
  );
}

export function People({
  account,
  people,
  events,
  id,
  choose,
  change,
  start,
}: {
  account: Account;
  people: Detail[];
  events: EventInfo[];
  id: string;
  choose: (id: string) => void;
  change: Change;
  start: (id: string, event?: string) => void;
}) {
  const p = people.find((r) => r.id === id);
  const root = "/recipients/" + id;
  const settings = account.settings;
  if (!settings)
    return (
      <section className="panel">
        <h2>Remember the people you shop for</h2>
        <p>
          Opt in to store profiles, saved ideas and preference suggestions on
          this server. A 30-day cookie gives anyone using this browser access.
          Use fictional details only. Enabling memory starts a fresh session.
        </p>
        <button
          className="primary"
          onClick={() => change("/consent", "POST", { consent: true })}
        >
          Enable recipient memory
        </button>
        <p>
          Cookie blocked?{" "}
          <a href="/" target="_blank" rel="noopener">
            Open in a new tab
          </a>
        </p>
      </section>
    );
  return (
    <>
      <details>
        <summary>Memory &amp; reminders</summary>
        <p>
          Reminders appear in this app only. Pausing keeps your stored data.
          Changes restart shopping.
        </p>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const data = new FormData(e.currentTarget);
            change("/settings", "PUT", {
              ...settings,
              zone: String(data.get("zone")),
              memory: data.has("memory"),
              reminders: data.has("reminders"),
            });
          }}
        >
          <label>
            <input
              type="checkbox"
              name="memory"
              defaultChecked={!!settings.memory}
            />{" "}
            Use memory
          </label>
          <label>
            <input
              type="checkbox"
              name="reminders"
              defaultChecked={!!settings.reminders}
            />{" "}
            In-app reminders
          </label>
          <label>
            Time zone
            <input name="zone" required defaultValue={String(settings.zone)} />
          </label>
          <button className="primary">Save settings</button>
        </form>
        <a href="/api/memory/export" download="gift-memory.json">
          <Download size={16} /> Export my data
        </a>
        <button className="danger" onClick={() => change("", "DELETE")}>
          Delete all guest data
        </button>
      </details>
      {!!settings.memory ? (
        <>
          <div className="chips">
            {people.map((r) => (
              <button
                key={r.id}
                aria-pressed={id === r.id}
                onClick={() => choose(r.id)}
              >
                <span className="avatar">{r.name[0]}</span>
                {r.name} · {r.relationship}
              </button>
            ))}
          </div>
          <details id="create">
            <summary>New recipient</summary>
            <p>Only a display name and relationship are needed.</p>
            <Editor
              kind="recipients"
              save={(d) => change("/recipients", "POST", d)}
            />
          </details>
          {p && (
            <article className="panel">
              <div className="line">
                <h2>{p.name}</h2>
                <button className="primary" onClick={() => start(id)}>
                  Start gifting
                </button>
              </div>
              <details>
                <summary>Edit profile</summary>
                <Editor
                  kind="recipients"
                  row={{
                    name: p.name,
                    relationship: p.relationship,
                    nickname: p.nickname ?? null,
                    age: p.age ?? null,
                  }}
                  save={(d) => change(root, "PUT", d)}
                />
                <button
                  className="danger"
                  onClick={() => change(root, "DELETE")}
                >
                  Delete profile
                </button>
              </details>
              <h3>Interests &amp; dislikes</h3>
              {p.preferences
                .filter((x) =>
                  ["confirmed", "pending"].includes(String(x.status)),
                )
                .map((x) => {
                  const path = root + "/preferences/" + x.id;
                  return (
                    <details key={String(x.id)}>
                      <summary>
                        {x.status === "pending" ? "Suggested" : "Confirmed"} ·{" "}
                        {x.polarity === 1 ? "Likes" : "Dislikes"} {x.topic}
                      </summary>
                      <p>
                        From {x.source} · {x.occasion}
                      </p>
                      <Editor
                        kind="preferences"
                        row={x}
                        save={(d) => change(path, "PUT", d)}
                      />
                      <button
                        onClick={() =>
                          change(path, "PUT", {
                            decision: "reject",
                            topic: x.topic,
                          })
                        }
                      >
                        Reject or withdraw
                      </button>
                      <button
                        className="danger"
                        onClick={() => change(path, "DELETE")}
                      >
                        Delete preference
                      </button>
                    </details>
                  );
                })}
              <details>
                <summary>Add preference</summary>
                <Editor
                  kind="preferences"
                  save={(d) => change(root + "/preferences", "POST", d)}
                />
              </details>
              <h3>Special dates</h3>
              {p.occasions.map((x) => (
                <details key={String(x.id)}>
                  <summary>
                    {x.kind} · {x.month}/{x.day}{" "}
                    {x.annual ? "every year" : x.year}
                  </summary>
                  <Editor
                    kind="occasions"
                    row={x}
                    save={(d) => change(root + "/occasions/" + x.id, "PUT", d)}
                  />
                  <a href={"/api/memory/calendar/" + x.id}>
                    Download calendar event
                  </a>
                  <button
                    className="danger"
                    onClick={() =>
                      change(root + "/occasions/" + x.id, "DELETE")
                    }
                  >
                    Delete occasion
                  </button>
                </details>
              ))}
              <details id="occasion">
                <summary>Add occasion</summary>
                <p>
                  Enter a birthday, anniversary, holiday or custom name. Turn on
                  reminders above for upcoming ideas.
                </p>
                <Editor
                  kind="occasions"
                  save={(d) => change(root + "/occasions", "POST", d)}
                />
              </details>
              <History person={p} change={change} />
            </article>
          )}
          <Events
            events={events}
            start={start}
            open={() => {
              const el = document.querySelector<HTMLDetailsElement>(
                p ? "#occasion" : "#create",
              );
              if (el) {
                el.open = true;
                el.scrollIntoView();
              }
            }}
          />
        </>
      ) : (
        <p>Memory is paused. Resume in settings to use your profiles.</p>
      )}
    </>
  );
}
