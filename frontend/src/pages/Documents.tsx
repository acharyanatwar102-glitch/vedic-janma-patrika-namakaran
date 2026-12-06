import { useEffect, useRef, useState } from "react";
import { Download, Image as Img, RotateCcw, Upload, X } from "lucide-react";
import { exportElementPDF, exportPNG } from "../exporters";

type Doc = "invite" | "certificate" | "announce" | "namecard" | "janma" | "thanks";
const DOCS: [Doc, string][] = [["invite", "Namakaran invitation"], ["certificate", "Naming certificate"], ["announce", "Birth announcement"], ["namecard", "Name meaning card"], ["janma", "Janma summary card"], ["thanks", "Thank-you card"]];
const THEMES: Record<string, { label: string; border: string; accent: string; bg: string }> = {
  classic: { label: "Classic maroon & gold", border: "#D4AF37", accent: "#800000", bg: "radial-gradient(ellipse at center,#FFF8E7,#FDF5E6 60%,#F3E3C3)" },
  saffron: { label: "Saffron", border: "#FF9933", accent: "#B24A00", bg: "linear-gradient(#FFF7E8,#FFE9C4)" },
  green: { label: "Auspicious green", border: "#C9A227", accent: "#1B5E20", bg: "linear-gradient(#F4FAEC,#E3F1D3)" },
  blue: { label: "Royal blue", border: "#C9A227", accent: "#1A3A6B", bg: "linear-gradient(#F5F8FD,#E1EAF8)" },
  rose: { label: "Rose", border: "#C98BA0", accent: "#8E2C5A", bg: "linear-gradient(#FFF5F8,#FFE3EC)" },
};
const SIZES: Record<string, { label: string; w: number; h: number; mm: [number, number] }> = {
  a5: { label: "A5 portrait (print)", w: 560, h: 792, mm: [148, 210] },
  a4: { label: "A4 portrait (print)", w: 560, h: 792, mm: [210, 297] },
  square: { label: "Square (WhatsApp / Instagram)", w: 560, h: 560, mm: [148, 148] },
  landscape: { label: "A5 landscape", w: 792, h: 560, mm: [210, 148] },
};
const INVOCATIONS: [string, string][] = [["श्री गणेशाय नमः", "श्री गणेशाय नमः"], ["ॐ", "ॐ"], ["॥ श्री ॥", "॥ श्री ॥"], ["", "None"]];
const EMPTY = { baby: "", baby_sa: "", meaning: "", namaank: "", father: "", mother: "", host: "", dob: "", tob: "", place: "", date: "", time: "", venue: "", note: "", nak: "", rashi: "", lagna: "", akshara: "", tithi: "", vara: "", heading: "" };
type F = typeof EMPTY;

function fromReport(): { f: Partial<F>; names: any[] } {
  try {
    const d = JSON.parse(sessionStorage.getItem("vjp_result") || "null"); if (!d) return { f: {}, names: [] };
    const a = d.astro, p = a.panchang;
    return { names: d.naming || [], f: { baby: d.child_name || "", dob: a.input.local.slice(0, 10), tob: a.input.local.slice(11, 16), place: d.place || "",
      nak: `${a.moon.nakshatra.en} (${a.moon.nakshatra.sa}) · pada ${a.moon.pada}`, rashi: `${a.moon.rashi.en} (${a.moon.rashi.sa})`, lagna: `${a.lagna.rashi.en} (${a.lagna.rashi.sa})`,
      akshara: a.moon.janma_akshara.sa, tithi: `${p.tithi.paksha_en} ${p.tithi.en}`, vara: p.vara.en } };
  } catch { return { f: {}, names: [] }; }
}
function loadDraft() { try { return JSON.parse(localStorage.getItem("vjp_doc_draft") || "null"); } catch { return null; } }
const px = (n: number) => `${Math.round(n * 5.6 * 100) / 100}px`;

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
  const [theme, setTheme] = useState<string>(draft?.theme || "classic"); const [size, setSize] = useState<string>(draft?.size || "a5");
  const [inv, setInv] = useState<string>(draft?.inv ?? "श्री गणेशाय नमः"); const [ns, setNs] = useState<number>(draft?.ns || 100);
  const [f, setF] = useState<F>({ ...EMPTY, ...rep.f, ...(draft?.f || {}) });
  const [photo, setPhoto] = useState<string>(""); const [msg, setMsg] = useState("");
  const el = useRef<HTMLDivElement>(null); const box = useRef<HTMLDivElement>(null);
  const [boxW, setBoxW] = useState(560); const [exp, setExp] = useState(false);
  const T = THEMES[theme] || THEMES.classic; const S = SIZES[size] || SIZES.a5;

  useEffect(() => { try { localStorage.setItem("vjp_doc_draft", JSON.stringify({ doc, theme, size, inv, ns, f })); } catch {} }, [doc, theme, size, inv, ns, f]);
  useEffect(() => { const g = () => { const w = box.current?.clientWidth; if (w) setBoxW(w); }; g(); window.addEventListener("resize", g); return () => window.removeEventListener("resize", g); }, []);
  const k = exp ? 1 : Math.min(1, boxW / S.w);
  async function run(fn: () => Promise<void>) { setExp(true); await new Promise<void>((r) => requestAnimationFrame(() => requestAnimationFrame(() => r()))); try { await fn(); } finally { setExp(false); } }

  const set = (key: keyof F) => (e: { target: { value: string } }) => setF((prev) => ({ ...prev, [key]: e.target.value }));
  // NOTE: rendered by calling field(...) (not as <Field/>): a component defined inside render would remount on every keystroke and steal focus.
  const field = (key: keyof F, label: string, type = "text") => (
    <div key={key}><label className="label" htmlFor={`f-${key}`}>{label}</label><input id={`f-${key}`} type={type} className="input" value={f[key]} onChange={set(key)} /></div>);
  async function onPhoto(e: any) {
    const file: File | undefined = e.target.files?.[0]; if (!file) return;
    if (file.size > 8 * 1024 * 1024) { setMsg("Please choose an image under 8 MB."); return; }
    try { setPhoto(await resizePhoto(file)); setMsg(""); } catch (er: any) { setMsg(er.message); }
  }
  function pickName(i: string) {
    const n = rep.names[Number(i)]; if (!n) return;
    setF((p) => ({ ...p, baby: n.name_en, baby_sa: n.name_sa, meaning: n.meaning, namaank: n.namaank ? String(n.namaank) : "" }));
  }
  const reset = () => { if (confirm("Clear all fields of this document?")) { setF({ ...EMPTY }); setPhoto(""); } };

  const fs = (n: number, scaleName = false) => ({ fontSize: px(n * (scaleName ? ns / 100 : 1)) });
  const line = (text: string, n = 4, extra: any = {}) => (text ? <p style={{ ...fs(n), ...extra }}>{text}</p> : null);
  const nameBlock = (n = 9) => <p className="font-cinzel" style={{ ...fs(n, true), color: T.accent, margin: px(2), lineHeight: 1.15 }}>{f.baby || "Baby’s name"}</p>;
  const parents = [f.father, f.mother].filter(Boolean).join(" and ");

  return (
    <div className="space-y-4">
      <div><p className="deva text-maroon text-lg">दस्तावेज़ निर्माण</p><h1 className="font-cinzel text-2xl text-maroon">Document studio</h1>
        <p className="text-sm text-stone-600 mt-1">Create printable cards as PDF or PNG. Details from your latest report fill in automatically; your edits are saved on this device.</p></div>
      <div className="flex flex-wrap gap-2" role="tablist" aria-label="Document type">{DOCS.map(([id, l]) => (
        <button key={id} role="tab" aria-selected={doc === id} onClick={() => setDoc(id)} className={`rounded-full border px-4 py-2 text-sm ${doc === id ? "bg-maroon text-white border-maroon" : "border-gold bg-white/70 text-maroon"}`}>{l}</button>))}</div>
      <div className="grid lg:grid-cols-2 gap-6 items-start">
        <div className="card p-4 grid gap-3">
          {rep.names.length > 0 && (doc === "namecard" || doc === "certificate" || doc === "invite" || doc === "announce") && (
            <div><label className="label" htmlFor="pick">Pick from your recommended names</label>
              <select id="pick" className="input" defaultValue="" onChange={(e) => pickName(e.target.value)}><option value="">Choose…</option>{rep.names.slice(0, 40).map((n: any, i: number) => <option key={i} value={i}>{n.name_en} ({n.name_sa}) · {n.meaning}</option>)}</select></div>)}
          {field("baby", "Baby’s name")}
          {(doc === "namecard" || doc === "certificate") && field("baby_sa", "Name in Devanagari (optional)")}
          {doc === "namecard" && <>{field("meaning", "Meaning")}{field("namaank", "Name number (optional)")}</>}
          {(doc === "certificate" || doc === "announce" || doc === "janma") && <>{field("dob", "Date of birth", "date")}{field("tob", "Time of birth", "time")}{field("place", "Birthplace")}</>}
          {(doc === "certificate" || doc === "announce" || doc === "thanks") && <>{field("father", "Father’s name")}{field("mother", "Mother’s name")}</>}
          {(doc === "certificate" || doc === "janma") && <>{field("nak", "Nakshatra and pada")}{field("rashi", "Moon Rashi")}{field("akshara", "Janma Akshara")}</>}
          {doc === "janma" && <>{field("lagna", "Lagna")}{field("tithi", "Tithi")}{field("vara", "Weekday")}</>}
          {doc === "invite" && <>{field("date", "Ceremony date", "date")}{field("time", "Time", "time")}{field("venue", "Venue")}{field("host", "Hosted by")}</>}
          {doc === "thanks" && field("host", "From (family name)")}
          {field("heading", "Custom heading (optional)")}
          <div><label className="label" htmlFor="f-note">Message (optional)</label><textarea id="f-note" className="input" rows={3} value={f.note} onChange={set("note")} /></div>
          <details className="rounded-md border border-gold/70 p-3 text-sm" open><summary className="cursor-pointer text-maroon font-medium">Design options</summary>
            <div className="grid sm:grid-cols-2 gap-3 mt-3">
              <div><label className="label" htmlFor="th">Colour theme</label><select id="th" className="input" value={theme} onChange={(e) => setTheme(e.target.value)}>{Object.entries(THEMES).map(([k2, v]) => <option key={k2} value={k2}>{v.label}</option>)}</select></div>
              <div><label className="label" htmlFor="sz">Size</label><select id="sz" className="input" value={size} onChange={(e) => setSize(e.target.value)}>{Object.entries(SIZES).map(([k2, v]) => <option key={k2} value={k2}>{v.label}</option>)}</select></div>
              <div><label className="label" htmlFor="iv">Opening line</label><select id="iv" className="input" value={inv} onChange={(e) => setInv(e.target.value)}>{INVOCATIONS.map(([v, l]) => <option key={l} value={v}>{l}</option>)}</select></div>
              <div><label className="label" htmlFor="ns">Name size: {ns}%</label><input id="ns" type="range" min={70} max={140} step={5} className="w-full accent-[#800000]" value={ns} onChange={(e) => setNs(Number(e.target.value))} /></div>
            </div>
            <div className="flex flex-wrap items-center gap-2 mt-3">
              <label className="btn-alt cursor-pointer"><Upload size={16} /> {photo ? "Change photo" : "Add photo"}<input type="file" accept="image/*" className="sr-only" onChange={onPhoto} /></label>
              {photo && <button type="button" className="btn-alt" onClick={() => setPhoto("")}><X size={16} /> Remove photo</button>}
              <button type="button" className="btn-alt" onClick={reset}><RotateCcw size={16} /> Clear fields</button></div>
            <p className="text-xs text-stone-600 mt-2">Photos stay on your device; they are never uploaded.</p>
            {msg && <p role="alert" className="text-red-700 text-sm mt-1">{msg}</p>}
          </details>
        </div>
        <div>
          <div ref={box} className="w-full"><div style={{ width: S.w * k, height: S.h * k, margin: "0 auto", overflow: exp ? "visible" : "hidden" }}><div style={{ width: S.w, transform: `scale(${k})`, transformOrigin: "top left" }}>
            <div ref={el} style={{ width: S.w, height: S.h, background: T.bg, border: `10px double ${T.border}`, outline: `2px solid ${T.accent}`, outlineOffset: -6, boxSizing: "border-box", padding: px(6), display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", textAlign: "center", color: "#3b1d12", overflow: "hidden" }}>
              {inv && <p className="deva" style={{ ...fs(5), color: T.accent }}>{inv}</p>}
              {photo ? <img src={photo} alt="" style={{ width: px(size === "square" || size === "landscape" ? 17 : 24), height: px(size === "square" || size === "landscape" ? 17 : 24), borderRadius: "50%", objectFit: "cover", border: `3px solid ${T.border}`, margin: `${px(1.5)} 0` }} />
                : <p style={{ ...fs(6), color: T.border, margin: `${px(1.2)} 0` }} aria-hidden>❖</p>}
              {doc === "invite" && <>
                <p className="deva" style={{ ...fs(f.heading ? 6 : 9), color: T.accent, fontWeight: 700 }}>{f.heading || "नामकरण संस्कार"}</p>
                {line("You are warmly invited to the naming ceremony of", 4, { marginTop: px(3) })}{nameBlock()}
                {line(f.date ? new Date(f.date + "T00:00").toDateString() + (f.time ? ` · ${f.time}` : "") : "Date and time", 4.2)}{line(f.venue || "Venue", 4.2)}{line(f.host ? `With love, ${f.host}` : "", 4, { marginTop: px(3) })}</>}
              {doc === "certificate" && <>
                <p className="deva" style={{ ...fs(f.heading ? 6 : 8), color: T.accent, fontWeight: 700 }}>{f.heading || "नामकरण प्रमाण पत्र"}</p>{!f.heading && <p className="font-cinzel" style={fs(4.5)}>Certificate of Naming</p>}
                {line("This is to record that the child", 4, { marginTop: px(3) })}{nameBlock()}
                {f.baby_sa && <p className="deva" style={{ ...fs(7, true), color: T.accent }}>{f.baby_sa}</p>}
                {line(`born on ${f.dob || "—"}${f.tob ? ` at ${f.tob}` : ""}${f.place ? `, ${f.place}` : ""}`, 3.8)}{line(parents ? `to ${parents}` : "", 3.8)}
                {line(`Nakshatra ${f.nak || "—"} · Rashi ${f.rashi || "—"}`, 3.8, { marginTop: px(2.5) })}<p style={fs(3.8)}>Janma Akshara <span className="deva">{f.akshara || "—"}</span></p></>}
              {doc === "announce" && <>
                <p className="font-cinzel" style={{ ...fs(f.heading ? 6 : 7), color: T.accent }}>{f.heading || "Welcome, little one"}</p>{nameBlock(10)}
                {line(`born on ${f.dob || "—"}${f.tob ? ` at ${f.tob}` : ""}`, 4.2)}{line(f.place, 4.2)}{line(parents ? `Proud parents: ${parents}` : "", 4, { marginTop: px(3) })}</>}
              {doc === "namecard" && <>
                <p className="font-cinzel" style={{ ...fs(f.heading ? 6 : 4.5), color: T.accent }}>{f.heading || "The meaning of a name"}</p>
                <p className="deva" style={{ ...fs(12, true), color: T.accent, margin: px(1.5), lineHeight: 1.2 }}>{f.baby_sa || "नाम"}</p>{nameBlock(7)}
                {line(f.meaning ? `“${f.meaning}”` : "Meaning", 4.5, { fontStyle: "italic", marginTop: px(2) })}{line(f.namaank ? `Name number ${f.namaank}` : "", 3.8, { marginTop: px(2) })}</>}
              {doc === "janma" && <>
                <p className="deva" style={{ ...fs(f.heading ? 6 : 8), color: T.accent, fontWeight: 700 }}>{f.heading || "जन्म पत्रिका सार"}</p>{nameBlock(8)}
                {line(`${f.dob || "—"}${f.tob ? ` · ${f.tob}` : ""}${f.place ? ` · ${f.place}` : ""}`, 3.8)}
                <div style={{ ...fs(3.8), marginTop: px(3), lineHeight: 1.7 }}><p>Nakshatra: {f.nak || "—"}</p><p>Moon Rashi: {f.rashi || "—"}</p><p>Lagna: {f.lagna || "—"}</p>
                  <p>Janma Akshara: <span className="deva">{f.akshara || "—"}</span></p>{(f.tithi || f.vara) && <p>{[f.vara, f.tithi].filter(Boolean).join(" · ")}</p>}</div></>}
              {doc === "thanks" && <>
                <p className="font-cinzel" style={{ ...fs(f.heading ? 6 : 8), color: T.accent }}>{f.heading || "Thank you"}</p>
                {line("for your blessings and love for", 4, { marginTop: px(3) })}{nameBlock(9)}{line(parents ? `${parents}` : "", 3.8, { marginTop: px(2) })}{line(f.host ? `— ${f.host}` : "", 4, { marginTop: px(2) })}</>}
              {f.note && <p style={{ ...fs(3.6), marginTop: px(4), fontStyle: "italic", maxWidth: "88%" }}>{f.note}</p>}
              <p style={{ ...fs(2.2), marginTop: px(4), opacity: 0.55 }}>Janma Patrika · Natwar Acharya</p>
            </div></div></div></div>
          <div className="flex flex-wrap gap-2 justify-center mt-3">
            <button className="btn" onClick={() => run(async () => { if (el.current) await exportElementPDF(el.current, `${doc}.pdf`, S.mm); })}><Download size={16} /> PDF</button>
            <button className="btn-alt" onClick={() => run(async () => { if (el.current) await exportPNG(el.current, `${doc}.png`, 3); })}><Img size={16} /> PNG</button></div>
        </div>
      </div>
    </div>
  );
}
