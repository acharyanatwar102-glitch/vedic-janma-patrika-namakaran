import { useEffect, useMemo, useState } from "react";
import { api } from "../api";

export default function Nakshatras() {
  const [rows, setRows] = useState<any[]>([]); const [err, setErr] = useState(""); const [q, setQ] = useState("");
  useEffect(() => { Promise.all([api("/api/nakshatras"), api("/api/padas")]).then(([n, p]) => setRows(n.map((x: any) => ({ ...x, padas: p.filter((y: any) => y.nakshatra_number === x.number) })))).catch((e) => setErr(e.message)); }, []);
  const list = useMemo(() => rows.filter((r) => !q || `${r.en} ${r.sa} ${r.deity_en} ${r.padas.map((p: any) => p.syllable_en).join(" ")}`.toLowerCase().includes(q.toLowerCase())), [rows, q]);
  return (
    <div className="space-y-4">
      <div><p className="deva text-maroon text-lg">नक्षत्र</p><h1 className="font-cinzel text-2xl text-maroon">27 Nakshatras and Janma Akshara</h1></div>
      <input aria-label="Search nakshatras" className="input sm:max-w-sm" placeholder="Search name, deity or syllable (e.g. Chu)" value={q} onChange={(e) => setQ(e.target.value)} />
      {err && <p role="alert" className="text-red-700">{err}</p>}
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">{list.map((n) => (
        <article key={n.number} className="card p-4">
          <h2 className="font-cinzel text-maroon">{n.number}. <span className="deva">{n.sa}</span> <small>({n.en})</small></h2>
          <div className="grid grid-cols-4 gap-1 my-2 text-center">{n.padas.map((p: any) => <div key={p.pada} className="rounded border border-gold bg-parchment py-1"><div className="deva text-lg text-maroon">{p.syllable_sa}</div><div className="text-[11px]">{p.syllable_en} · {p.rashi_en}</div></div>)}</div>
          <p className="text-xs text-stone-700">Deity: {n.deity_en} · Ruler: {n.ruler} · {n.gana} gana · {n.nadi} nadi · {n.yoni}</p>
        </article>))}</div>
      <p className="text-xs text-stone-600">Syllables follow the common traditional table; regional variants exist. Verify with a priest before ceremonial use.</p>
    </div>
  );
}
