import { useEffect, useState } from "react";
import { api } from "../api";

const GRID = [[4, 9, 2], [3, 5, 7], [8, 1, 6]];
const reduce = (n: number): number => { while (n > 9) n = String(n).split("").reduce((a, c) => a + Number(c), 0); return n; };
function LoShu() {
  const [dob, setDob] = useState("");
  const digits = dob ? dob.replace(/-/g, "").split("").map(Number).filter((x) => x > 0) : [];
  const count = (n: number) => digits.filter((x) => x === n).length;
  const mulank = dob ? reduce(Number(dob.slice(8, 10))) : null; const bhagyank = dob ? reduce(dob.replace(/-/g, "").split("").reduce((a, c) => a + Number(c), 0)) : null;
  const missing = dob ? [1, 2, 3, 4, 5, 6, 7, 8, 9].filter((n) => !count(n)) : [];
  return (
    <section className="card p-4 space-y-3">
      <h2 className="font-cinzel text-maroon">Birth-date numerology and Lo Shu grid</h2>
      <div className="flex flex-wrap gap-2 items-end"><div><label className="label" htmlFor="ls">Date of birth</label><input id="ls" type="date" className="input" value={dob} onChange={(e) => setDob(e.target.value)} /></div></div>
      {dob && <div className="grid sm:grid-cols-2 gap-4 items-start">
        <table className="text-center border-collapse mx-auto" aria-label="Lo Shu grid"><tbody>{GRID.map((row, i) => <tr key={i}>{row.map((n) => (
          <td key={n} className="border border-gold w-16 h-16 align-middle text-maroon font-cinzel text-lg">{count(n) ? String(n).repeat(count(n)) : <span className="text-stone-300">{n}</span>}</td>))}</tr>)}</tbody></table>
        <div className="text-sm space-y-1"><p>Mulank (day): <b>{mulank}</b></p><p>Bhagyank (full date): <b>{bhagyank}</b></p>
          <p>Missing numbers: {missing.length ? missing.join(", ") : "none"}</p>
          <p className="text-xs text-stone-600">The Lo Shu grid places the digits of the birth date (zeros ignored) in a 3x3 magic square. A traditional numerology tool, not a prediction.</p></div></div>}
    </section>
  );
}

export default function Names() {
  const [nak, setNak] = useState(1); const [pada, setPada] = useState(1); const [gender, setGender] = useState("unisex");
  const [res, setRes] = useState<any>(null); const [err, setErr] = useState(""); const [naks, setNaks] = useState<any[]>([]);
  const [nm, setNm] = useState(""); const [sys, setSys] = useState("chaldean"); const [num, setNum] = useState<any>(null);
  useEffect(() => { api("/api/nakshatras").then(setNaks).catch(() => {}); }, []);
  useEffect(() => { api(`/api/names/by-pada?nakshatra=${nak}&pada=${pada}&gender=${gender}`).then((r) => { setRes(r); setErr(""); }).catch((e) => setErr(e.message)); }, [nak, pada, gender]);
  async function calc() { if (!nm.trim()) return; try { setNum(await api(`/api/numerology/name?name=${encodeURIComponent(nm)}&system=${sys}`)); } catch (e: any) { setErr(e.message); } }
  return (
    <div className="space-y-6">
      <div><p className="deva text-maroon text-lg">नामकरण</p><h1 className="font-cinzel text-2xl text-maroon">Find a name</h1></div>
      <section className="card p-4 space-y-3">
        <h2 className="font-cinzel text-maroon">By Nakshatra and Pada</h2>
        <div className="grid sm:grid-cols-3 gap-3">
          <div><label className="label" htmlFor="nn">Nakshatra</label><select id="nn" className="input" value={nak} onChange={(e) => setNak(+e.target.value)}>{naks.map((n) => <option key={n.number} value={n.number}>{n.number}. {n.en} ({n.sa})</option>)}</select></div>
          <div><label className="label" htmlFor="np">Pada</label><select id="np" className="input" value={pada} onChange={(e) => setPada(+e.target.value)}>{[1, 2, 3, 4].map((p) => <option key={p} value={p}>{p}</option>)}</select></div>
          <div><label className="label" htmlFor="ng">Gender</label><select id="ng" className="input" value={gender} onChange={(e) => setGender(e.target.value)}><option value="unisex">All</option><option value="boy">Boy</option><option value="girl">Girl</option></select></div>
        </div>
        {res && <p>Janma Akshara: <span className="deva text-2xl text-maroon">{res.pada.syllable_sa}</span> ({res.pada.syllable_en}) · Rashi {res.pada.rashi_en}</p>}
        {err && <p role="alert" className="text-red-700">{err}</p>}
        <ul className="grid sm:grid-cols-2 lg:grid-cols-3 gap-2">{res?.names.map((n: any) => (
          <li key={n.name_en + n.name_sa} className="rounded border border-gold bg-white/70 p-2 text-sm"><b>{n.name_en}</b> <span className="deva">{n.name_sa}</span> · {n.gender}<br />{n.meaning}<br /><small className="text-stone-500">{n.explanation}</small></li>))}</ul>
        {res && !res.names.length && <p className="text-sm text-stone-600">No names in the starter database for this syllable yet.</p>}
      </section>
      <section className="card p-4 space-y-3">
        <h2 className="font-cinzel text-maroon">Name number (numerology)</h2>
        <div className="flex flex-wrap gap-2"><input aria-label="Name" className="input sm:max-w-xs" placeholder="Type a name in English letters" value={nm} onChange={(e) => setNm(e.target.value)} />
          <select aria-label="System" className="input sm:!w-auto" value={sys} onChange={(e) => setSys(e.target.value)}><option value="chaldean">Chaldean</option><option value="pythagorean">Pythagorean</option></select>
          <button className="btn" onClick={calc}>Calculate</button></div>
        {num && <p>Total {num.compound ?? "—"} → <b>Namaank {num.namaank ?? "—"}</b>{num.planet && <> · ruled by {num.planet} · gemstone tradition: {num.gemstone}</>}</p>}
        <p className="text-xs text-stone-600">Traditional cultural association, not a prediction.</p>
      </section>
      <LoShu />
    </div>
  );
}
