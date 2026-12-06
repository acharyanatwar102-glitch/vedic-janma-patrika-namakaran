import { useMemo, useState } from "react";
import { Loader2 } from "lucide-react";
import { api } from "../api";
import { CITIES } from "../cities";

const today = () => new Date().toISOString().slice(0, 10);
const hm = (s?: string | null) => (s ? s.slice(11, 16) : "—");
const rng = (x: any) => (x ? `${hm(x.start)} – ${hm(x.end)}` : "—");

export default function Panchang() {
  const [date, setDate] = useState(today()); const [time, setTime] = useState("06:00");
  const [city, setCity] = useState("Delhi, Delhi, India"); const [trad, setTrad] = useState("north");
  const [r, setR] = useState<any>(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const place = useMemo(() => CITIES.find((c) => c.label === city), [city]);

  async function go() {
    if (!place) { setErr("Please choose a city from the list."); return; }
    setBusy(true); setErr("");
    try {
      const q = new URLSearchParams({ date, time, latitude: String(place.latitude), longitude: String(place.longitude), timezone: place.timezone ?? "", tradition: trad });
      setR(await api(`/api/panchang/calculate?${q}`));
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }
  const p = r?.panchang;
  const Row = ({ k, v }: { k: string; v: React.ReactNode }) => <tr className="border-b border-gold/30"><th className="text-left py-2 pr-3 text-maroon w-2/5">{k}</th><td className="py-2">{v}</td></tr>;
  return (
    <div className="max-w-3xl mx-auto space-y-4">
      <div><p className="deva text-maroon text-lg">पञ्चाङ्ग</p><h1 className="font-cinzel text-2xl text-maroon">Daily Panchang</h1></div>
      <div className="card p-4 grid sm:grid-cols-4 gap-3">
        <div><label className="label" htmlFor="pd">Date</label><input id="pd" type="date" className="input" value={date} onChange={(e) => setDate(e.target.value)} /></div>
        <div><label className="label" htmlFor="pt">Time</label><input id="pt" type="time" className="input" value={time} onChange={(e) => setTime(e.target.value)} /></div>
        <div className="sm:col-span-2"><label className="label" htmlFor="pc">City</label><input id="pc" list="cities" className="input" value={city} onChange={(e) => setCity(e.target.value)} />
          <datalist id="cities">{CITIES.map((c) => <option key={c.label} value={c.label} />)}</datalist></div>
        <div><label className="label" htmlFor="pr">Tradition</label><select id="pr" className="input" value={trad} onChange={(e) => setTrad(e.target.value)}><option value="north">North (Purnimanta)</option><option value="south">South (Amanta)</option><option value="west">West (Amanta)</option><option value="east">East (Amanta)</option></select></div>
        <div className="sm:col-span-3 flex items-end"><button className="btn w-full sm:w-auto" onClick={go} disabled={busy}>{busy ? <><Loader2 className="animate-spin" size={16} /> Calculating…</> : "Show Panchang"}</button></div>
      </div>
      {err && <p role="alert" className="text-red-700">{err}</p>}
      {p && <div className="card p-4 overflow-x-auto"><table className="w-full text-sm"><tbody>
        <Row k="Vara (weekday)" v={<><span className="deva">{p.vara.sa}</span> ({p.vara.en}){p.vara.before_sunrise && " – before sunrise: previous Vedic day"}</>} />
        <Row k="Tithi" v={<><span className="deva">{p.tithi.paksha_sa} {p.tithi.sa}</span> ({p.tithi.paksha_en} {p.tithi.en}) until {hm(p.tithi.end)}</>} />
        <Row k="Nakshatra" v={<><span className="deva">{p.nakshatra.sa}</span> ({p.nakshatra.en}) pada {p.nakshatra.pada} until {hm(p.nakshatra.end)}</>} />
        <Row k="Yoga" v={<><span className="deva">{p.yoga.sa}</span> ({p.yoga.en}) until {hm(p.yoga.end)}</>} />
        <Row k="Karana" v={<><span className="deva">{p.karana.sa}</span> ({p.karana.en}) until {hm(p.karana.end)}</>} />
        <Row k="Sunrise / Sunset" v={`${hm(p.sunrise)} / ${hm(p.sunset)}`} />
        <Row k="Moonrise / Moonset" v={`${hm(p.moonrise)} / ${hm(p.moonset)}`} />
        {p.periods && <><Row k="Rahu Kalam" v={rng(p.periods.rahu_kalam)} /><Row k="Yamaganda" v={rng(p.periods.yamaganda)} /><Row k="Gulika Kalam" v={rng(p.periods.gulika_kalam)} /><Row k="Abhijit Muhurta" v={rng(p.periods.abhijit)} /></>}
        <Row k="Lunar month" v={<><span className="deva">{p.lunar_month.sa}</span> ({p.lunar_month.adhika ? "Adhika " : ""}{p.lunar_month.en}, {p.lunar_month.convention})</>} />
        <Row k="Ayanamsa" v={`${r.ayanamsa.name}: ${r.ayanamsa.value_deg.toFixed(4)}°`} />
      </tbody></table><p className="text-xs text-stone-600 mt-3">Times are local to the chosen city. Tithi, Nakshatra, Yoga and Karana are those prevailing at the time entered; “until” shows when each ends.</p></div>}
      {r?.choghadiya && <div className="card p-4 overflow-x-auto"><h2 className="font-cinzel text-maroon mb-2">Choghadiya</h2>
        <div className="grid sm:grid-cols-2 gap-4 min-w-[300px]">{["day", "night"].map((part) => (
          <table key={part} className="w-full text-sm"><thead><tr className="text-left text-maroon"><th colSpan={2} className="capitalize">{part}</th></tr></thead><tbody>
            {r.choghadiya.filter((c: any) => c.period === part).map((c: any) => (
              <tr key={part + c.index} className="border-t border-gold/30"><td className="py-1">{hm(c.start)} – {hm(c.end)}</td><td className={c.good ? "text-green-800" : "text-red-800"}><span className="deva">{c.name_sa}</span> {c.name} {c.good ? "(good)" : "(avoid)"}</td></tr>))}</tbody></table>))}</div>
        <p className="text-xs text-stone-600 mt-2">Traditional guide for choosing times; good: Amrit, Shubh, Labh, Char; usually avoided: Udveg, Kaal, Rog.</p></div>}
      {r?.hora_table && <div className="card p-4 overflow-x-auto"><h2 className="font-cinzel text-maroon mb-2">Hora (planetary hours)</h2>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-1 text-xs min-w-[300px]">{r.hora_table.map((h: any) => (
          <div key={h.number} className="rounded border border-gold/50 bg-white/70 px-2 py-1"><b>{h.lord}</b> <span className="deva">{h.lord_sa}</span><br />{hm(h.start)} – {hm(h.end)} {h.is_day ? "☀" : "☾"}</div>))}</div></div>}
    </div>
  );
}
