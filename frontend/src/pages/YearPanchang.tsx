import { useMemo, useRef, useState } from "react";
import { Download, FileSpreadsheet, Loader2, Printer } from "lucide-react";
import { api } from "../api";
import { CITIES } from "../cities";
import { downloadText, exportPDF } from "../exporters";

const hm = (s?: string | null) => (s ? s.slice(11, 16) : "—");
const dm = (s?: string | null) => (s ? `${s.slice(8, 10)}/${s.slice(5, 7)} ${s.slice(11, 16)}` : "—");
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
type Lg = "en" | "sa" | "both";
const rowBg = (d: any) => (d.mark === "Purnima" ? "#FFF6D6" : d.mark === "Amavasya" ? "#E8E8F5" : d.mark === "Ekadashi" ? "#E6F4EA" : undefined);

export default function YearPanchang() {
  const [year, setYear] = useState(String(new Date().getFullYear())); const [city, setCity] = useState("Delhi, Delhi, India");
  const [ay, setAy] = useState("lahiri"); const [sr, setSr] = useState("standard"); const [lg, setLg] = useState<Lg>("both");
  const [r, setR] = useState<any>(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const [tab, setTab] = useState<"fest" | "cal" | "sank">("fest"); const [mon, setMon] = useState(new Date().getMonth() + 1);
  const [kind, setKind] = useState("all"); const [q, setQ] = useState("");
  const print = useRef<HTMLDivElement>(null);
  const place = useMemo(() => CITIES.find((c) => c.label === city), [city]);
  const nm = (sa: string, en: string) => (lg === "en" ? <>{en}</> : lg === "sa" ? <span className="deva">{sa}</span> : <><span className="deva">{sa}</span> <small className="text-stone-500">({en})</small></>);

  async function go() {
    const y = Number(year);
    if (!place) { setErr("Please choose a city from the list."); return; }
    if (!(y >= 1583 && y <= 2100)) { setErr("Please enter a year between 1583 and 2100."); return; }
    setBusy(true); setErr("");
    try {
      const p = new URLSearchParams({ year: String(y), latitude: String(place.latitude), longitude: String(place.longitude), timezone: place.timezone ?? "", ayanamsa: ay, sunrise_mode: sr });
      setR(await api(`/api/panchang/year?${p}`));
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }
  const festivals = useMemo(() => (r?.festivals || []).filter((f: any) => (kind === "all" || f.kind === kind) && (!q || (f.name_en + f.name_sa).toLowerCase().includes(q.toLowerCase()))), [r, kind, q]);
  const monthDays = useMemo(() => (r?.days || []).filter((d: any) => d.month === mon), [r, mon]);
  const wk = (d: any) => d.vara_en.slice(0, 3);

  const csvDays = () => downloadText(`panchang-${r.year}.csv`, "date,weekday,tithi,paksha,tithi_end,nakshatra,nakshatra_end,yoga,karana,amanta_month,purnimanta_month,adhika,sunrise,sunset,festivals\n" +
    r.days.map((d: any) => [d.date, d.vara_en, d.tithi.en, d.tithi.paksha_en, d.tithi.end ?? "", d.nakshatra.en, d.nakshatra.end ?? "", d.yoga.en, d.karana.en, d.amanta.en, d.purnimanta.en, d.adhika, d.sunrise ?? "", d.sunset ?? "", `"${d.festivals.join("; ")}"`].join(",")).join("\n"));
  const csvFest = () => downloadText(`festivals-${r.year}.csv`, "date,weekday,name,kind,tithi_start,tithi_end,also_observed\n" +
    r.festivals.map((f: any) => [f.date, f.weekday_en, `"${f.name_en}"`, f.kind, f.tithi_start ?? "", f.tithi_end ?? "", f.also ?? ""].join(",")).join("\n"));

  const festPages = useMemo(() => { const list = (r?.festivals || []).filter((f: any) => f.kind !== "observance"); const out: any[][] = []; for (let i = 0; i < list.length; i += 40) out.push(list.slice(i, i + 40)); return out; }, [r]);

  return (
    <div className="space-y-4">
      <div><p className="deva text-maroon text-lg">वार्षिक पञ्चाङ्ग</p><h1 className="font-cinzel text-2xl text-maroon">Yearly Panchang and festivals</h1>
        <p className="text-sm text-stone-600 mt-1">Enter any year from 1583 to 2100. Every date is calculated from astronomy: tithi, nakshatra, yoga, lunar months (with Adhika), sankrantis, and festivals by rule.</p></div>
      <div className="card p-4 grid sm:grid-cols-4 gap-3">
        <div><label className="label" htmlFor="yy">Year</label><input id="yy" type="number" min={1583} max={2100} className="input" value={year} onChange={(e) => setYear(e.target.value)} /></div>
        <div className="sm:col-span-2"><label className="label" htmlFor="yc">City</label><input id="yc" list="ycities" className="input" value={city} onChange={(e) => setCity(e.target.value)} /><datalist id="ycities">{CITIES.map((c) => <option key={c.label} value={c.label} />)}</datalist></div>
        <div><label className="label" htmlFor="yl">Language</label><select id="yl" className="input" value={lg} onChange={(e) => setLg(e.target.value as Lg)}><option value="both">Sanskrit + English</option><option value="sa">Sanskrit / Hindi</option><option value="en">English</option></select></div>
        <details className="sm:col-span-4 text-sm"><summary className="cursor-pointer text-maroon font-medium">Calculation options</summary>
          <div className="grid sm:grid-cols-2 gap-3 mt-2">
            <div><label className="label" htmlFor="ya">Ayanamsa</label><select id="ya" className="input" value={ay} onChange={(e) => setAy(e.target.value)}><option value="lahiri">Lahiri (default)</option><option value="raman">B. V. Raman</option><option value="krishnamurti">Krishnamurti (KP)</option><option value="true_chitra">True Chitra Paksha</option></select></div>
            <div><label className="label" htmlFor="ys">Sunrise definition</label><select id="ys" className="input" value={sr} onChange={(e) => setSr(e.target.value)}><option value="standard">Standard (upper limb, refraction)</option><option value="hindu">Traditional (disc centre)</option></select></div></div></details>
        <div className="sm:col-span-4 flex flex-wrap gap-2"><button className="btn w-full sm:w-auto" onClick={go} disabled={busy}>{busy ? <><Loader2 className="animate-spin" size={16} /> Calculating the whole year (up to a minute)…</> : "Generate year"}</button>
          {r && <><button className="btn-alt" onClick={() => print.current && exportPDF(print.current, `panchang-${r.year}.pdf`)}><Download size={16} /> PDF</button>
            <button className="btn-alt" onClick={csvDays}><FileSpreadsheet size={16} /> Days (CSV)</button><button className="btn-alt" onClick={csvFest}><FileSpreadsheet size={16} /> Festivals (CSV)</button>
            <button className="btn-alt" onClick={() => window.print()}><Printer size={16} /> Print</button></>}</div>
      </div>
      {err && <p role="alert" className="text-red-700">{err}</p>}
      {r && <>
        <p className="text-sm text-stone-700">{r.year} · {city.split(",")[0]} · {r.timezone} · {r.ayanamsa}</p>
        <div className="flex flex-wrap gap-2" role="tablist">{([["fest", "Festivals and vrats"], ["cal", "Daily calendar"], ["sank", "Sankranti and months"]] as const).map(([k, l]) => (
          <button key={k} role="tab" aria-selected={tab === k} onClick={() => setTab(k)} className={`rounded-full border px-4 py-2 text-sm ${tab === k ? "bg-maroon text-white border-maroon" : "border-gold bg-white/70 text-maroon"}`}>{l}</button>))}</div>

        {tab === "fest" && <div className="card p-4 space-y-3">
          <div className="flex flex-wrap gap-2"><input aria-label="Search festivals" className="input sm:max-w-xs" placeholder="Search (e.g. Diwali, Ekadashi)" value={q} onChange={(e) => setQ(e.target.value)} />
            <select aria-label="Kind" className="input sm:!w-auto" value={kind} onChange={(e) => setKind(e.target.value)}><option value="all">All</option><option value="festival">Festivals</option><option value="vrata">Vrats</option><option value="observance">Purnima / Amavasya</option></select>
            <span className="text-sm text-stone-600 self-center">{festivals.length} entries</span></div>
          <ul className="divide-y divide-gold/30">{festivals.map((f: any, i: number) => (
            <li key={f.date + f.name_en + i} className="py-2 flex gap-3 items-start">
              <div className="w-20 shrink-0 text-center rounded border border-gold bg-parchment py-1"><div className="font-cinzel text-maroon text-lg leading-none">{f.date.slice(8, 10)}</div><div className="text-[11px]">{MONTHS[Number(f.date.slice(5, 7)) - 1].slice(0, 3)} · {f.weekday_en.slice(0, 3)}</div></div>
              <div className="text-sm"><p className={f.kind === "festival" ? "font-semibold text-maroon" : ""}>{nm(f.name_sa, f.name_en)}</p>
                <p className="text-xs text-stone-600">Tithi {dm(f.tithi_start)} → {dm(f.tithi_end)}{f.kala && f.kala !== "derived" && f.kala !== "sankranti" ? ` · by ${f.kala}` : ""}</p>
                {f.also && <p className="text-xs text-amber-800">The tithi also prevails on {f.also}; some panchangs observe it that day.</p>}{f.note && <p className="text-xs text-stone-600">{f.note}</p>}</div></li>))}</ul>
          {!festivals.length && <p className="text-stone-600 text-sm">No matching entries.</p>}</div>}

        {tab === "cal" && <div className="card p-3 space-y-3">
          <div className="flex flex-wrap gap-1" role="group" aria-label="Month">{MONTHS.map((m, i) => <button key={m} aria-pressed={mon === i + 1} onClick={() => setMon(i + 1)} className={`rounded-full border px-3 py-1 text-sm ${mon === i + 1 ? "bg-maroon text-white border-maroon" : "border-gold bg-white/70 text-maroon"}`}>{m.slice(0, 3)}</button>)}</div>
          <div className="overflow-x-auto"><table className="w-full text-xs min-w-[640px]"><thead><tr className="text-left text-maroon"><th>Date</th><th>Tithi (until)</th><th>Nakshatra (until)</th><th>Yoga</th><th>Karana</th><th>Rise / Set</th><th>Lunar month</th><th>Festivals</th></tr></thead><tbody>
            {monthDays.map((d: any) => (<tr key={d.date} style={{ borderTop: "1px solid #e7d3a3", background: rowBg(d) }}>
              <td className="py-1 font-semibold">{d.day} {wk(d)}</td><td>{nm(d.tithi.sa, d.tithi.en)} <span className="text-stone-500">{d.tithi.paksha_en[0]} ({dm(d.tithi.end)})</span></td>
              <td>{nm(d.nakshatra.sa, d.nakshatra.en)} <span className="text-stone-500">({dm(d.nakshatra.end)})</span></td><td>{nm(d.yoga.sa, d.yoga.en)}</td><td>{nm(d.karana.sa, d.karana.en)}</td>
              <td>{hm(d.sunrise)} / {hm(d.sunset)}</td><td>{d.adhika ? "Adhika " : ""}{nm(d.amanta.sa, d.amanta.en)}<span className="text-stone-500"> · P: {d.purnimanta.en}</span></td>
              <td className="text-maroon font-medium">{d.festivals.join(", ")}</td></tr>))}</tbody></table></div>
          <p className="text-xs text-stone-600">Tithi, nakshatra, yoga and karana are those at local sunrise. Shaded: Purnima (gold), Amavasya (grey), Ekadashi (green). “P:” is the Purnimanta month name.</p></div>}

        {tab === "sank" && <div className="grid md:grid-cols-2 gap-4">
          <div className="card p-4"><h2 className="font-cinzel text-maroon mb-2">Sankrantis</h2><ul className="text-sm divide-y divide-gold/30">{r.sankranti.map((s: any) => <li key={s.time} className="py-2">{nm(s.name_sa, s.name_en)}<br /><span className="text-xs text-stone-600">Sun enters at {s.time.replace("T", " ")} · observed {s.observed}</span></li>)}</ul></div>
          <div className="card p-4"><h2 className="font-cinzel text-maroon mb-2">Lunar months (Amanta)</h2><ul className="text-sm divide-y divide-gold/30">{r.months.map((m: any) => <li key={m.start} className="py-2">{m.adhika ? "Adhika " : ""}{nm(m.name_sa, m.name_en)}<br /><span className="text-xs text-stone-600">{m.start.slice(0, 10)} → {m.end.slice(0, 10)}</span></li>)}</ul>
            <p className="text-xs text-stone-600 mt-2">A lunar month with no sankranti is Adhika. Festivals are not placed in Adhika months.</p></div></div>}
        <p className="text-xs text-stone-600">{r.note} Please confirm important dates with your family priest or a regional panchang.</p>

        <div style={{ position: "absolute", left: -10000, top: 0 }} aria-hidden><div ref={print}>
          {MONTHS.map((m, mi) => (<section key={m} className="a4"><h2>{m} {r.year} · {city.split(",")[0]}</h2>
            <table style={{ width: "100%", borderCollapse: "collapse" }}><thead><tr><th style={{ width: "9%" }}>Date</th><th style={{ width: "27%" }}>Tithi</th><th style={{ width: "24%" }}>Nakshatra</th><th style={{ width: "13%" }}>Yoga</th><th>Festival / vrat</th></tr></thead><tbody>
              {r.days.filter((d: any) => d.month === mi + 1).map((d: any) => (<tr key={d.date} style={{ background: rowBg(d) }}>
                <td style={{ fontSize: 10, padding: "2px 4px" }}>{d.day} {wk(d)}</td><td style={{ fontSize: 10, padding: "2px 4px" }}>{d.tithi.paksha_en[0]} {d.tithi.en} ({dm(d.tithi.end)})</td>
                <td style={{ fontSize: 10, padding: "2px 4px" }}>{d.nakshatra.en} ({dm(d.nakshatra.end)})</td><td style={{ fontSize: 10, padding: "2px 4px" }}>{d.yoga.en}</td><td style={{ fontSize: 10, padding: "2px 4px", color: "#800000" }}>{d.festivals.join(", ")}</td></tr>))}</tbody></table>
            <p style={{ fontSize: 9, marginTop: 6 }}>{r.ayanamsa} · sunrise-based · times local ({r.timezone}) · Developed by Natwar Acharya</p></section>))}
          {festPages.map((chunk, i) => (<section key={"f" + i} className="a4"><h2>Festivals and vrats {r.year} ({i + 1}/{festPages.length})</h2>
            <table style={{ width: "100%", borderCollapse: "collapse" }}><tbody>{chunk.map((f: any, j: number) => (<tr key={j}><td style={{ fontSize: 10, padding: "2px 4px", width: "22%" }}>{f.date.slice(8, 10)} {MONTHS[Number(f.date.slice(5, 7)) - 1].slice(0, 3)} {f.weekday_en.slice(0, 3)}</td>
              <td style={{ fontSize: 10, padding: "2px 4px" }}>{f.name_en}{f.also ? ` (also ${f.also})` : ""}</td></tr>))}</tbody></table></section>))}
        </div></div>
      </>}
    </div>
  );
}
