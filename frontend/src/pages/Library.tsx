import { useEffect, useState } from "react";
import { Copy } from "lucide-react";
import { api } from "../api";

export default function Library() {
  const [cats, setCats] = useState<string[]>([]); const [cat, setCat] = useState(""); const [q, setQ] = useState("");
  const [items, setItems] = useState<any[]>([]); const [err, setErr] = useState(""); const [msg, setMsg] = useState(""); const [big, setBig] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => api(`/api/library?category=${encodeURIComponent(cat)}&q=${encodeURIComponent(q)}`).then((r) => { setCats(r.categories); setItems(r.items); setErr(""); }).catch((e) => setErr(e.message)), 250);
    return () => clearTimeout(t);
  }, [cat, q]);
  async function copy(x: any) { try { await navigator.clipboard.writeText(`${x.text_sa}\n${x.iast}\n${x.meaning}\n— ${x.source}`); setMsg(`Copied: ${x.title}`); } catch { setMsg("Copy not available on this device."); } }
  return (
    <div className="space-y-4">
      <div><p className="deva text-maroon text-lg">शास्त्र संग्रह</p><h1 className="font-cinzel text-2xl text-maroon">Sacred Library</h1>
        <p className="text-sm text-stone-600 mt-1">Verses from the Vedas, Upanishads, Gita, Smriti and stotras, with transliteration, meaning and source. Every entry shows its review status.</p></div>
      <div className="flex flex-wrap gap-2 items-center">
        <input aria-label="Search library" className="input sm:max-w-xs" placeholder="Search (e.g. shanti, Rigveda, light)" value={q} onChange={(e) => setQ(e.target.value)} />
        <div className="flex flex-wrap gap-1" role="group" aria-label="Category">{["", ...cats].map((c) => <button key={c || "all"} onClick={() => setCat(c)} aria-pressed={cat === c} className={`rounded-full border px-3 py-1 text-sm ${cat === c ? "bg-maroon text-white border-maroon" : "border-gold bg-white/70 text-maroon"}`}>{c || "All"}</button>)}</div>
        <label className="text-sm flex items-center gap-1"><input type="checkbox" className="accent-[#800000]" checked={big} onChange={(e) => setBig(e.target.checked)} /> Large text</label>
      </div>
      {msg && <p role="status" className="text-sm text-green-800">{msg}</p>}
      {err && <p role="alert" className="text-red-700">{err}</p>}
      <div className="grid gap-3 lg:grid-cols-2">{items.map((x) => (
        <article key={x.id} className="card p-4">
          <div className="flex justify-between gap-2"><h2 className="font-cinzel text-maroon">{x.title}</h2><span className="text-[11px] rounded-full border border-gold px-2 py-0.5 h-fit">{x.category}</span></div>
          <p className={`deva text-maroon mt-2 ${big ? "text-2xl" : "text-lg"}`}>{x.text_sa}</p>
          <p className="text-sm italic text-stone-700 mt-1">{x.iast}</p><p className="text-sm mt-1">{x.meaning}</p>
          <p className="text-xs text-stone-600 mt-2">Source: {x.source} · <b>{x.verified ? "source checked" : "scholar review pending"}</b></p>
          <button className="btn-alt !py-1 mt-2 text-sm" onClick={() => copy(x)}><Copy size={14} /> Copy</button>
        </article>))}</div>
      {!items.length && !err && <p className="text-stone-600">No matching texts.</p>}
      <p className="text-xs text-stone-600">Please confirm exact wording with a priest or scholar before ritual use.</p>
    </div>
  );
}
