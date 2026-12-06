import { useEffect, useRef, useState } from "react";
import { Download, Image as Img, RotateCcw, Upload, X } from "lucide-react";
import { api } from "../api";
import { exportElementPDF, exportPNG } from "../exporters";
import { FONTS, KEYS_BY_DOC, LANGS, LANG_NAMES, LOCALES, STR } from "../docText";
import type { Lang } from "../docText";

type Doc = "invite" | "certificate" | "announce" | "namecard" | "janma" | "thanks" | "program" | "blessing" | "poster";
const DOCS: [Doc, string][] = [["invite", "Invitation"], ["certificate", "Naming certificate"], ["announce", "Birth announcement"], ["namecard", "Name meaning"], ["janma", "Janma summary"],
  ["thanks", "Thank-you"], ["program", "Programme"], ["blessing", "Blessing / shloka"], ["poster", "Name poster"]];
const THEMES: Record<string, { label: string; border: string; accent: string; bg: string }> = {
  classic: { label: "Classic maroon & gold", border: "#D4AF37", accent: "#800000", bg: "radial-gradient(ellipse at center,#FFF8E7,#FDF5E6 60%,#F3E3C3)" },
  saffron: { label: "Saffron", border: "#FF9933", accent: "#B24A00", bg: "linear-gradient(#FFF7E8,#FFE9C4)" },
  green: { label: "Auspicious green", border: "#C9A227", accent: "#1B5E20", bg: "linear-gradient(#F4FAEC,#E3F1D3)" },
  blue: { label: "Royal blue", border: "#C9A227", accent: "#1A3A6B", bg: "linear-gradient(#F5F8FD,#E1EAF8)" },
  rose: { label: "Rose", border: "#C98BA0", accent: "#8E2C5A", bg: "linear-gradient(#FFF5F8,#FFE3EC)" },
  night: { label: "Midnight & gold", border: "#D4AF37", accent: "#F5D77A", bg: "linear-gradient(#1B1B3A,#2B2150)" },
  white: { label: "Simple white", border: "#B8B8B8", accent: "#333333", bg: "#FFFFFF" },
};
const SIZES: Record<string, { label: string; w: number; h: number; mm: [number, number] }> = {
  a5: { label: "A5 portrait (print)", w: 560, h: 792, mm: [148, 210] }, a4: { label: "A4 portrait (print)", w: 560, h: 792, mm: [210, 297] },
  square: { label: "Square (WhatsApp / Instagram)", w: 560, h: 560, mm: [148, 148] }, landscape: { label: "A5 landscape", w: 792, h: 560, mm: [210, 148] },
  story: { label: "Story / status (9:16)", w: 450, h: 800, mm: [90, 160] },
};
const BORDERS = ["double", "solid", "dashed", "dotted", "none"];
const ORNS = ["❖", "ॐ", "✿", "✦", "☸", ""];
const EMPTY = { baby: "", baby_sa: "", meaning: "", namaank: "", father: "", mother: "", host: "", dob: "", tob: "", place: "", date: "", time: "", venue: "", note: "", nak: "", rashi: "", lagna: "", akshara: "", tithi: "", vara: "", heading: "", lines: "" };
type F = typeof EMPTY;

function fromReport(): { f: Partial<F>; names: any[] } {
  try {
    const d = JSON.parse(sessionStorage.getItem("vjp_result") || "null"); if (!d) return { f: {}, names: [] };
    const a = d.astro, p = a.panchang;
    return { names: d.naming || [], f: { baby: d.child_name || "", dob: a.input.local.slice(0, 10), tob: a.input.local.slice(11, 16), place: d.place || "",
      nak: `${a.moon.nakshatra.sa} (${a.moon.nakshatra.en}) · ${a.moon.pada}`, rashi: `${a.moon.rashi.sa} (${a.moon.rashi.en})`, lagna: `${a.lagna.rashi.sa} (${a.lagna.rashi.en})`,
      akshara: a.moon.janma_akshara.sa, tithi: `${p.tithi.paksha_sa} ${p.tithi.sa}`, vara: p.vara.sa } };
  } catch { return { f: {}, names: [] }; }
}
function loadDraft() { try { return JSON.parse(localStorage.getItem("vjp_doc_draft2") || "null"); } catch { return null; } }
const px = (n: number) => `${Math.round(n * 5.6 * 100) / 100}px`;
const isLatin = (s: string) => /^[\u0000-\u024F\s]*$/.test(s);

function resizePhoto(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const fr = new FileReader();
    fr.onerror = () => reject(new Error("Could not read the image."));
    fr.onload = () => {
      const img = new Image();
      img.onerror = () => reject(new Error("This file is not a supported image."));
      img.onload = () => {
        const m = 600, k = Math.min(1, m / Math.max(img.width, img.height));
        const c = document.createElement("canvas"); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
        c.getContext("2d")!.drawImage(img, 0, 0, c.width, c.height); resolve(c.toDataURL("image/jpeg", 0.9));
      };
      img.src = String(fr.result);
    };
    fr.readAsDataURL(file);
  });
}

export default function Documents() {
  const rep = useRef(fromReport()).current; const draft = useRef(loadDraft()).current;
  const [doc, setDoc] = useState<Doc>(draft?.doc || "invite");
  const [lang, setLang] = useState<Lang>(draft?.lang || "hi"); const [lang2, setLang2] = useState<string>(draft?.lang2 ?? "en");
  const [theme, setTheme] = useState<string>(draft?.theme || "classic"); const [size, setSize] = useState<string>(draft?.size || "a5");
  const [border, setBorder] = useState<string>(draft?.border || "double"); const [orn, setOrn] = useState<string>(draft?.orn ?? "❖");
  const [inv, setInv] = useState<string>(draft?.inv ?? "श्री गणेशाय नमः"); const [ns, setNs] = useState<number>(draft?.ns || 100); const [ts, setTs] = useState<number>(draft?.ts || 100);
  const [mandala, setMandala] = useState<boolean>(draft?.mandala ?? true); const [ov, setOv] = useState<Record<string, string>>(draft?.ov || {});
  const [f, setF] = useState<F>({ ...EMPTY, ...rep.f, ...(draft?.f || {}) });
  const [verseId, setVerseId] = useState<string>(draft?.verseId || "gayatri"); const [lib, setLib] = useState<any[]>([]);
  const [photo, setPhoto] = useState<string>(""); const [msg, setMsg] = useState("");
  const el = useRef<HTMLDivElement>(null); const box = useRef<HTMLDivElement>(null);
  const [boxW, setBoxW] = useState(560); const [exp, setExp] = useState(false);
  const T = THEMES[theme] || THEMES.classic; const S = SIZES[size] || SIZES.a5;
  const compact = size === "square" || size === "landscape"; const sf = (compact ? 0.82 : 1) * (ts / 100);

  useEffect(() => { try { localStorage.setItem("vjp_doc_draft2", JSON.stringify({ doc, lang, lang2, theme, size, border, orn, inv, ns, ts, mandala, ov, f, verseId })); } catch {} }, [doc, lang, lang2, theme, size, border, orn, inv, ns, ts, mandala, ov, f, verseId]);
  useEffect(() => { const g = () => { const w = box.current?.clientWidth; if (w) setBoxW(w); }; g(); window.addEventListener("resize", g); return () => window.removeEventListener("resize", g); }, []);
  useEffect(() => { if (doc === "blessing" && !lib.length) api("/api/library").then((r) => setLib(r.items || [])).catch(() => setMsg("Could not load the Sacred Library (the server may be waking up).")); }, [doc]);
  const k = exp ? 1 : Math.min(1, boxW / S.w);
  async function run(fn: () => Promise<void>) { setExp(true); await new Promise<void>((r) => requestAnimationFrame(() => requestAnimationFrame(() => r()))); try { await fn(); } finally { setExp(false); } }

  const tr = (key: string, l: string = lang) => ov[`${l}:${key}`] ?? STR[key]?.[l as Lang] ?? STR[key]?.en ?? key;
  const set = (key: keyof F) => (e: { target: { value: string } }) => setF((prev) => ({ ...prev, [key]: e.target.value }));
  // Fields are rendered by calling these functions (not as <Component/>): a component defined inside render would remount on every keystroke and steal focus.
  const field = (key: keyof F, label: string, type = "text") => (
    <div key={key}><label className="label" htmlFor={`f-${key}`}>{label}</label><input id={`f-${key}`} type={type} className="input" value={f[key]} onChange={set(key)} /></div>);
  async function onPhoto(e: any) {
    const file: File | undefined = e.target.files?.[0]; if (!file) return;
    if (file.size > 8 * 1024 * 1024) { setMsg("Please choose an image under 8 MB."); return; }
    try { setPhoto(await resizePhoto(file)); setMsg(""); } catch (er: any) { setMsg(er.message); }
  }
  function pickName(i: string) { const n = rep.names[Number(i)]; if (n) setF((p) => ({ ...p, baby: n.name_en, baby_sa: n.name_sa, meaning: n.meaning, namaank: n.namaank ? String(n.namaank) : "" })); }
  const reset = () => { if (confirm("Clear all fields of this document?")) { setF({ ...EMPTY }); setPhoto(""); } };

  // ---------- card building blocks
  const fs = (n: number, scaleName = false) => ({ fontSize: px(n * sf * (scaleName ? ns / 100 : 1)) });
  const line = (text: string, n = 4, extra: any = {}) => (text ? <p style={{ ...fs(n), ...extra }}>{text}</p> : null);
  const kv = (label: string, v: string, n = 3.9) => (v ? <p style={fs(n)}>{tr(label)}: {v}</p> : null);
  const heading = (key: string, n = 8) => {
    const main = f.heading || tr(key);
    return (<><p style={{ ...fs(main.length > 22 ? n * 0.75 : n), color: T.accent, fontWeight: 700, lineHeight: 1.2, fontFamily: FONTS[lang] }}>{main}</p>
      {lang2 && !f.heading && <p style={{ ...fs(3.8), color: T.accent, opacity: 0.8, fontFamily: FONTS[lang2 as Lang] }}>{tr(key, lang2)}</p>}</>);
  };
  const nameBlock = (n = 9) => <p style={{ ...fs(n, true), color: T.accent, margin: px(1.6), lineHeight: 1.15, fontFamily: isLatin(f.baby) ? FONTS.en : FONTS[lang], fontWeight: 700 }}>{f.baby || (lang === "en" ? "Baby’s name" : "…")}</p>;
  const fmtDate = (iso: string) => { if (!iso) return ""; try { return new Date(iso + "T00:00").toLocaleDateString(LOCALES[lang], { weekday: "long", day: "numeric", month: "long", year: "numeric" }); } catch { return iso; } };
  const parents = [f.father, f.mother].filter(Boolean).join(" · ");
  const verse = lib.find((x) => x.id === verseId);
  const prog = f.lines.split("\n").map((x) => x.trim()).filter(Boolean).slice(0, 12);
  const mm = S.mm;

  return (
    <div className="space-y-4">
      <div><p className="deva text-maroon text-lg">दस्तावेज़ निर्माण</p><h1 className="font-cinzel text-2xl text-maroon">Document studio</h1>
        <p className="text-sm text-stone-600 mt-1">Nine card types in 10 languages, with themes, sizes, borders, photo and editable wording. Details from your latest report fill in automatically; your edits are saved on this device.</p></div>
      <div className="flex flex-wrap gap-2" role="tablist" aria-label="Document type">{DOCS.map(([id, l]) => (
        <button key={id} role="tab" aria-selected={doc === id} onClick={() => setDoc(id)} className={`rounded-full border px-3 py-1.5 text-sm ${doc === id ? "bg-maroon text-white border-maroon" : "border-gold bg-white/70 text-maroon"}`}>{l}</button>))}</div>
      <div className="grid lg:grid-cols-2 gap-6 items-start">
        <div className="card p-4 grid gap-3">
          <div className="grid sm:grid-cols-2 gap-3">
            <div><label className="label" htmlFor="lg">Language</label><select id="lg" className="input" value={lang} onChange={(e) => setLang(e.target.value as Lang)}>{LANGS.map((l) => <option key={l} value={l}>{LANG_NAMES[l]}</option>)}</select></div>
            <div><label className="label" htmlFor="lg2">Second language (small line)</label><select id="lg2" className="input" value={lang2} onChange={(e) => setLang2(e.target.value)}><option value="">None</option>{LANGS.filter((l) => l !== lang).map((l) => <option key={l} value={l}>{LANG_NAMES[l]}</option>)}</select></div>
          </div>
          {rep.names.length > 0 && ["namecard", "certificate", "invite", "announce", "poster", "thanks"].includes(doc) && (
            <div><label className="label" htmlFor="pick">Pick from your recommended names</label>
              <select id="pick" className="input" defaultValue="" onChange={(e) => pickName(e.target.value)}><option value="">Choose…</option>{rep.names.slice(0, 40).map((n: any, i: number) => <option key={i} value={i}>{n.name_en} ({n.name_sa}) · {n.meaning}</option>)}</select></div>)}
          {field("baby", "Baby’s name (any script)")}
          {["namecard", "certificate", "poster"].includes(doc) && field("baby_sa", "Name in another script (optional)")}
          {doc === "namecard" && <>{field("meaning", "Meaning")}{field("namaank", "Name number (optional)")}</>}
          {["certificate", "announce", "janma"].includes(doc) && <>{field("dob", "Date of birth", "date")}{field("tob", "Time of birth", "time")}{field("place", "Birthplace")}</>}
          {["certificate", "announce", "thanks"].includes(doc) && <>{field("father", "Father’s name")}{field("mother", "Mother’s name")}</>}
          {["certificate", "janma"].includes(doc) && <>{field("nak", "Nakshatra and pada")}{field("rashi", "Moon Rashi")}{field("akshara", "Janma Akshara")}</>}
          {doc === "janma" && <>{field("lagna", "Lagna")}{field("tithi", "Tithi")}{field("vara", "Weekday")}</>}
          {["invite", "program"].includes(doc) && <>{field("date", "Ceremony date", "date")}{field("time", "Time", "time")}{field("venue", "Venue")}{field("host", "Hosted by")}</>}
          {doc === "thanks" && field("host", "From (family name)")}
          {doc === "program" && <div><label className="label" htmlFor="f-lines">Programme items (one per line, up to 12)</label><textarea id="f-lines" className="input" rows={6} placeholder={"09:00 Ganesh puja\n10:00 Naming ritual\n11:30 Blessings\n12:30 Lunch"} value={f.lines} onChange={set("lines")} /></div>}
          {doc === "blessing" && <div><label className="label" htmlFor="vs">Verse from the Sacred Library</label><select id="vs" className="input" value={verseId} onChange={(e) => setVerseId(e.target.value)}>{lib.length ? lib.map((x) => <option key={x.id} value={x.id}>{x.title} · {x.source}</option>) : <option value={verseId}>Loading…</option>}</select></div>}
          {field("heading", "Custom heading (replaces the standard one)")}
          <div><label className="label" htmlFor="f-note">Message (optional)</label><textarea id="f-note" className="input" rows={3} value={f.note} onChange={set("note")} /></div>
          <details className="rounded-md border border-gold/70 p-3 text-sm" open><summary className="cursor-pointer text-maroon font-medium">Design options</summary>
            <div className="grid sm:grid-cols-2 gap-3 mt-3">
              <div><label className="label" htmlFor="th">Colour theme</label><select id="th" className="input" value={theme} onChange={(e) => setTheme(e.target.value)}>{Object.entries(THEMES).map(([k2, v]) => <option key={k2} value={k2}>{v.label}</option>)}</select></div>
              <div><label className="label" htmlFor="sz">Size</label><select id="sz" className="input" value={size} onChange={(e) => setSize(e.target.value)}>{Object.entries(SIZES).map(([k2, v]) => <option key={k2} value={k2}>{v.label}</option>)}</select></div>
              <div><label className="label" htmlFor="bd">Border</label><select id="bd" className="input" value={border} onChange={(e) => setBorder(e.target.value)}>{BORDERS.map((b) => <option key={b} value={b}>{b}</option>)}</select></div>
              <div><label className="label" htmlFor="or">Ornament</label><select id="or" className="input" value={orn} onChange={(e) => setOrn(e.target.value)}>{ORNS.map((o) => <option key={o} value={o}>{o || "None"}</option>)}</select></div>
              <div><label className="label" htmlFor="iv">Opening line</label><input id="iv" list="invs" className="input" value={inv} onChange={(e) => setInv(e.target.value)} /><datalist id="invs"><option value="श्री गणेशाय नमः" /><option value="ॐ" /><option value="॥ श्री ॥" /><option value="ॐ नमः शिवाय" /><option value="Blessed be this day" /></datalist></div>
              <label className="flex items-center gap-2 sm:mt-7"><input type="checkbox" className="h-5 w-5 accent-[#800000]" checked={mandala} onChange={(e) => setMandala(e.target.checked)} /> Mandala watermark</label>
              <div><label className="label" htmlFor="ns">Name size: {ns}%</label><input id="ns" type="range" min={60} max={150} step={5} className="w-full accent-[#800000]" value={ns} onChange={(e) => setNs(Number(e.target.value))} /></div>
              <div><label className="label" htmlFor="ts">Text size: {ts}%</label><input id="ts" type="range" min={70} max={140} step={5} className="w-full accent-[#800000]" value={ts} onChange={(e) => setTs(Number(e.target.value))} /></div>
            </div>
            <div className="flex flex-wrap items-center gap-2 mt-3">
              <label className="btn-alt cursor-pointer"><Upload size={16} /> {photo ? "Change photo" : "Add photo"}<input type="file" accept="image/*" className="sr-only" onChange={onPhoto} /></label>
              {photo && <button type="button" className="btn-alt" onClick={() => setPhoto("")}><X size={16} /> Remove photo</button>}
              <button type="button" className="btn-alt" onClick={reset}><RotateCcw size={16} /> Clear fields</button></div>
            <p className="text-xs text-stone-600 mt-2">Photos stay on your device; they are never uploaded.</p>
            {msg && <p role="alert" className="text-red-700 text-sm mt-1">{msg}</p>}
          </details>
          <details className="rounded-md border border-gold/70 p-3 text-sm"><summary className="cursor-pointer text-maroon font-medium">Edit wording ({LANG_NAMES[lang]})</summary>
            <p className="text-xs text-stone-600 my-2">Standard wording is provided for each language. Please have a native speaker review it, and edit any line here to suit your family.</p>
            <div className="grid gap-2">{(KEYS_BY_DOC[doc] || []).map((key) => (
              <div key={key}><label className="label" htmlFor={`w-${key}`}>{STR[key]?.en}</label>
                <input id={`w-${key}`} className="input" value={tr(key)} onChange={(e) => setOv((p) => ({ ...p, [`${lang}:${key}`]: e.target.value }))} /></div>))}</div>
            <button type="button" className="btn-alt mt-2" onClick={() => setOv((p) => Object.fromEntries(Object.entries(p).filter(([kk]) => !kk.startsWith(lang + ":"))))}><RotateCcw size={16} /> Restore standard wording</button>
          </details>
        </div>

        <div>
          <div ref={box} className="w-full"><div style={{ width: S.w * k, height: S.h * k, margin: "0 auto", overflow: exp ? "visible" : "hidden" }}><div style={{ width: S.w, transform: `scale(${k})`, transformOrigin: "top left" }}>
            <div ref={el} style={{ position: "relative", width: S.w, height: S.h, background: T.bg, border: border === "none" ? "none" : `10px ${border} ${T.border}`, outline: border === "none" ? "none" : `2px solid ${T.accent}`, outlineOffset: -6, boxSizing: "border-box", padding: px(compact ? 4 : 6), display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", textAlign: "center", color: theme === "night" ? "#F3E9D2" : "#3b1d12", overflow: "hidden", fontFamily: FONTS[lang] }}>
              {mandala && <svg viewBox="-100 -100 200 200" aria-hidden style={{ position: "absolute", width: "78%", left: "11%", top: "50%", transform: "translateY(-50%)", opacity: 0.1, pointerEvents: "none" }} fill="none" stroke={T.accent}>
                {Array.from({ length: 16 }, (_, i) => <ellipse key={i} cx="0" cy="-58" rx="9" ry="26" transform={`rotate(${i * 22.5})`} strokeWidth="1.6" />)}<circle r="90" strokeWidth="1.4" /><circle r="30" strokeWidth="1.4" /></svg>}
              <div style={{ position: "relative", display: "flex", flexDirection: "column", alignItems: "center", width: "100%" }}>
                {inv && <p style={{ ...fs(5), color: T.accent, fontFamily: FONTS.sa }}>{inv}</p>}
                {photo ? <img src={photo} alt="" style={{ width: px(compact ? 15 : 23), height: px(compact ? 15 : 23), borderRadius: "50%", objectFit: "cover", border: `3px solid ${T.border}`, margin: `${px(1.4)} 0` }} />
                  : orn ? <p style={{ ...fs(6), color: T.border, margin: `${px(1.1)} 0`, fontFamily: FONTS.sa }} aria-hidden>{orn}</p> : null}

                {doc === "invite" && <>{heading("h_invite", 9)}{nameBlock()}{line(tr("invite_line"), 4.2, { marginTop: px(1.5) })}
                  {line(f.date ? `${fmtDate(f.date)}${f.time ? ` · ${f.time}` : ""}` : "", 4.2, { marginTop: px(1.5) })}{f.venue ? line(`${tr("venue")}: ${f.venue}`, 4.2) : null}
                  {f.host ? line(`${tr("with_love")}, ${f.host}`, 4, { marginTop: px(2.5) }) : null}</>}

                {doc === "certificate" && <>{heading("h_cert", 8)}{line(tr("cert_this"), 3.9, { marginTop: px(2) })}{nameBlock()}
                  {f.baby_sa && <p style={{ ...fs(6.5, true), color: T.accent, fontFamily: isLatin(f.baby_sa) ? FONTS.en : FONTS[lang] }}>{f.baby_sa}</p>}
                  {kv("born_on", `${fmtDate(f.dob)}${f.tob ? `, ${f.tob}` : ""}`)}{kv("birthplace", f.place)}{kv("parents", parents)}
                  <div style={{ marginTop: px(2) }}>{kv("nakshatra", f.nak)}{kv("rashi", f.rashi)}{kv("akshara", f.akshara)}</div></>}

                {doc === "announce" && <>{heading("h_announce", 7)}{nameBlock(10)}{kv("born_on", `${fmtDate(f.dob)}${f.tob ? `, ${f.tob}` : ""}`, 4.2)}{line(f.place, 4.2)}
                  {parents ? line(`${tr("proud")}: ${parents}`, 4, { marginTop: px(2.5) }) : null}</>}

                {doc === "namecard" && <>{heading("h_namecard", 5.5)}
                  {f.baby_sa && <p style={{ ...fs(12, true), color: T.accent, margin: px(1.2), lineHeight: 1.2, fontFamily: isLatin(f.baby_sa) ? FONTS.en : FONTS[lang] }}>{f.baby_sa}</p>}{nameBlock(f.baby_sa ? 7 : 11)}
                  {line(f.meaning ? `“${f.meaning}”` : "", 4.6, { fontStyle: "italic", marginTop: px(2) })}{f.namaank ? line(`${tr("name_number")}: ${f.namaank}`, 3.9, { marginTop: px(2) }) : null}</>}

                {doc === "janma" && <>{heading("h_janma", 7.5)}{nameBlock(8)}{kv("born_on", `${f.dob}${f.tob ? ` · ${f.tob}` : ""}${f.place ? ` · ${f.place}` : ""}`, 3.6)}
                  <div style={{ marginTop: px(2.5), lineHeight: 1.65 }}>{kv("nakshatra", f.nak)}{kv("rashi", f.rashi)}{kv("lagna", f.lagna)}{kv("akshara", f.akshara)}{kv("tithi", f.tithi)}{kv("weekday", f.vara)}</div></>}

                {doc === "thanks" && <>{heading("h_thanks", 9)}{line(tr("thanks_line"), 4, { marginTop: px(2) })}{nameBlock(9)}{line(parents, 3.9, { marginTop: px(1.5) })}{f.host ? line(`— ${f.host}`, 4, { marginTop: px(1.5) }) : null}</>}

                {doc === "program" && <>{heading("h_program", 8)}{nameBlock(7)}{line(f.date ? fmtDate(f.date) : "", 4)}{line(f.venue, 3.9)}
                  <div style={{ marginTop: px(2.5), lineHeight: 1.7, ...fs(4.1) }}>{prog.length ? prog.map((x, i) => <p key={i}>{x}</p>) : <p style={{ opacity: 0.5 }}>—</p>}</div>{f.host ? line(f.host, 3.9, { marginTop: px(2) }) : null}</>}

                {doc === "blessing" && <>{heading("h_blessing", 8)}
                  {verse ? <><p style={{ ...fs(5.4), color: T.accent, margin: `${px(2)} 0 ${px(1)}`, lineHeight: 1.5, fontFamily: FONTS.sa }}>{verse.text_sa}</p>
                    <p style={{ ...fs(3.3), fontStyle: "italic", fontFamily: FONTS.en }}>{verse.iast}</p>{line(verse.meaning, 3.5, { marginTop: px(1.5) })}{line(verse.source, 2.8, { opacity: 0.7, marginTop: px(1) })}</>
                    : <p style={fs(4)}>Loading verse…</p>}{f.baby ? nameBlock(6) : null}</>}

                {doc === "poster" && <>{heading("h_poster", 6)}{nameBlock(16)}
                  {f.baby_sa && <p style={{ ...fs(9, true), color: T.accent, fontFamily: isLatin(f.baby_sa) ? FONTS.en : FONTS[lang] }}>{f.baby_sa}</p>}</>}

                {f.note && <p style={{ ...fs(3.7), marginTop: px(3.5), fontStyle: "italic", maxWidth: "88%" }}>{f.note}</p>}
                <p style={{ ...fs(2.2), marginTop: px(3.5), opacity: 0.55, fontFamily: FONTS.en }}>Janma Patrika · Natwar Acharya</p>
              </div>
            </div></div></div></div>
          <div className="flex flex-wrap gap-2 justify-center mt-3">
            <button className="btn" onClick={() => run(async () => { if (el.current) await exportElementPDF(el.current, `${doc}-${lang}.pdf`, mm); })}><Download size={16} /> PDF</button>
            <button className="btn-alt" onClick={() => run(async () => { if (el.current) await exportPNG(el.current, `${doc}-${lang}.png`, 3); })}><Img size={16} /> PNG</button></div>
          <p className="text-xs text-stone-600 text-center mt-2">Preview is scaled to fit your screen; downloads use full quality.</p>
        </div>
      </div>
    </div>
  );
}
