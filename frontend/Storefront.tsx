import { useEffect, useRef, useState } from "react";
import {
  House,
  Sparkles,
  Users,
  Gift,
  ArrowRight,
  Heart,
  Plus,
  ChevronRight,
  ExternalLink,
  FlaskConical,
  Check,
} from "lucide-react";
import {
  Photo,
  Swipe,
  Composer,
  catalog,
  money,
  type Session,
  type Run,
  type Account,
  type Detail,
  type EventInfo,
  type Row,
} from "./ShopParts";
import { People, History, Events } from "./People";
import { Checkout, Opinions, SaveIdea } from "./Journey";

const destinations = ["Home", "Gift Assistant", "Recipients", "My Gifts"];
const icons = [House, Sparkles, Users, Gift];
const featured = ["design-0-1", "2", "design-6-11", "5", "design-10-18"].map(
  (k) => catalog["synthetic:" + k],
);
const categories = [
  "Technology",
  "Gardening",
  "Kitchen",
  "Arts",
  "Travel",
  "Home",
];
const prompts = [
  "Mom loves gardening, under $60",
  "A birthday gift for my sister",
  "A friend who loves cooking",
];
const mem = "/memory";
const key = "ribbon.session";
function remember(token: string) {
  try {
    if (token) sessionStorage.setItem(key, token);
    else sessionStorage.removeItem(key);
  } catch {
    /* Cookie-restricted embeds can still shop in memory. */
  }
}
async function request<T>(
  path: string,
  method = "GET",
  body?: object,
  token = "",
): Promise<T> {
  const res = await fetch("/api" + path, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { "X-Session": token } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) throw new Error(String(res.status));
  return res.json();
}

export function Storefront() {
  const [page, go] = useState(0),
    [session, setSession] = useState<Session>(),
    [run, setRun] = useState<Run>();
  const [account, setAccount] = useState<Account>({
      settings: null,
      recipients: [],
    }),
    [people, setPeople] = useState<Detail[]>([]);
  const [events, setEvents] = useState<EventInfo[]>([]),
    [id, choose] = useState(""),
    [text, setText] = useState("");
  const [busy, setBusy] = useState(true),
    [error, setError] = useState(""),
    [notice, tell] = useState("");
  const [liked, showLiked] = useState(false),
    [generation, bump] = useState(0);
  const token = useRef("");
  const active = people.find((p) => p.id === session?.recipient_id);
  const enabled = !!account.settings?.memory;
  function navigate(n: number) {
    go(n);
    tell("");
    window.scrollTo(0, 0);
  }
  function bind(t: string, s?: Session, r?: Run) {
    token.current = t;
    remember(t);
    setSession(s);
    setRun(r);
    showLiked(false);
    setText("");
  }
  async function load() {
    const a = await request<Account>(mem);
    const list = a.settings?.memory
      ? await Promise.all(
          a.recipients.map((p) => request<Detail>(mem + "/recipients/" + p.id)),
        )
      : [];
    const upcoming = a.settings?.reminders
      ? await request<EventInfo[]>(mem + "/upcoming")
      : [];
    setAccount(a);
    setPeople(list);
    setEvents(upcoming);
    choose((old) => (list.some((p) => p.id === old) ? old : list[0]?.id || ""));
  }
  async function work(fn: () => Promise<void>) {
    setBusy(true);
    setError("");
    tell("");
    try {
      await fn();
    } catch (e) {
      const code = (e as Error).message;
      if (code === "404" || code === "401") {
        bind("");
        setPeople([]);
        setEvents([]);
        setAccount({ settings: null, recipients: [] });
      }
      window.scrollTo(0, 0);
      setError(
        code === "422"
          ? "Check your details and dates, then try again."
          : code === "409"
            ? "This session changed. Refresh to see the latest version."
            : code === "404" || code === "401"
              ? "Session unavailable. Refresh or start again."
              : "Connection interrupted. Refresh before retrying to check what was saved.",
      );
    } finally {
      setBusy(false);
    }
  }
  async function restore() {
    await load();
    let t = "";
    try {
      t = sessionStorage.getItem(key) || "";
    } catch {
      /* optional */
    }
    if (!t) return;
    const s = await request<Session>("/session", "GET", undefined, t);
    let r: Run | undefined;
    try {
      r = await request<Run>("/recommendations/state", "GET", undefined, t);
    } catch (e) {
      if ((e as Error).message !== "409") throw e;
    }
    bind(t, s, r);
  }
  useEffect(() => {
    void work(restore);
  }, []);
  async function create() {
    return (await request<{ token: string }>("/sessions", "POST")).token;
  }
  function start(recipient?: string, event?: string) {
    void work(async () => {
      const t = await create();
      const s = enabled
        ? await request<Session>(
            mem + "/start",
            "POST",
            { recipient, event },
            t,
          )
        : await request<Session>("/session", "GET", undefined, t);
      bind(t, s);
      navigate(1);
    });
  }
  function send(value: string, fresh = false) {
    void work(async () => {
      const t = (!fresh && token.current) || (await create());
      bind(t, await request<Session>("/messages", "POST", { text: value }, t));
      navigate(1);
    });
  }
  function change(path: string, method: string, data?: Row) {
    if (method === "DELETE" && !confirm("Permanently delete this data?"))
      return;
    void work(async () => {
      const row = await request<Row>(mem + path, method, data, token.current);
      if (path === "/consent" && !(await request<Account>(mem)).settings) {
        setError("Cookie blocked. Open Ribbon in a new tab to enable memory.");
        return;
      }
      if (
        !path ||
        ["/settings", "/consent"].includes(path) ||
        path.includes("/occasions/") ||
        /^\/recipients\/[^/]+$/.test(path)
      )
        bind("");
      else setRun(undefined);
      if (method === "DELETE") {
        setEvents([]);
        setPeople([]);
      }
      await load();
      bump((n) => n + 1);
      if (path === "/recipients") choose(String(row.id));
      tell(
        method === "DELETE"
          ? "Deleted."
          : path === "/consent"
            ? "Memory enabled."
            : "Saved.",
      );
    });
  }
  function rec(path: string, extra: object = {}) {
    void work(async () => {
      const t = token.current || (await create());
      if (!token.current)
        bind(t, await request<Session>("/session", "GET", undefined, t));
      const data =
        path === "init"
          ? {
              learner: "fixed",
              policy: "ucb",
              ranking: "hybrid",
              trend: 0.06,
              controls: { stop: "hybrid", minimum: 5, maximum: 15 },
            }
          : { run_id: run?.run_id, revision: run?.revision, ...extra };
      const next = await request<Run>(
        "/recommendations/" + path,
        "POST",
        data,
        t,
      );
      setRun(next);
      showLiked(false);
      if (path !== "swipe") window.scrollTo(0, 0);
    });
  }
  const r = session?.request,
    c = r?.constraints;
  const chips = [
    active?.name || r?.recipient.name,
    r?.recipient.relationship,
    r?.recipient.age && "Age " + r.recipient.age,
    r?.occasion.kind,
    r?.occasion.on,
    ...(r?.recipient.preferences.map(
      (p) => (p.polarity === "negative" ? "Avoid " : "") + p.topic,
    ) ?? []),
    c?.minimum != null && "From " + money(c.minimum),
    c?.maximum != null && "Up to " + money(c.maximum),
    ...(c?.excluded.map((x) => "Skip " + x) ?? []),
    c?.deadline && "By " + c.deadline,
  ].filter(Boolean);
  const item = run?.next && catalog[run.next.id];
  const likes = run?.history.filter((x) => x.action !== "pass") ?? [];
  const choice = run?.selected && catalog[run.selected];
  const title = active?.name || r?.recipient.name || r?.recipient.relationship;
  const edit = (value = "") => {
    setRun(undefined);
    setText("Actually, " + value);
    requestAnimationFrame(() => document.querySelector("textarea")?.focus());
  };
  const newProfile = () => {
    navigate(2);
    requestAnimationFrame(() => {
      const el = document.querySelector<HTMLDetailsElement>("#create");
      if (el) el.open = true;
    });
  };
  const profiles = (
    <div className="chips">
      {people.map((p) => (
        <button key={p.id} onClick={() => start(p.id)}>
          <span className="avatar">{p.name[0]}</span>
          {p.name}
        </button>
      ))}
      <button onClick={newProfile}>
        <Plus />
        New recipient
      </button>
    </div>
  );
  const list = run?.shortlist?.items;
  return (
    <div className="shop">
      <header>
        <div className="wrap line">
          <button className="brand" onClick={() => navigate(0)}>
            <span>
              <Gift />
            </span>
            Ribbon
          </button>
          <nav aria-label="Main">
            {destinations.map((d, i) => {
              const Icon = icons[i];
              return (
                <button
                  key={d}
                  aria-current={page === i ? "page" : undefined}
                  onClick={() => navigate(i)}
                >
                  <Icon />
                  {d}
                </button>
              );
            })}
          </nav>
          <a
            className="lablink"
            href="/analysis"
            target="_blank"
            rel="noopener"
          >
            <FlaskConical />
            Analysis demo
          </a>
        </div>
      </header>
      <div className="wrap content">
        {window.self !== window.top && (
          <a href="/" target="_blank" rel="noopener">
            Open in a new tab for saved profiles <ExternalLink />
          </a>
        )}
        <div role="status" className={busy ? "status loading" : "status"}>
          {busy ? "Updating…" : notice}
        </div>
        {error && (
          <div role="alert" className="panel">
            {error} <button onClick={() => work(restore)}>Refresh</button>
          </div>
        )}
        <fieldset disabled={busy}>
          {page === 0 && (
            <>
              <section className="hero">
                <div>
                  <strong>
                    <Sparkles /> Gift Assistant
                  </strong>
                  <h1>
                    Find a gift that
                    <br />
                    feels like <em>them.</em>
                  </h1>
                  <p>
                    Tell us a little about someone. We’ll help you find
                    something they’ll love.
                  </p>
                  <button
                    className="primary"
                    onClick={() => {
                      if (session) bind("");
                      navigate(1);
                    }}
                  >
                    Find a gift <ArrowRight />
                  </button>
                </div>
              </section>
              {session && (
                <button className="resume" onClick={() => navigate(1)}>
                  Continue shopping {title ? "for " + title : ""}{" "}
                  <ChevronRight />
                </button>
              )}
              <div className="line">
                <h2>Trending gift categories</h2>
                <small>Simulated trends · Illustrative photos</small>
              </div>
              <div className="categories">
                {categories.map((name, i) => (
                  <button
                    key={name}
                    onClick={() =>
                      send(
                        [
                          "They love technology",
                          "They love gardening",
                          "They love cooking",
                          "They love painting",
                          "They love hiking",
                          "They love home decor",
                        ][i],
                        true,
                      )
                    }
                  >
                    <Photo
                      item={
                        catalog[
                          "synthetic:design-" +
                            [0, 2, 1, 5, 6, 10][i] +
                            "-" +
                            [2, 3, 2, 0, 1, 0][i]
                        ]
                      }
                    />
                    {name}
                  </button>
                ))}
              </div>
              <div className="line">
                <h2>Gift picks under $30</h2>
                <small>Illustrative photos · Demo prices</small>
              </div>
              <div className="products">
                {featured.map((p) => (
                  <button
                    key={p.id}
                    onClick={() =>
                      send(
                        "They love " + p.tag.toLowerCase() + ", under $30",
                        true,
                      )
                    }
                  >
                    <Photo item={p} />
                    <b>{p.title}</b>
                    {money(p.price)}
                    <small>Find similar gifts →</small>
                  </button>
                ))}
              </div>
              <Events events={events} start={start} open={() => navigate(2)} />
              <h2>Shop for someone</h2>
              {profiles}
            </>
          )}
          {page === 1 && (
            <section className={list ? "" : "narrow"}>
              <div className="line">
                <h1>
                  {run
                    ? list
                      ? "Your top picks"
                      : title
                        ? "Gifts for " + title
                        : "Explore gifts"
                    : "Gift Assistant"}
                </h1>
                {session && (
                  <button
                    onClick={() => {
                      bind("");
                      navigate(1);
                    }}
                  >
                    Start over
                  </button>
                )}
              </div>
              {!run && (
                <>
                  {!session?.history.length && (
                    <>
                      <div className="welcome">
                        <Sparkles />
                        <h2>Who’s on your mind?</h2>
                        <p>
                          Share their interests, the occasion or a budget. A few
                          words are enough.
                        </p>
                      </div>
                      {profiles}
                      <button onClick={() => start()}>
                        {session && !active
                          ? "Restart without saving"
                          : "Shop without saving"}
                      </button>
                      <div className="suggestions">
                        {prompts.map((x) => (
                          <button key={x} onClick={() => send(x)}>
                            {x}
                            <ChevronRight />
                          </button>
                        ))}
                      </div>
                    </>
                  )}
                  {session?.history.map((m, i) => (
                    <p className={"bubble " + m.role} key={i}>
                      {m.text}
                    </p>
                  ))}
                  {session?.matches?.map((p) => (
                    <button key={p.id} onClick={() => start(p.id)}>
                      Choose {p.name} · {p.relationship}
                    </button>
                  ))}
                  {!!session?.matches?.length && (
                    <button onClick={() => start()}>
                      Continue without saving
                    </button>
                  )}
                  <div className="chips">
                    {chips.map((x, i) => (
                      <button
                        key={i}
                        onClick={() => edit(String(x))}
                        aria-label={"Correct " + x}
                      >
                        {x} ✎
                      </button>
                    ))}
                  </div>
                  <Composer send={send} value={text} set={setText} />
                  <button className="primary full" onClick={() => rec("init")}>
                    {session ? "Show gift ideas" : "Browse all gifts"}{" "}
                    <ArrowRight />
                  </button>
                  {active && (
                    <button onClick={() => change("/capture", "POST")}>
                      Save preference suggestions
                    </button>
                  )}
                </>
              )}
              {run && !list && (
                <>
                  <div className="line">
                    <span aria-live="polite">
                      {run.history.length
                        ? run.history.length +
                          " reviewed · Adapting to your feedback"
                        : "Swipe or choose below"}
                    </span>
                    <button onClick={() => showLiked(!liked)}>
                      <Heart />
                      Liked ({likes.length})
                    </button>
                  </div>
                  {liked && (
                    <div className="panel">
                      {likes.length
                        ? likes.map((x) => (
                            <p key={x.product_id}>
                              {catalog[x.product_id]?.title} ·{" "}
                              {x.action === "like" ? "Liked" : "Super-liked"}
                            </p>
                          ))
                        : "No likes yet."}
                    </div>
                  )}
                  {run.status.recommended && item && (
                    <p className="resume">
                      Ready to review your picks. Keep swiping if you’d like.
                    </p>
                  )}
                  {item ? (
                    <Swipe
                      key={item.id}
                      item={item}
                      busy={busy}
                      reason={
                        (r?.possible_categories?.includes(item.tag)
                          ? "Matches your interest in " + item.tag.toLowerCase()
                          : run.memory[item.tag] > 0
                            ? "Inspired by saved interests"
                            : "Explore a " + item.tag.toLowerCase() + " idea") +
                        (c?.maximum != null ? " within your budget." : ".")
                      }
                      act={(action, why) =>
                        rec("swipe", {
                          action,
                          product_id: item.id,
                          reason: action === "pass" && why ? why : null,
                        })
                      }
                    />
                  ) : (
                    <div className="empty">
                      {run.empty?.code === "infeasible"
                        ? "No gifts meet these requirements. Try changing the budget or exclusions."
                        : "You’ve seen every available option."}
                    </div>
                  )}
                  <div className="line">
                    <button onClick={() => edit()}>Edit request</button>
                    <button
                      className={run.status.recommended ? "primary" : ""}
                      onClick={() =>
                        rec("finish", {
                          options: { method: "mmr", diversity: 0.1 },
                        })
                      }
                    >
                      Review picks <ArrowRight />
                    </button>
                  </div>
                </>
              )}
              {list && run && (
                <>
                  <p>
                    {list.length < 3
                      ? "Only " + list.length + " eligible options remain."
                      : "Three different ways to make their day."}
                  </p>
                  <div className="finals">
                    {list.map((p, i) => (
                      <article className="panel" key={p.id}>
                        <Photo item={catalog[p.id]} />
                        <small>
                          Option {i + 1} ·{" "}
                          {p.price === Math.min(...list.map((x) => x.price)) &&
                          list.length > 1
                            ? "Lowest price"
                            : catalog[p.id].tag}
                        </small>
                        <h2>{p.title}</h2>
                        <b>{money(p.price)}</b>
                        <small>
                          {catalog[p.id].tag} · {catalog[p.id].days}-day
                          simulated delivery
                        </small>
                        <p>
                          {likes.some(
                            (x) =>
                              x.product_id === p.id &&
                              x.action === "super_like",
                          )
                            ? "You super-liked this. "
                            : likes.some((x) => x.product_id === p.id)
                              ? "One of your likes. "
                              : title
                                ? "A new idea for " + title + ". "
                                : "A fresh option. "}
                          {p.explanation
                            .match(/Inferred match[^.]+\./)?.[0]
                            .replace(
                              "Inferred match to explicit interest in",
                              "Matches their interest in",
                            ) || "Fits your current filters."}
                        </p>
                        <button
                          className="primary full"
                          onClick={() => rec("select", { product_id: p.id })}
                        >
                          {run.selected === p.id ? (
                            <>
                              <Check />
                              Selected
                            </>
                          ) : (
                            "Select gift"
                          )}
                        </button>
                        {active && (
                          <SaveIdea
                            run={run}
                            token={token.current}
                            id={p.id}
                            refresh={load}
                          />
                        )}
                      </article>
                    ))}
                  </div>
                  {choice && (
                    <div className="panel">
                      <h2>You chose {choice.title}</h2>
                      {session && (
                        <Checkout
                          key={run.run_id + choice.id}
                          run={run}
                          token={token.current}
                          session={session}
                          name={title || "Your recipient"}
                          refresh={load}
                        />
                      )}
                      {active ? (
                        <button
                          className="primary"
                          onClick={() =>
                            work(async () => {
                              await request(
                                mem + "/capture",
                                "POST",
                                { run_id: run.run_id, revision: run.revision },
                                token.current,
                              );
                              setRun(undefined);
                              await load();
                              navigate(3);
                              tell(
                                "Gift idea saved. Review suggested interests in Recipients.",
                              );
                            })
                          }
                        >
                          Save idea &amp; suggestions for {active.name}
                        </button>
                      ) : (
                        <p>
                          Kept in this session. Start with a saved recipient to
                          keep gift history.
                        </p>
                      )}
                    </div>
                  )}
                  <div className="chips">
                    {run.remaining > 0 && (
                      <button onClick={() => rec("continue")}>
                        Keep exploring
                      </button>
                    )}
                    <button onClick={() => edit()}>Refine request</button>
                    {list.length > 0 && (
                      <details className="full">
                        <summary>Help me decide</summary>
                        <Opinions
                          key={run.run_id}
                          run={run}
                          token={token.current}
                        />
                      </details>
                    )}
                  </div>
                </>
              )}
              {run && (
                <small>
                  Illustrative images · Prices and delivery are simulated
                </small>
              )}
            </section>
          )}
          {page === 2 && (
            <section className="narrow">
              <h1>Recipients</h1>
              <People
                key={generation + id}
                {...{ people, account, events, id, choose, change, start }}
              />
            </section>
          )}
          {page === 3 && (
            <section className="narrow">
              <h1>My Gifts</h1>
              {(token.current || account.settings) && (
                <details>
                  <summary>My invitations</summary>
                  <Opinions token={token.current} />
                </details>
              )}
              {choice && (
                <button onClick={() => navigate(1)}>
                  Current selection · {choice.title}
                </button>
              )}
              {!people.length ? (
                <div className="panel">
                  <h2>Keep your ideas together</h2>
                  <p>
                    Start with a saved recipient to remember what you chose and
                    what you gave.
                  </p>
                  <button className="primary" onClick={newProfile}>
                    Manage recipients
                  </button>
                </div>
              ) : (
                people.map((p) => (
                  <article className="panel" key={p.id + generation}>
                    <History person={p} change={change} />
                  </article>
                ))
              )}
            </section>
          )}
        </fieldset>
        <footer>
          Ribbon · Independent portfolio project by Eloy Bonniol. No Walmart
          affiliation. Fictional products only.
        </footer>
      </div>
    </div>
  );
}
