import { useMemo, useRef, useState } from "react";
import { Download, Loader2 } from "lucide-react";
import { api } from "../api";
import { CITIES } from "../cities";
import { exportPDF } from "../exporters";

const hm = (s?: string | null) => (s ? s.slice(11, 16) : "—");
const dm = (s?: string | null) => (s ? `${s.slice(8, 10)}/${s.slice(5, 7)} ${s.slice(11, 16)}` : "—");

export default function MonthPanchang() {
  const now = new Date();
  const [ym, setYm] = useState(`${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}`);
  const [city, setCity] = useState("Delhi, Delhi, India"); const [sr, setSr] = useState("standard");
  const [r, setR] = useState<any>(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const print = useRef<HTMLDivElement>(null);
  const place = useMemo(() => CITIES.find((c) => c.label === city), [city]);

  async function go() {
    if (!place) { setErr("Please choose a city from the list."); return; }
    const [y, m] = ym.split("-").map(Number);
    if (!y || !m) { setErr("Please choose a month."); return; }
    setBusy(true); setErr("");
    try {
      const q = new URLSearchParams({ year: String(y), month: String(m), latitude: String(place.latitude), longitude: String(place.longitude), timezone: place.timezone ?? "", sunrise_mode: sr });
      setR(await api(`/api/panchang/month?${q}`));
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }
  const half = r ? Math.ceil(r.days.length / 2) : 0;
  const Table = ({ days }: { days: any[] }) => (
    <table className="w-full text-xs" style={{ borderCollapse: "collapse" }}><thead><tr className="text-left text-maroon"><th>Date</th><th>Day</th><th>Tithi (until)</th><th>Nakshatra (until)</th><th>Yoga</th><th>Rise</th></tr></thead><tbody>
      {days.map((d) => (<tr key={d.date} style={{ borderTop: "1px solid #e7d3a3", background: d.mark ? "#FFF1D6" : undefined }}>
        <td className="py-1">{d.day}</td><td>{d.vara_en.slice(0, 3)}</td>
        <td>{d.tithi.paksha_en[0]} {d.tithi.en}{d.mark ? ` ★${d.mark}` : ""} <span className="text-stone-500">({dm(d.tithi.end)})</span></td>
        <td>{d.nakshatra.en} <span className="text-stone-500">({dm(d.nakshatra.end)})</span></td><td>{d.yoga.en}</td><td>{hm(d.sunrise)}</td></tr>))}</tbody></table>);
  return (
    <div className="space-y-4">
      <div><p className="deva text-maroon text-lg">मासिक पञ्चाङ्ग</p><h1 className="font-cinzel text-2xl text-maroon">Monthly Panchang</h1></div>
      <div className="card p-4 grid sm:grid-cols-4 gap-3">
        <div><label className="label" htmlFor="mm">Month</label><input id="mm" type="month" className="input" value={ym} onChange={(e) => setYm(e.target.value)} /></div>
        <div className="sm:col-span-2"><label className="label" htmlFor="mc">City</label><input id="mc" list="mcities" className="input" value={city} onChange={(e) => setCity(e.target.value)} /><datalist id="mcities">{CITIES.map((c) => <option key={c.label} value={c.label} />)}</datalist></div>
        <div><label className="label" htmlFor="ms">Sunrise</label><select id="ms" className="input" value={sr} onChange={(e) => setSr(e.target.value)}><option value="standard">Standard</option><option value="hindu">Traditional</option></select></div>
        <div className="sm:col-span-4 flex flex-wrap gap-2"><button className="btn w-full sm:w-auto" onClick={go} disabled={busy}>{busy ? <><Loader2 className="animate-spin" size={16} /> Calculating (up to 20 seconds)…</> : "Show month"}</button>
          {r && <button className="btn-alt w-full sm:w-auto" onClick={() => print.current && exportPDF(print.current, `panchang-${ym}.pdf`)}><Download size={16} /> Download PDF</button>}</div>
      </div>
      {err && <p role="alert" className="text-red-700">{err}</p>}
      {r && <>
        <div className="card p-3 overflow-x-auto"><div className="min-w-[560px]"><Table days={r.days} /></div>
          <p className="text-xs text-stone-600 mt-2">Values at local sunrise ({r.timezone}); ★ marks Ekadashi, Purnima, Amavasya by the tithi at sunrise. {r.note}</p></div>
        <div style={{ position: "absolute", left: -10000, top: 0 }} aria-hidden><div ref={print}>
          {[r.days.slice(0, half), r.days.slice(half)].map((days: any[], i: number) => (
            <section key={i} className="a4"><h2>Panchang {r.year}-{String(r.month).padStart(2, "0")} · {city}</h2><Table days={days} />
              <p style={{ fontSize: 10, marginTop: 8 }}>{r.ayanamsa} · times local ({r.timezone}) · Developed by Natwar Acharya. {r.note}</p></section>))}</div></div>
      </>}
    </div>
  );
}
