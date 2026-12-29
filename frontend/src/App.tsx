import { useEffect, useMemo, useRef, useState, type CSSProperties, type ChangeEvent } from "react";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || (import.meta.env.DEV ? "" : "https://verity-lens.onrender.com");
const REGIONS = ["All", "India", "International"];
const GENRES = ["All", "Politics", "Tech", "Marketing", "Business", "Stocks", "Research", "Science", "General"] as const;
const LANGS = ["All", "English", "Tamil", "Malayalam", "Hindi"];
// Each genre gets its own glow colour around the cards and in the background.
const COLORS = {
  All: "#8da9c9", Politics: "#e6a15a", Tech: "#68a9d8", Marketing: "#c58bb5", Business: "#70b89b",
  Stocks: "#a8b879", Research: "#9b91c9", Science: "#68b8b2", General: "#b58e83",
};
const TZ = "Asia/Kolkata";

type Region = "All" | "India" | "International";
type Genre = typeof GENRES[number];
type Language = "All" | "English" | "Tamil" | "Malayalam" | "Hindi";
type FilterKey = "region" | "genre" | "lang";
type NewsItem = { title: string; link: string; source: string; region: Exclude<Region, "All">; genre: Exclude<Genre, "All">; subgenre?: string; lang: Exclude<Language, "All">; ts: number; summary: string; entity: string };
type NewsResponse = { items: NewsItem[]; failed: string[]; fetched_at: number; source_count?: number };
type Filters = { region: Region; genre: Genre; lang: Language; subgenre: string };
type Counts = Record<string, number>;

const PAGE = 60;

const dayKey = (ts: number) => (ts ? new Date(ts * 1000).toLocaleDateString("en-CA", { timeZone: TZ }) : "undated");
const timeOf = (ts: number) => (ts ? new Date(ts * 1000).toLocaleTimeString("en-IN", { timeZone: TZ, hour: "2-digit", minute: "2-digit" }) : "");

function dayLabel(key: string): string {
  if (key === "undated") return "Undated";
  const now = Date.now() / 1000;
  if (key === dayKey(now)) return "Today";
  if (key === dayKey(now - 86400)) return "Yesterday";
  return new Date(key + "T00:00:00").toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "short", year: "numeric" });
}

type DropdownProps = {
  label: string;
  value: string;
  options: readonly string[];
  counts?: Counts;
  colors?: Record<string, string>;
  onChange: (value: string) => void;
};

function Dropdown({ label, value, options, counts, colors, onChange }: DropdownProps) {
  const [open, setOpen] = useState<boolean>(false);
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const away = (e: MouseEvent) => { if (e.target instanceof Node && !ref.current?.contains(e.target)) setOpen(false); };
    const esc = (e: KeyboardEvent) => { if (e.key === "Escape") setOpen(false); };
    document.addEventListener("mousedown", away);
    document.addEventListener("keydown", esc);
    return () => { document.removeEventListener("mousedown", away); document.removeEventListener("keydown", esc); };
  }, []);
  return (
    <div className="dd" ref={ref}>
      <span className="dd-label">{label}</span>
      <button type="button" className="dd-btn" aria-haspopup="listbox" aria-expanded={open} onClick={() => setOpen(!open)}>
        <span className="dd-val">
          {colors && <i className="dot" style={{ background: colors[value] }} />}
          {value === "All" ? `All ${label.toLowerCase()}` : value}
        </span>
        <span className={open ? "caret up" : "caret"} aria-hidden="true" />
      </button>
      {open && (
        <ul className="dd-list" role="listbox" aria-label={label}>
          {options.map((o) => (
            <li key={o}>
              <button type="button" role="option" aria-selected={o === value}
                className={o === value ? "dd-opt sel" : "dd-opt"}
                onClick={() => { onChange(o); setOpen(false); }}>
                <span className="dd-val">
                  {colors && <i className="dot" style={{ background: colors[o] }} />}
                  {o === "All" ? `All ${label.toLowerCase()}` : o}
                </span>
                <span className="cnt">{counts?.[o] ?? 0}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default function App(): JSX.Element {
  const [data, setData] = useState<NewsResponse>({ items: [], failed: [], fetched_at: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [f, setF] = useState<Filters>({ region: "All", genre: "All", lang: "All", subgenre: "All" });
  const [q, setQ] = useState("");
  const [limit, setLimit] = useState(PAGE);

  async function load(refresh = false): Promise<void> {
    setLoading(true);
    setError("");
    try {
      const r = await fetch(
         `${API_URL}/api/news${refresh ? "?refresh=true" : ""}`
      );
      if (!r.ok) throw new Error(`Request failed with status ${r.status}`);
      setData((await r.json()) as NewsResponse);
    } catch {
      setError("Can't reach the API. Start the backend on port 8000, then press Refresh.");
    }
    setLoading(false);
  }
  useEffect(() => { load(); }, []);
  useEffect(() => { setLimit(PAGE); }, [f, q]);

  const set = (k: FilterKey) => (v: string) => setF((p) => ({ ...p, [k]: v, ...(k === "genre" ? { subgenre: "All" } : {}) } as Filters));
  const setSubgenre = (v: string) => setF((p) => ({ ...p, subgenre: v }));
  const match = (i: NewsItem, skip?: FilterKey) =>
    (["region", "genre", "lang"] as const).every((k) => k === skip || f[k] === "All" || i[k] === f[k]) &&
    (f.subgenre === "All" || (i.subgenre || "Other") === f.subgenre);

  // Counts shown beside each option respect the other two filters.
  const counts = useMemo(() => {
    const c: Record<FilterKey, Counts> = { region: {}, genre: {}, lang: {} };
    ( ["region", "genre", "lang"] as const).forEach((k) => {
      data.items.forEach((i) => {
        if (match(i, k)) { c[k][i[k]] = (c[k][i[k]] || 0) + 1; c[k].All = (c[k].All || 0) + 1; }
      });
    });
    return c;
  }, [data, f]);

  const subgenres = useMemo(() => {
    if (f.genre === "Politics") return ["All", "Indian", "International"];
    if (f.genre === "Research") return ["All", "Computer", "Mechanical", "Electronics", "Civil"];
    if (f.genre === "Tech") return ["All", "Technology"];
    if (f.genre === "Science") return ["All", "Science & Environment"];
    if (f.genre === "All") return ["All", "Indian", "International", "Computer", "Mechanical", "Electronics", "Civil", "Technology", "Science & Environment"];
    return ["All"];
  }, [f.genre]);

  const view = useMemo(() => {
    const needle = q.trim().toLowerCase();
    const list = data.items.filter((i) => match(i) && (!needle || `${i.title} ${i.entity} ${i.source}`.toLowerCase().includes(needle)));
    const by: Record<string, NewsItem[]> = {};
    list.slice(0, limit).forEach((i) => { (by[dayKey(i.ts)] ||= []).push(i); });
    const keys = Object.keys(by).sort().reverse();
    if (keys.includes("undated")) keys.push(keys.splice(keys.indexOf("undated"), 1)[0]);
    return { keys, by, total: list.length };
  }, [data, f, q, limit]);

  const shown = view.keys.reduce((n, k) => n + view.by[k].length, 0);

  return (
    <div className="app" style={{ "--accent": COLORS[f.genre] } as CSSProperties}>
      <div className="blob b1" /><div className="blob b2" />
      <main>
        <header>
          <div>
            <span className="eyebrow">NEWS · RESEARCH · TECHNOLOGY</span>
            <h1>Verity Lens</h1>
            <p className="sub">Research discoveries, engineering breakthroughs and trusted news — all in one lens.</p>
          </div>
          <button type="button" className="refresh" onClick={() => load(true)} disabled={loading}>
            {loading ? "Loading…" : "Refresh"}
          </button>
        </header>

        <div className="bar">
          <Dropdown label="Region" value={f.region} options={REGIONS} counts={counts.region} onChange={set("region")} />
          <Dropdown label="Category" value={f.genre} options={GENRES} counts={counts.genre} colors={COLORS} onChange={set("genre")} />
          <Dropdown label="Subcategory" value={f.subgenre} options={subgenres} onChange={setSubgenre} />
          <Dropdown label="Language" value={f.lang} options={LANGS} counts={counts.lang} onChange={set("lang")} />
          <label className="find">
            <span className="dd-label">Search</span>
            <input value={q} onChange={(e: ChangeEvent<HTMLInputElement>) => setQ(e.target.value)} placeholder="Company, state or keyword" />
          </label>
        </div>

        <p className="status" role="status">
          {error || `${view.total} stories · ${data.source_count ?? "Multiple"} sources`}
          {data.failed.length > 0 && ` – ${data.failed.length} sources unavailable (${data.failed.join(", ")})`}
        </p>

        {loading && !data.items.length && (
          <div className="grid">{Array.from({ length: 6 }, (_, n) => <div key={n} className="sk" />)}</div>
        )}
        {!loading && !error && view.total === 0 && (
          <p className="empty">No stories match. Set a filter back to All or clear the search.</p>
        )}

        {view.keys.map((k) => (
          <section key={k}>
            <h2>{dayLabel(k)} <small>{view.by[k].length}</small></h2>
            <div className="grid">
              {view.by[k].map((i, n) => (
                <a key={i.link} className="card" href={i.link} target="_blank" rel="noopener noreferrer"
                  style={{ "--g": COLORS[i.genre] || COLORS.All } as CSSProperties}>
                  <span className="entity">{i.entity}</span>
                  <span className="title">{i.title}</span>
                  {i.summary && <span className="sum">{i.summary}</span>}
                  <span className="foot">
                    <span>{i.source}</span>
                    {i.ts > 0 && <span>{timeOf(i.ts)} IST</span>}
                    <span className="tag">{i.genre}</span>
                    {i.subgenre && <span className="tag">{i.subgenre}</span>}
                    <span className="tag">{i.region}</span>
                    {i.lang !== "English" && <span className="tag">{i.lang}</span>}
                  </span>
                </a>
              ))}
            </div>
          </section>
        ))}

        {shown < view.total && (
          <button type="button" className="refresh more" onClick={() => setLimit(limit + PAGE)}>
            Show {Math.min(PAGE, view.total - shown)} more
          </button>
        )}
      </main>
    </div>
  );
}
