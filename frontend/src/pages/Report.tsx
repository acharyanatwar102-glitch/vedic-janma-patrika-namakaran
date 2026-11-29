import { useEffect, useMemo, useRef, useState } from "react";
import { useParams } from "react-router-dom";
import { Download, Heart, Image as Img, Printer, Share2, Trash2 } from "lucide-react";
import { api, Lang } from "../api";
import { KundliNorth, KundliSouth, KUNDLI_LEGEND } from "../components/Kundli";
import { clippedPages, downloadText, exportPDF, exportPNG } from "../exporters";

const hhmm = (iso?: string | null) => (iso ? iso.slice(11, 19) + " " + iso.slice(0, 10) : "—");

export default function Report() {
  const { id } = useParams();
  const [d, setD] = useState<any>(null); const [err, setErr] = useState(""); const [lang, setLang] = useState<Lang>("bi");
  const root = useRef<HTMLDivElement>(null); const card = useRef<HTMLDivElement>(null);
  const [fav, setFav] = useState<string[]>(() => { try { return JSON.parse(localStorage.getItem("vjp_fav") || "[]"); } catch { return []; } });
  const [cmp, setCmp] = useState<string[]>([]); const [cardName, setCardName] = useState<any>(null);
  const wrap = useRef<HTMLDivElement>(null);
  const [cstyle, setCstyle] = useState<"auto" | "north" | "south">("auto");
  const [scale, setScale] = useState(1); const [rh, setRh] = useState(0); const [exporting, setExporting] = useState(false);
  const [filter, setFilter] = useState(""); const [sort, setSort] = useState("score"); const [msg, setMsg] = useState("");

  useEffect(() => {
    const s = sessionStorage.getItem("vjp_result");
    if (s) { const j = JSON.parse(s); if (!id || j.id === id) { setD(j); return; } }
    if (id) api(`/api/patrika/${id}`).then(setD).catch((e) => setErr(e.message));
    else setErr("No report yet. Please create one first.");
  }, [id]);
  const measure = () => {
    const w = wrap.current?.clientWidth; if (w) setScale(Math.min(1, w / 794));
    if (root.current) setRh(root.current.offsetHeight + 24);
  };
  useEffect(() => { measure(); window.addEventListener("resize", measure); return () => window.removeEventListener("resize", measure); }, [d, lang]);
  const sc = exporting ? 1 : scale;
  async function full(fn: () => Promise<void>) {
    setExporting(true);
    await new Promise<void>((r) => requestAnimationFrame(() => requestAnimationFrame(() => r())));
    try { await fn(); } finally { setExporting(false); setTimeout(measure, 0); }
  }
  useEffect(() => { try { localStorage.setItem("vjp_fav", JSON.stringify(fav)); } catch {} }, [fav]);

  const T = (sa: string, en: string) => lang === "sa" ? <span className="deva">{sa}</span> : lang === "en" ? <>{en}</> : <><span className="deva">{sa}</span> <small className="text-stone-500">({en})</small></>;
  const names = useMemo(() => {
    if (!d) return [] as any[];
    let n = d.naming.filter((x: any) => !filter || (x.name_en + x.name_sa + x.meaning).toLowerCase().includes(filter.toLowerCase()));
    if (sort === "name") n = [...n].sort((a: any, b: any) => a.name_en.localeCompare(b.name_en));
    return n;
  }, [d, filter, sort]);

  if (err) return <p role="alert" className="text-red-700">{err}</p>;
  if (!d) return <p>Loading…</p>;
  const a = d.astro, p = a.panchang, m = a.moon, num = d.numerology, tr = a.traditional;
  const top = names.slice(0, 10);
  const Row = ({ k, v }: { k: React.ReactNode; v: React.ReactNode }) => <tr><th>{k}</th><td>{v}</td></tr>;
  const warn = (a.input.warnings || []) as string[];
  const tt = (x: any) => (x ? `${(x.start || "").slice(11, 16)} – ${(x.end || "").slice(11, 16)}` : "—");
  const Chart = ({ k }: { k: any }) => { const st = cstyle === "auto" ? k.style : cstyle; return st === "south" ? <KundliSouth k={{ ...k, style: "south" }} /> : <KundliNorth k={{ ...k, style: "north" }} />; };
  async function share() {
    const text = `Janma Patrika${d.child_name ? " - " + d.child_name : ""}\nNakshatra: ${m.nakshatra.en} (pada ${m.pada})\nMoon Rashi: ${m.rashi.en}\nLagna: ${a.lagna.rashi.en}\nJanma Akshara: ${m.janma_akshara.sa} (${m.janma_akshara.en})`;
    try { if ((navigator as any).share) await (navigator as any).share({ title: "Janma Patrika", text }); else { await navigator.clipboard.writeText(text); setMsg("Summary copied to clipboard."); } } catch {}
  }

  async function doPDF() { if (!root.current) return; const c = clippedPages(root.current); if (c.length) setMsg(`Warning: content may be clipped on page(s) ${c.join(", ")}.`); else setMsg(""); await exportPDF(root.current, "janma-patrika.pdf"); }
  async function del() {
    const token = prompt("Enter your delete key"); if (!token || !d.id) return;
    try { await api(`/api/patrika/${d.id}?token=${encodeURIComponent(token)}`, { method: "DELETE" }); sessionStorage.removeItem("vjp_result"); setMsg("Deleted."); setD(null); setErr("Report deleted."); } catch (e: any) { setMsg(e.message); }
  }
  const csv = () => downloadText("names.csv", "name,devanagari,gender,meaning,namaank,score\n" + names.map((n: any) => [n.name_en, n.name_sa, n.gender, `"${n.meaning}"`, n.namaank ?? "", n.score].join(",")).join("\n"));
  const toggle = (arr: string[], set: (v: string[]) => void, v: string, max = 99) => set(arr.includes(v) ? arr.filter((x) => x !== v) : [...arr, v].slice(-max));

  return (
    <div>
      <div className="card p-3 grid grid-cols-2 sm:flex sm:flex-wrap gap-2 items-center mb-4" role="toolbar" aria-label="Report actions">
        <label className="text-sm col-span-2 sm:col-span-1">Language <select className="input sm:!w-auto" value={lang} onChange={(e) => setLang(e.target.value as Lang)}><option value="sa">Sanskrit</option><option value="bi">Sanskrit + English</option><option value="en">English</option></select></label>
        <button className="btn" onClick={() => full(doPDF)}><Download size={16} /> PDF</button>
        <button className="btn-alt" onClick={() => full(async () => { if (root.current) await exportPNG(root.current.querySelector(".a4") as HTMLElement, "janma-patrika-page1.png"); })}><Img size={16} /> PNG (page 1)</button>
        <button className="btn-alt" onClick={() => window.print()}><Printer size={16} /> Print</button>
        <button className="btn-alt" onClick={share}><Share2 size={16} /> Share</button>
        <label className="text-sm">Chart <select className="input sm:!w-auto" value={cstyle} onChange={(e) => setCstyle(e.target.value as any)}><option value="auto">As per tradition</option><option value="north">North Indian</option><option value="south">South Indian</option></select></label>
        {d.id && <button className="btn-alt" onClick={del}><Trash2 size={16} /> Delete saved</button>}
      </div>
      <p className="sm:hidden text-xs text-stone-600 mb-2">Tip: the preview below is shrunk to fit your phone. Tap PDF to download the full-size A4 report.</p>
      {d.delete_token && <p className="bg-yellow-100 border border-yellow-400 p-2 rounded text-sm mb-3">Saved. Keep this delete key (shown once): <code>{d.delete_token}</code></p>}
      {warn.map((w) => <p key={w} className="bg-orange-100 border border-orange-300 p-2 rounded text-sm mb-2">⚠ {w}</p>)}
      {msg && <p role="status" className="text-sm mb-2">{msg}</p>}

      <div ref={wrap} className="w-full"><div className="print-reset" style={{ width: 794 * sc, height: rh ? rh * sc : undefined, margin: "0 auto", overflow: exporting ? "visible" : "hidden" }}><div id="report-scale" style={{ width: 794, transform: `scale(${sc})`, transformOrigin: "top left" }}><div id="report" ref={root} style={{ width: 794 }}>
        <section className="a4"><p className="deva text-center text-2xl text-maroon">श्री गणेशाय नमः</p>
          <h2 className="mt-4">{T("जन्म पत्रिका", "Janma Patrika")}</h2>
          <table className="w-full"><tbody>
            <Row k={T("नाम", "Name")} v={d.child_name || "—"} />
            <Row k={T("जन्म (स्थानीय)", "Birth (local)")} v={a.input.local.replace("T", " ") + " " + a.input.timezone} />
            <Row k={T("जन्मस्थान", "Birthplace")} v={d.place || `${a.input.latitude}, ${a.input.longitude}`} />
            <Row k={T("नक्षत्र / पाद", "Nakshatra / Pada")} v={<>{T(m.nakshatra.sa, m.nakshatra.en)} — {m.pada}</>} />
            <Row k={T("चन्द्र राशि", "Moon Rashi")} v={T(m.rashi.sa, m.rashi.en)} />
            <Row k={T("लग्न", "Lagna")} v={<>{T(a.lagna.rashi.sa, a.lagna.rashi.en)} ({a.lagna.degree_in_sign.toFixed(2)}°)</>} />
            <Row k={T("जन्माक्षर", "Janma Akshara")} v={<><span className="deva text-xl">{m.janma_akshara.sa}</span> ({m.janma_akshara.en})</>} />
            <Row k={T("मूलांक / भाग्यांक", "Mulank / Bhagyank")} v={`${num.mulank} / ${num.bhagyank}`} />
            <Row k={T("अयनांश", "Ayanamsa")} v={`${a.ayanamsa.name}: ${a.ayanamsa.value_deg.toFixed(4)}°`} />
          </tbody></table>
          <p className="mt-6 text-center text-5xl text-gold" aria-hidden>❖</p>
          <p className="text-xs mt-4 text-stone-600">{d.disclaimer}</p></section>

        <section className="a4"><h2>{T("पञ्चाङ्ग", "Panchang")}</h2>
          <table className="w-full"><tbody>
            <Row k={T("वार", "Vara")} v={<>{T(p.vara.sa, p.vara.en)}{p.vara.before_sunrise && <small> (born before sunrise; previous Vedic day)</small>}</>} />
            <Row k={T("तिथि", "Tithi")} v={<>{T(p.tithi.sa, p.tithi.en)} #{p.tithi.number}, {T(p.tithi.paksha_sa, p.tithi.paksha_en)}<br /><small>{hhmm(p.tithi.start)} → {hhmm(p.tithi.end)}</small></>} />
            <Row k={T("नक्षत्र", "Nakshatra")} v={<>{T(p.nakshatra.sa, p.nakshatra.en)} (pada {p.nakshatra.pada})<br /><small>{hhmm(p.nakshatra.start)} → {hhmm(p.nakshatra.end)}</small></>} />
            <Row k={T("योग", "Yoga")} v={<>{T(p.yoga.sa, p.yoga.en)}<br /><small>{hhmm(p.yoga.start)} → {hhmm(p.yoga.end)}</small></>} />
            <Row k={T("करण", "Karana")} v={<>{T(p.karana.sa, p.karana.en)}<br /><small>{hhmm(p.karana.start)} → {hhmm(p.karana.end)}</small></>} />
            <Row k={T("सूर्योदय / सूर्यास्त", "Sunrise / Sunset")} v={`${hhmm(p.sunrise)} / ${hhmm(p.sunset)}`} />
            <Row k={T("चन्द्रोदय / चन्द्रास्त", "Moonrise / Moonset")} v={`${hhmm(p.moonrise)} / ${hhmm(p.moonset)}`} />
            {p.periods && <>
              <Row k={T("राहुकाल", "Rahu Kalam")} v={tt(p.periods.rahu_kalam)} />
              <Row k={T("यमगण्ड / गुलिक", "Yamaganda / Gulika")} v={`${tt(p.periods.yamaganda)} / ${tt(p.periods.gulika_kalam)}`} />
              <Row k={T("अभिजित् मुहूर्त", "Abhijit Muhurta")} v={tt(p.periods.abhijit)} /></>}
            <Row k={T("चान्द्र मास", "Lunar month")} v={<>{T(p.lunar_month.sa, p.lunar_month.en)} <small>({p.lunar_month.convention})</small></>} />
            <Row k={T("सौर राशि", "Solar rashi")} v={<>{T(p.solar.rashi_sa, p.solar.rashi_en)} {p.solar.degrees_in_sign.toFixed(2)}°</>} />
            <Row k={T("सूर्य / चन्द्र भोगांश", "Sun / Moon sidereal longitude")} v={`${p.sun_longitude.toFixed(4)}° / ${p.moon_longitude.toFixed(4)}°`} />
          </tbody></table>
          {a.engine && <p className="text-[11px] mt-3 text-stone-600">Calculation: {a.engine.ephemeris} · {a.ayanamsa.name} · {a.engine.node} · sunrise: {a.engine.sunrise_mode} · JD(UT) {a.engine.julian_day_ut}.
            {a.boundaries && <> Moon pada changes {a.boundaries.moon_pada.until_min != null ? `in ${a.boundaries.moon_pada.until_min} min` : "—"} (last {a.boundaries.moon_pada.since_min ?? "—"} min ago); Lagna changes {a.boundaries.lagna.until_min != null ? `in ${a.boundaries.lagna.until_min} min` : "—"} (last {a.boundaries.lagna.since_min ?? "—"} min ago).</>}</p>}
        </section>

        <section className="a4"><h2>{T("कुण्डली", "Kundli")}</h2>
          <div className="flex justify-center"><Chart k={a.kundli} /></div>
          <p className="text-xs text-center mt-2">{KUNDLI_LEGEND}</p>
          <table className="w-full mt-3"><tbody>{a.planets.map((x: any) => (
            <tr key={x.key}><th>{T(x.name_sa, x.name_en)}</th><td>{T(x.rashi_sa, x.rashi_en)} {x.degree_in_sign.toFixed(2)}° · house {x.house}{x.dignity ? ` · ${x.dignity}` : ""}{x.retrograde && x.key !== "rahu" && x.key !== "ketu" ? " · retrograde" : ""}</td></tr>))}</tbody></table></section>

        {a.navamsa && <section className="a4"><h2>{T("नवांश कुण्डली", "Navamsa (D9) chart")}</h2>
          <div className="flex justify-center"><div style={{ width: 320 }}><Chart k={a.navamsa} /></div></div>
          <h2 className="mt-4">{T("योग", "Yogas")}</h2>
          {a.yogas?.length ? <ul className="text-sm space-y-2">{a.yogas.map((y: any) => <li key={y.en}><b>{T(y.sa, y.en)}</b><br /><span className="text-stone-600">{y.note}</span></li>)}</ul>
            : <p className="text-sm">None of the classical combinations checked (Gaja Kesari, Budha-Aditya, Chandra-Mangala, Pancha Mahapurusha) are present.</p>}
          <h2 className="mt-4">{T("भाव और भावेश", "Houses and lords")}</h2>
          <table className="w-full"><tbody>{(a.kundli.houses || []).filter((h: any) => h.lord).map((h: any) => (
            <tr key={h.house}><th>{h.house}</th><td>Rashi {h.rashi} · lord {T(h.lord_sa, h.lord)} in house {h.lord_house}</td></tr>))}</tbody></table>
        </section>}

        {a.dasha && <section className="a4"><h2>{T("विंशोत्तरी दशा", "Vimshottari Dasha")}</h2>
          <p className="text-sm mb-2">{T("जन्म के समय शेष दशा", "Balance at birth")}: <b>{T(a.dasha.balance.lord_sa, a.dasha.balance.lord)}</b> — {a.dasha.balance.years}y {a.dasha.balance.months}m {a.dasha.balance.days}d</p>
          {a.dasha.current && <p className="text-sm mb-2">Running now ({a.dasha.current.as_of}): <b>{a.dasha.current.mahadasha}</b>{a.dasha.current.antardasha ? ` – ${a.dasha.current.antardasha}` : ""}</p>}
          <table className="w-full"><thead><tr><th>Mahadasha</th><th>From</th><th>To</th><th>Age</th></tr></thead><tbody>{a.dasha.mahadashas.map((x: any) => (
            <tr key={x.lord + x.start}><td>{T(x.lord_sa, x.lord)}</td><td>{x.start}</td><td>{x.end}</td><td>{x.age_start}</td></tr>))}</tbody></table>
          <h2 className="mt-4">{T("अन्तर्दशा", "Antardasha")} — {a.dasha.antardashas.mahadasha}</h2>
          <table className="w-full"><tbody>{a.dasha.antardashas.items.map((x: any) => (<tr key={x.lord + x.start}><td>{T(x.lord_sa, x.lord)}</td><td>{x.start}</td><td>{x.end}</td></tr>))}</tbody></table>
          <p className="text-[11px] mt-2 text-stone-600">Year length {a.dasha.year_days} days. Dates are in the birthplace’s time zone.</p>
        </section>}

        <section className="a4"><h2>{T("पारम्परिक गुण", "Traditional attributes")}</h2>
          <table className="w-full"><tbody>
            <Row k={T("गण", "Gana")} v={tr.gana} /><Row k={T("नाडी", "Nadi")} v={tr.nadi} /><Row k={T("योनि", "Yoni")} v={tr.yoni} />
            <Row k={T("वर्ण", "Varna")} v="Not computed in this version" />
            <Row k={T("नक्षत्र देवता", "Nakshatra deity")} v={T(tr.deity_sa, tr.deity_en)} />
            <Row k={T("नक्षत्र स्वामी", "Nakshatra ruler")} v={tr.nakshatra_ruler} /><Row k={T("राशि स्वामी", "Rashi ruler")} v={tr.rashi_ruler} />
            <Row k={T("तत्त्व", "Element")} v={tr.element} />
            <Row k={T("मूलांक", "Mulank")} v={`${num.mulank} — ${num.traits[num.mulank]?.planet}`} />
            <Row k={T("भाग्यांक", "Bhagyank")} v={`${num.bhagyank} — ${num.traits[num.bhagyank]?.planet}`} />
            <Row k={T("नामांक", "Namaank")} v={num.namaank ? `${num.namaank} (${num.system})` : "Enter a name to compute"} />
            <Row k={T("शुभ अंक", "Lucky numbers")} v={num.lucky_numbers.join(", ")} />
            <Row k={T("शुभ रंग", "Lucky colours")} v={[...new Set(Object.values<any>(num.traits).flatMap((t) => t.colors))].join(", ")} />
          </tbody></table>
          <p className="text-xs mt-3">{num.note} Deity artwork is not included (no verified licensed images); a decorative symbol is shown instead.</p>
          <p className="text-center text-4xl text-gold mt-4" aria-hidden>ॐ</p></section>

        <section className="a4"><h2>{T("नामकरण", "Sacred naming")}</h2>
          <p className="mb-2">{T("जन्माक्षर", "Janma Akshara")}: <span className="deva text-2xl text-maroon">{m.janma_akshara.sa}</span> ({m.janma_akshara.en})</p>
          <table className="w-full"><tbody>{top.map((n: any) => (
            <tr key={n.name_en + n.name_sa}><td style={{ width: "30%" }}><b>{n.name_en}</b> <span className="deva">{n.name_sa}</span></td>
              <td>{n.meaning}<br /><small className="text-stone-500">Namaank {n.namaank ?? "—"} · score {n.score.toFixed(2)} · {n.explanation}</small></td></tr>))}</tbody></table>
          {!top.length && <p>No matching names in the starter database for this syllable and gender.</p>}
          <p className="text-xs mt-2">Ranking = weighted syllable match, numerology, gender and verification. Weights: {JSON.stringify({ syllable: 0.55, numerology: 0.2, gender: 0.15, verified: 0.1 })}</p></section>

        <section className="a4"><h2>{T("आशीर्वचन", "Blessings")}</h2>
          {d.sacred_texts.map((t: any) => (<div key={t.transliteration} className="mb-3">
            <p className="deva text-lg">{t.text_sa}</p><p className="text-sm italic">{t.transliteration}</p><p className="text-sm">{t.meaning_en}</p>
            <p className="text-xs text-stone-600">Source: {t.source_reference} · {t.verified ? "verified" : "unverified"}</p></div>))}</section>
      </div></div></div></div>

      <section className="mt-8">
        <h2 className="font-cinzel text-xl text-maroon">Name explorer</h2>
        <div className="flex flex-wrap gap-2 my-2">
          <input aria-label="Search names" className="input sm:!w-60" placeholder="Search…" value={filter} onChange={(e) => setFilter(e.target.value)} />
          <select aria-label="Sort" className="input !w-auto" value={sort} onChange={(e) => setSort(e.target.value)}><option value="score">Best match</option><option value="name">A–Z</option></select>
          <button className="btn-alt" onClick={csv}>Export CSV</button>
        </div>
        <ul className="grid sm:grid-cols-2 lg:grid-cols-3 gap-2">{names.map((n: any) => { const k = n.name_en; return (
          <li key={k} className="border border-gold rounded p-2 bg-white/70 text-sm">
            <b>{n.name_en}</b> <span className="deva">{n.name_sa}</span> · {n.gender} · {n.score.toFixed(2)}<br />{n.meaning}
            <div className="flex gap-2 mt-1">
              <button aria-pressed={fav.includes(k)} className="btn-alt !py-0.5" onClick={() => toggle(fav, setFav, k)}><Heart size={14} fill={fav.includes(k) ? "#800000" : "none"} /> {fav.includes(k) ? "Saved" : "Favorite"}</button>
              <button aria-pressed={cmp.includes(k)} className="btn-alt !py-0.5" onClick={() => toggle(cmp, setCmp, k, 3)}>Compare</button>
              <button className="btn-alt !py-0.5" onClick={() => setCardName(n)}>Card</button></div></li>); })}</ul>
        {cmp.length > 1 && <div className="overflow-x-auto mt-4"><table className="border w-full text-sm bg-white min-w-[420px]"><thead><tr><th></th>{cmp.map((c) => <th key={c}>{c}</th>)}</tr></thead><tbody>
          {["name_sa", "gender", "meaning", "namaank", "score"].map((f) => <tr key={f}><th className="text-left">{f}</th>{cmp.map((c) => <td key={c}>{String(names.find((n: any) => n.name_en === c)?.[f] ?? "—")}</td>)}</tr>)}</tbody></table></div>}
        {fav.length > 0 && <p className="mt-3 text-sm">Favorites: {fav.join(", ")}</p>}
        {cardName && (<div className="mt-4"><div ref={card} className="w-full max-w-[540px] aspect-square mx-auto flex flex-col items-center justify-center text-center border-8 border-double border-gold bg-parchment p-4 sm:p-8">
          <p className="deva text-xl text-maroon">श्री गणेशाय नमः</p><p className="deva text-5xl sm:text-6xl text-maroon my-3 sm:my-4">{cardName.name_sa}</p>
          <p className="font-cinzel text-2xl sm:text-3xl">{cardName.name_en}</p><p className="mt-2 italic">{cardName.meaning}</p>
          <p className="mt-4 text-sm">Nakshatra {m.nakshatra.en} · Pada {m.pada} · Janma Akshara {m.janma_akshara.sa}</p></div>
          <div className="text-center mt-2"><button className="btn" onClick={() => card.current && exportPNG(card.current, `${cardName.name_en}-card.png`)}>Download card PNG</button></div></div>)}
      </section>
    </div>
  );
}
