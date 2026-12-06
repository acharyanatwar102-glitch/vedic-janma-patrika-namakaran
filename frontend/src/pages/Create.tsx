import { useEffect, useRef, useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useNavigate } from "react-router-dom";
import { Check, Loader2, MapPin, X } from "lucide-react";
import { api } from "../api";
import { searchCities } from "../cities";
import type { Place } from "../cities";

const schema = z.object({
  name: z.string().max(80).optional(),
  gender: z.enum(["boy", "girl", "unisex"]),
  date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, "Choose a date"),
  time: z.string().regex(/^\d{2}:\d{2}(:\d{2})?$/, "Enter time (24-hour)"),
  time_exact: z.boolean(),
  place: z.string().max(200).optional(),
  latitude: z.number({ invalid_type_error: "Please choose your birthplace from the list" }).min(-90).max(90),
  longitude: z.number({ invalid_type_error: "Please choose your birthplace from the list" }).min(-180).max(180),
  timezone: z.string().optional(),
  tradition: z.enum(["north", "south", "east", "west"]),
  numerology_system: z.enum(["chaldean", "pythagorean"]),
  ayanamsa: z.enum(["lahiri", "raman", "krishnamurti", "true_chitra", "yukteshwar", "fagan_bradley"]),
  node: z.enum(["mean", "true"]),
  sunrise_mode: z.enum(["standard", "hindu"]),
  save: z.boolean(),
});
type F = z.infer<typeof schema>;
function Recent() {
  const nav = useNavigate();
  let h: any[] = [];
  try { h = JSON.parse(localStorage.getItem("vjp_history") || "[]"); } catch {}
  if (!h.length) return null;
  return (
    <section className="card max-w-2xl mx-auto p-4 mt-4" aria-label="Recent reports">
      <h2 className="font-cinzel text-maroon mb-2">Recent reports on this device</h2>
      <ul className="divide-y divide-gold/30">{h.map((x) => (
        <li key={x.t} className="py-2 flex items-center justify-between gap-2 text-sm"><span>{x.name} · {x.date}{x.place ? ` · ${String(x.place).split(",")[0]}` : ""}</span>
          <button type="button" className="btn-alt !py-1" onClick={() => { sessionStorage.setItem("vjp_result", JSON.stringify(x.r)); nav("/report"); }}>Open</button></li>))}</ul>
      <button type="button" className="text-xs underline mt-2" onClick={() => { localStorage.removeItem("vjp_history"); nav(0); }}>Clear recent reports</button>
    </section>
  );
}
type Hit = { display_name: string; latitude: number; longitude: number; timezone: string | null };

export default function Create() {
  const saved = (() => { try { return JSON.parse(localStorage.getItem("vjp_prefs") || "{}"); } catch { return {}; } })();
  const nav = useNavigate();
  const { register, handleSubmit, setValue, formState: { errors } } = useForm<F>({
    resolver: zodResolver(schema),
    defaultValues: { gender: "unisex", time_exact: true, tradition: "north", numerology_system: "chaldean", save: false, time: "06:00:00", ayanamsa: "lahiri", node: "mean", sunrise_mode: "standard", ...saved } as any,
  });
  const [q, setQ] = useState(""); const [local, setLocal] = useState<Place[]>([]); const [remote, setRemote] = useState<Place[]>([]);
  const [chosen, setChosen] = useState<Place | null>(null); const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false); const [searching, setSearching] = useState(false); const [err, setErr] = useState(""); const [note, setNote] = useState("");
  const seq = useRef(0);
  const [srv, setSrv] = useState<"waking" | "ready" | "offline">("waking");
  useEffect(() => { // pinging /health on page load wakes a sleeping free-tier server before the user submits
    let alive = true; let tries = 0;
    const ping = async () => {
      try { const r: any = await api("/api/health"); if (alive) setSrv(r.astro_engine?.startsWith("ERROR") ? "offline" : "ready"); }
      catch { if (alive) { tries++; setSrv(tries > 4 ? "offline" : "waking"); if (tries <= 4) setTimeout(ping, 12000); } }
    };
    ping(); return () => { alive = false; };
  }, []);

  useEffect(() => {
    if (chosen) return;
    setLocal(searchCities(q)); setRemote([]); setNote("");
    if (q.trim().length < 3) { setSearching(false); return; }
    const id = ++seq.current; setSearching(true);
    const t = setTimeout(async () => {
      try {
        const r = await api<any[]>(`/api/geocode?q=${encodeURIComponent(q)}`);
        if (id === seq.current) { setRemote(r.map((h) => ({ label: h.display_name, latitude: h.latitude, longitude: h.longitude, timezone: h.timezone }))); if (!r.length) setNote("No more places found."); }
      } catch { if (id === seq.current) setNote("Online search is unavailable right now. Pick from the list above or enter coordinates manually below."); }
      finally { if (id === seq.current) setSearching(false); }
    }, 700);
    return () => clearTimeout(t);
  }, [q, chosen]);

  function pick(h: Place) {
    setChosen(h); setOpen(false); setQ("");
    setValue("place", h.label); setValue("latitude", h.latitude, { shouldValidate: true }); setValue("longitude", h.longitude, { shouldValidate: true }); setValue("timezone", h.timezone ?? "");
  }
  function change() { setChosen(null); setQ(""); setOpen(true); }
  const options = [...local, ...remote.filter((r) => !local.some((l) => l.label === r.label))];

  async function onSubmit(v: F) {
    setBusy(true); setErr("");
    try {
      const body = { ...v, timezone: v.timezone || null, name: v.name || null };
      const r = await api("/api/patrika/generate", { method: "POST", body: JSON.stringify(body) });
      sessionStorage.setItem("vjp_result", JSON.stringify(r));
      try { localStorage.setItem("vjp_prefs", JSON.stringify({ ayanamsa: v.ayanamsa, node: v.node, sunrise_mode: v.sunrise_mode, tradition: v.tradition, numerology_system: v.numerology_system })); } catch {}
      try { const h = JSON.parse(localStorage.getItem("vjp_history") || "[]"); h.unshift({ t: Date.now(), name: v.name || "Unnamed", date: v.date, place: v.place || "", r }); localStorage.setItem("vjp_history", JSON.stringify(h.slice(0, 5))); } catch {}
      nav(r.id ? `/report/${r.id}` : "/report");
    } catch (e: any) { setErr(e.message); setBusy(false); }
  }
  const E = ({ k }: { k: keyof F }) => errors[k] ? <p role="alert" className="text-red-700 text-sm">{String(errors[k]?.message)}</p> : null;

  return (
    <>
    <form onSubmit={handleSubmit(onSubmit)} className="card grid gap-4 max-w-2xl mx-auto p-4 sm:p-6" noValidate>
      <div><p className="deva text-maroon text-lg">जन्म विवरण</p><h1 className="font-cinzel text-2xl text-maroon">Birth details</h1></div>
      <div><label className="label" htmlFor="name">Baby’s name (optional)</label><input id="name" className="input" {...register("name")} /></div>
      <div className="grid sm:grid-cols-2 gap-4">
        <div><label className="label" htmlFor="gender">Gender</label><select id="gender" className="input" {...register("gender")}><option value="boy">Boy</option><option value="girl">Girl</option><option value="unisex">Unisex / not specified</option></select></div>
        <div><label className="label" htmlFor="date">Date of birth</label><input id="date" type="date" className="input" {...register("date")} /><E k="date" /></div>
        <div><label className="label" htmlFor="time">Birth time (24-hour, with seconds)</label><input id="time" type="time" step="1" className="input" {...register("time")} /><E k="time" /></div>
        <label className="flex items-center gap-2 sm:mt-6"><input type="checkbox" className="h-5 w-5 accent-[#800000]" {...register("time_exact")} /> Time is exact (untick if approximate)</label>
      </div>
      <fieldset className="border border-gold rounded-md p-3 sm:p-4">
        <legend className="px-1 text-maroon text-sm">Birthplace</legend>
        {chosen ? (
          <div className="flex items-start justify-between gap-3 rounded-md bg-green-50 border border-green-300 p-3">
            <p className="flex gap-2 text-green-900"><Check className="shrink-0 mt-0.5" size={18} /><span><b>{chosen.label}</b><br /><small>Time zone: {chosen.timezone ?? "detected automatically"}</small></span></p>
            <button type="button" className="btn-alt !px-3 !py-1 text-sm" onClick={change}><X size={14} /> Change</button>
          </div>
        ) : (
          <div className="relative">
            <label className="label" htmlFor="place-q">Type your birth city or town</label>
            <div className="relative"><MapPin size={18} className="absolute left-3 top-3 text-stone-400" />
              <input id="place-q" autoComplete="off" className="input !pl-10" placeholder="e.g. Jaipur, Kanpur, London" value={q}
                onChange={(e) => { setQ(e.target.value); setOpen(true); }} onFocus={() => setOpen(true)} aria-expanded={open} aria-controls="place-list" />
              {searching && <Loader2 size={18} className="absolute right-3 top-3 animate-spin text-stone-400" />}</div>
            {open && q.trim().length >= 2 && (
              <ul id="place-list" className="mt-1 max-h-64 overflow-auto rounded-md border bg-white divide-y shadow">
                {options.map((h) => <li key={h.label + h.latitude}><button type="button" className="w-full text-left px-3 py-3 hover:bg-orange-50 focus:bg-orange-50 focus:outline-none" onClick={() => pick(h)}>{h.label}</button></li>)}
                {!options.length && !searching && <li className="px-3 py-3 text-sm text-stone-600">No match yet. Try a nearby bigger city, or use “Enter coordinates manually” below.</li>}
                {searching && <li className="px-3 py-2 text-sm text-stone-500">Searching more places…</li>}
              </ul>)}
            {note && <p className="text-sm text-stone-600 mt-1">{note}</p>}
          </div>)}
        {(errors.latitude || errors.longitude) && <p role="alert" className="text-red-700 text-sm mt-2">Please choose your birthplace from the list (or enter coordinates manually).</p>}
        <details className="mt-3 text-sm">
          <summary className="cursor-pointer text-maroon font-medium">Can’t find your place? Enter coordinates manually (optional)</summary>
          <p className="text-stone-600 my-2">Latitude and longitude tell the app exactly where on Earth the baby was born. In Google Maps, press and hold on the place; the two numbers shown (like <b>26.91, 75.79</b>) are latitude, longitude. India has positive numbers for both.</p>
          <div className="grid sm:grid-cols-3 gap-3">
            <div><label className="label" htmlFor="lat">Latitude (north–south)</label><input id="lat" className="input" inputMode="decimal" placeholder="26.91" {...register("latitude", { valueAsNumber: true })} /></div>
            <div><label className="label" htmlFor="lon">Longitude (east–west)</label><input id="lon" className="input" inputMode="decimal" placeholder="75.79" {...register("longitude", { valueAsNumber: true })} /></div>
            <div><label className="label" htmlFor="tz">Time zone (leave blank if unsure)</label><input id="tz" className="input" placeholder="Asia/Kolkata" {...register("timezone")} /></div>
          </div>
        </details>
        <input type="hidden" {...register("place")} />
      </fieldset>
      <div className="grid sm:grid-cols-2 gap-4">
        <div><label className="label" htmlFor="trad">Regional tradition</label><select id="trad" className="input" {...register("tradition")}>
          <option value="north">North Indian (Purnimanta, North chart)</option><option value="south">South Indian (Amanta, South chart)</option>
          <option value="west">West Indian (Amanta, North chart)</option><option value="east">East Indian (Amanta; chart falls back to North)</option></select></div>
        <div><label className="label" htmlFor="num">Numerology system</label><select id="num" className="input" {...register("numerology_system")}><option value="chaldean">Chaldean</option><option value="pythagorean">Pythagorean</option></select></div>
      </div>
      <details className="rounded-md border border-gold/70 p-3 text-sm">
        <summary className="cursor-pointer text-maroon font-medium">Advanced calculation options (optional)</summary>
        <div className="grid sm:grid-cols-3 gap-3 mt-3">
          <div><label className="label" htmlFor="ayan">Ayanamsa</label><select id="ayan" className="input" {...register("ayanamsa")}>
            <option value="lahiri">Lahiri (Chitra Paksha) – default</option><option value="raman">B. V. Raman</option><option value="krishnamurti">Krishnamurti (KP)</option>
            <option value="true_chitra">True Chitra Paksha</option><option value="yukteshwar">Sri Yukteshwar</option><option value="fagan_bradley">Fagan/Bradley</option></select></div>
          <div><label className="label" htmlFor="node">Rahu / Ketu</label><select id="node" className="input" {...register("node")}><option value="mean">Mean node (most panchangs)</option><option value="true">True node</option></select></div>
          <div><label className="label" htmlFor="sr">Sunrise definition</label><select id="sr" className="input" {...register("sunrise_mode")}><option value="standard">Upper limb + refraction (standard)</option><option value="hindu">Disc centre, no refraction (traditional)</option></select></div>
        </div>
        <p className="text-stone-600 mt-2">Leave these as they are unless you are matching another panchang or software. Different choices can shift boundaries by a few minutes.</p>
      </details>
      <label className="flex items-start gap-2"><input type="checkbox" className="h-5 w-5 mt-0.5 shrink-0 accent-[#800000]" {...register("save")} /> Save a link to this report (stores calculated data; you get a delete key)</label>
      {err && <p role="alert" className="text-red-700">{err}</p>}
      <p role="status" className={`text-sm rounded-md px-3 py-2 ${srv === "ready" ? "bg-green-50 text-green-800" : srv === "waking" ? "bg-yellow-50 text-yellow-800" : "bg-red-50 text-red-800"}`}>
        {srv === "ready" ? "● Server ready" : srv === "waking" ? "◌ Waking up the server (free tier, up to a minute)…" : "● Server not reachable. Generating may fail; please try again later."}</p>
      <button className="btn w-full sm:w-fit" disabled={busy}>{busy ? <><Loader2 className="animate-spin" size={16} /> Calculating the heavens…</> : "Generate Janma Patrika"}</button>
    </form>
    <Recent />
    </>
  );
}
