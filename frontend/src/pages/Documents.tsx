import { useEffect, useRef, useState } from "react";
import { Download, Image as Img } from "lucide-react";
import { exportElementPDF, exportPNG } from "../exporters";

type Doc = "invite" | "certificate" | "announce";
function prefill() {
  try {
    const d = JSON.parse(sessionStorage.getItem("vjp_result") || "null"); if (!d) return {};
    const a = d.astro;
    return { baby: d.child_name || "", dob: a.input.local.slice(0, 10), place: d.place || "", nak: `${a.moon.nakshatra.en} (${a.moon.nakshatra.sa}) · pada ${a.moon.pada}`, rashi: `${a.moon.rashi.en} (${a.moon.rashi.sa})`, akshara: a.moon.janma_akshara.sa };
  } catch { return {}; }
}
const round = (n: number) => Math.round(n * 100) / 100;
const Frame = ({ children }: { children: React.ReactNode }) => (
  <div style={{ width: 560, height: 792, background: "radial-gradient(ellipse at center,#FFF8E7,#FDF5E6 60%,#F3E3C3)", border: "10px double #D4AF37", outline: "2px solid #800000", outlineOffset: -6, boxSizing: "border-box", padding: "7%", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", textAlign: "center", color: "#3b1d12" }}>{children}</div>
);

export default function Documents() {
  const p: any = prefill();
  const [doc, setDoc] = useState<Doc>("invite");
  const [f, setF] = useState({ baby: p.baby || "", father: "", mother: "", host: "", dob: p.dob || "", place: p.place || "", date: "", time: "", venue: "", note: "", nak: p.nak || "", rashi: p.rashi || "", akshara: p.akshara || "" });
  const set = (k: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => setF({ ...f, [k]: e.target.value });
  const el = useRef<HTMLDivElement>(null);
  const box = useRef<HTMLDivElement>(null);
  const [sc, setSc] = useState(1); const [exp, setExp] = useState(false);
  useEffect(() => { const f = () => { const w = box.current?.clientWidth; if (w) setSc(Math.min(1, w / 560)); }; f(); window.addEventListener("resize", f); return () => window.removeEventListener("resize", f); }, []);
  const k = exp ? 1 : sc;
  async function run(fn: () => Promise<void>) { setExp(true); await new Promise<void>((r) => requestAnimationFrame(() => requestAnimationFrame(() => r()))); try { await fn(); } finally { setExp(false); } }
  const Field = ({ k, label, type = "text" }: { k: keyof typeof f; label: string; type?: string }) => (
    <div><label className="label" htmlFor={`f-${k}`}>{label}</label><input id={`f-${k}`} type={type} className="input" value={f[k]} onChange={set(k)} /></div>);
  const size = (n: number) => ({ fontSize: `${round(n * 5.6)}px` });
  return (
    <div className="space-y-4">
      <div><p className="deva text-maroon text-lg">दस्तावेज़ निर्माण</p><h1 className="font-cinzel text-2xl text-maroon">Document studio</h1>
        <p className="text-sm text-stone-600 mt-1">Create a printable A5 card as PDF or PNG. If you generated a report in this session, its details are filled in for you.</p></div>
      <div className="flex flex-wrap gap-2" role="tablist">{([["invite", "Namakaran invitation"], ["certificate", "Naming certificate"], ["announce", "Birth announcement"]] as [Doc, string][]).map(([k, l]) => (
        <button key={k} role="tab" aria-selected={doc === k} onClick={() => setDoc(k)} className={`rounded-full border px-4 py-2 text-sm ${doc === k ? "bg-maroon text-white border-maroon" : "border-gold bg-white/70 text-maroon"}`}>{l}</button>))}</div>
      <div className="grid lg:grid-cols-2 gap-6 items-start">
        <div className="card p-4 grid gap-3">
          <Field k="baby" label="Baby’s name" />
          {doc !== "invite" && <Field k="dob" label="Date of birth" type="date" />}
          {doc === "invite" && <><Field k="date" label="Ceremony date" type="date" /><Field k="time" label="Time" type="time" /><Field k="venue" label="Venue" /><Field k="host" label="Hosted by" /></>}
          {doc !== "invite" && <><Field k="father" label="Father’s name" /><Field k="mother" label="Mother’s name" /><Field k="place" label="Birthplace" /></>}
          {doc === "certificate" && <><Field k="nak" label="Nakshatra and pada" /><Field k="rashi" label="Rashi" /><Field k="akshara" label="Janma Akshara" /></>}
          <div><label className="label" htmlFor="f-note">Message (optional)</label><textarea id="f-note" className="input" rows={2} value={f.note} onChange={set("note")} /></div>
        </div>
        <div>
          <div ref={box} className="w-full"><div style={{ width: 560 * k, height: 792 * k, margin: "0 auto", overflow: exp ? "visible" : "hidden" }}><div style={{ width: 560, transform: `scale(${k})`, transformOrigin: "top left" }}><div ref={el}><Frame>
            <p className="deva" style={{ ...size(5), color: "#800000" }}>श्री गणेशाय नमः</p>
            <p style={{ ...size(8), color: "#D4AF37", margin: "11.2px 0" }} aria-hidden>❖</p>
            {doc === "invite" && <>
              <p className="deva" style={{ ...size(9), color: "#800000", fontWeight: 700 }}>नामकरण संस्कार</p>
              <p style={{ ...size(4.2), marginTop: "22.4px" }}>You are warmly invited to the naming ceremony of</p>
              <p className="font-cinzel" style={{ ...size(9), color: "#800000", margin: "16.8px 0" }}>{f.baby || "Baby’s name"}</p>
              <p style={size(4.2)}>{f.date ? new Date(f.date).toDateString() : "Date"}{f.time ? ` · ${f.time}` : ""}</p><p style={size(4.2)}>{f.venue || "Venue"}</p>
              {f.host && <p style={{ ...size(4), marginTop: "22.4px" }}>With love, {f.host}</p>}</>}
            {doc === "certificate" && <>
              <p className="deva" style={{ ...size(8), color: "#800000", fontWeight: 700 }}>नामकरण प्रमाण पत्र</p><p className="font-cinzel" style={size(4.5)}>Certificate of Naming</p>
              <p style={{ ...size(4), marginTop: "22.4px" }}>This is to record that the child</p>
              <p className="font-cinzel" style={{ ...size(9), color: "#800000", margin: "11.2px 0" }}>{f.baby || "Baby’s name"}</p>
              <p style={size(3.8)}>born on {f.dob || "—"}{f.place ? ` at ${f.place}` : ""}</p>
              {(f.father || f.mother) && <p style={size(3.8)}>to {[f.father, f.mother].filter(Boolean).join(" and ")}</p>}
              <p style={{ ...size(3.8), marginTop: "16.8px" }}>Nakshatra {f.nak || "—"} · Rashi {f.rashi || "—"}</p><p style={size(3.8)}>Janma Akshara <span className="deva">{f.akshara || "—"}</span></p></>}
            {doc === "announce" && <>
              <p className="font-cinzel" style={{ ...size(7), color: "#800000" }}>Welcome, little one</p>
              <p className="font-cinzel" style={{ ...size(10), color: "#800000", margin: "22.4px 0" }}>{f.baby || "Baby’s name"}</p>
              <p style={size(4.2)}>born on {f.dob || "—"}</p>{f.place && <p style={size(4.2)}>{f.place}</p>}
              {(f.father || f.mother) && <p style={{ ...size(4), marginTop: "22.4px" }}>Proud parents {[f.father, f.mother].filter(Boolean).join(" & ")}</p>}</>}
            {f.note && <p style={{ ...size(3.6), marginTop: "28.0px", fontStyle: "italic" }}>{f.note}</p>}
          </Frame></div></div></div></div>
          <div className="flex flex-wrap gap-2 justify-center mt-3">
            <button className="btn" onClick={() => run(async () => { if (el.current) await exportElementPDF(el.current, `${doc}.pdf`, "a5"); })}><Download size={16} /> PDF (A5)</button>
            <button className="btn-alt" onClick={() => run(async () => { if (el.current) await exportPNG(el.current, `${doc}.png`, 3); })}><Img size={16} /> PNG</button></div>
        </div>
      </div>
    </div>
  );
}
