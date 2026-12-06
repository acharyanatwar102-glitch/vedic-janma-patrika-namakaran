import { useMemo, useState } from "react";
import { Loader2 } from "lucide-react";
import { api } from "../api";
import { CITIES } from "../cities";

export default function TimeHelper() {
  const [date, setDate] = useState(""); const [start, setStart] = useState("05:00"); const [end, setEnd] = useState("07:00");
  const [city, setCity] = useState("Delhi, Delhi, India"); const [r, setR] = useState<any>(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const place = useMemo(() => CITIES.find((c) => c.label === city), [city]);
  async function go() {
    if (!date) { setErr("Please choose the date of birth."); return; }
    if (!place) { setErr("Please choose a city from the list."); return; }
    setBusy(true); setErr("");
    try { const q = new URLSearchParams({ date, start, end, latitude: String(place.latitude), longitude: String(place.longitude), timezone: place.timezone ?? "", step: "2" }); setR(await api(`/api/time-range?${q}`)); }
    catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }
  return (
    <div className="max-w-3xl mx-auto space-y-4">
      <div><p className="deva text-maroon text-lg">जन्म समय सहायक</p><h1 className="font-cinzel text-2xl text-maroon">Birth time helper</h1>
        <p className="text-sm text-stone-600 mt-1">Not sure of the exact birth time? Enter the earliest and latest possible time. We show which Lagna, Moon pada and Janma Akshara are possible in that window.</p></div>
      <div className="card p-4 grid sm:grid-cols-4 gap-3">
        <div><label className="label" htmlFor="td">Date of birth</label><input id="td" type="date" className="input" value={date} onChange={(e) => setDate(e.target.value)} /></div>
        <div><label className="label" htmlFor="ts">Earliest time</label><input id="ts" type="time" className="input" value={start} onChange={(e) => setStart(e.target.value)} /></div>
        <div><label className="label" htmlFor="te">Latest time</label><input id="te" type="time" className="input" value={end} onChange={(e) => setEnd(e.target.value)} /></div>
        <div><label className="label" htmlFor="tc">City</label><input id="tc" list="tcities" className="input" value={city} onChange={(e) => setCity(e.target.value)} /><datalist id="tcities">{CITIES.map((c) => <option key={c.label} value={c.label} />)}</datalist></div>
        <button className="btn sm:col-span-4 w-full sm:w-fit" onClick={go} disabled={busy}>{busy ? <><Loader2 className="animate-spin" size={16} /> Checking…</> : "Check possibilities"}</button>
      </div>
      {err && <p role="alert" className="text-red-700">{err}</p>}
      {r && <div className="card p-4 space-y-3">
        <p>Possible Janma Akshara in this window: {r.syllables.map((s: string) => <span key={s} className="deva text-xl text-maroon mr-2">{s}</span>)}</p>
        <p className="text-sm">Possible Lagnas: {r.lagnas.join(", ")}. Time zone: {r.timezone}.</p>
        <div className="overflow-x-auto"><table className="w-full text-sm min-w-[480px]"><thead><tr className="text-left text-maroon"><th>From</th><th>To</th><th>Lagna</th><th>Nakshatra · Pada</th><th>Akshara</th></tr></thead><tbody>{r.segments.map((s: any, i: number) => (
          <tr key={i} className="border-t border-gold/40"><td>{s.start}</td><td>{s.end}</td><td><span className="deva">{s.lagna_sa}</span> {s.lagna_en}</td><td>{s.nakshatra_en} · {s.pada}</td><td><span className="deva text-lg">{s.syllable_sa}</span> {s.syllable_en}</td></tr>))}</tbody></table></div>
        {r.syllables.length === 1 ? <p className="text-sm text-green-800">The starting syllable is the same throughout this window, so the name choice is not affected by the uncertainty.</p> : <p className="text-sm text-yellow-800">More than one syllable is possible: confirm the birth time (hospital record) before finalising the name.</p>}
      </div>}
    </div>
  );
}
