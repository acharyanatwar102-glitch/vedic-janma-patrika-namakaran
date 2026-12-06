import { useEffect, useState } from "react";
import { api } from "../api";

export default function Learn() {
  const [d, setD] = useState<any>(null); const [err, setErr] = useState(""); const [q, setQ] = useState("");
  useEffect(() => { api("/api/glossary").then(setD).catch((e) => setErr(e.message)); }, []);
  const terms = (d?.terms || []).filter((t: any) => !q || (t.term + t.text).toLowerCase().includes(q.toLowerCase()));
  return (
    <div className="max-w-3xl mx-auto space-y-4">
      <div><p className="deva text-maroon text-lg">ज्ञान</p><h1 className="font-cinzel text-2xl text-maroon">Learn: Jyotish glossary</h1></div>
      <input aria-label="Search glossary" className="input" placeholder="Search a term (e.g. Nakshatra, Dasha)" value={q} onChange={(e) => setQ(e.target.value)} />
      {err && <p role="alert" className="text-red-700">{err}</p>}
      <div className="space-y-2">{terms.map((t: any) => <details key={t.term} className="card p-3"><summary className="cursor-pointer font-medium text-maroon">{t.term}</summary><p className="text-sm mt-2 text-stone-700">{t.text}</p></details>)}</div>
      {d?.planets && <section className="card p-4"><h2 className="font-cinzel text-maroon mb-2">Planets and their themes (karakatva)</h2>
        <ul className="grid sm:grid-cols-2 gap-2 text-sm">{d.planets.map((x: any) => <li key={x.planet}><b className="text-maroon"><span className="deva">{x.sa}</span> {x.planet}</b>: {x.themes}</li>)}</ul></section>}
      {d?.houses && <section className="card p-4"><h2 className="font-cinzel text-maroon mb-2">The twelve houses (bhavas)</h2>
        <ul className="grid sm:grid-cols-2 gap-2 text-sm">{d.houses.map((x: any) => <li key={x.house}><b className="text-maroon">House {x.house}</b>: {x.themes}</li>)}</ul>
        <p className="text-xs text-stone-600 mt-2">{d.disclaimer}</p></section>}
      {d && <section className="card p-4"><h2 className="font-cinzel text-maroon mb-2">Classical sources</h2>
        <ul className="text-sm space-y-2">{d.sources.map((s: any) => <li key={s.title}><b>{s.title}</b><br /><span className="text-stone-700">{s.text}</span></li>)}</ul>
        <p className="text-xs text-stone-600 mt-3">Astrology is presented as cultural and spiritual tradition, not as scientific prediction.</p></section>}
    </div>
  );
}
