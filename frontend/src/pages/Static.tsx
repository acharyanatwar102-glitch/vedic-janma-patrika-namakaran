import { useState } from "react";
import { api } from "../api";

function SelfTest() {
  const [r, setR] = useState<any>(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  async function run() { setBusy(true); setErr(""); try { setR(await api("/api/selftest")); } catch (e: any) { setErr(e.message); } finally { setBusy(false); } }
  return (
    <section className="card p-5 sm:p-6 space-y-3">
      <h2 className="font-cinzel text-xl text-maroon">Engine self-test</h2>
      <p className="text-sm text-stone-700">Checks the astronomy engine against standard J2000 reference values (ayanamsa, Sun, Moon and lunar node).</p>
      <button className="btn" onClick={run} disabled={busy}>{busy ? "Running…" : "Run self-test"}</button>
      {err && <p role="alert" className="text-red-700 text-sm">{err}</p>}
      {r && <div className="text-sm"><p className={r.all_ok ? "text-green-800" : "text-red-700"}><b>{r.all_ok ? "All checks passed" : "Some checks failed"}</b> · {r.ephemeris}</p>
        <ul className="mt-1 space-y-1">{r.checks.map((c: any) => <li key={c.name}>{c.ok ? "✓" : "✗"} {c.name}: got {c.got}, expected {c.expected} (±{c.tolerance})</li>)}</ul>
        <p className="text-xs text-stone-600 mt-2">{r.note}</p></div>}
    </section>
  );
}

export function About() {
  return (
    <article className="max-w-3xl mx-auto space-y-6">
      <section className="card p-5 sm:p-6">
        <div className="flex items-center gap-4">
          <div className="h-16 w-16 shrink-0 rounded-full bg-maroon text-gold grid place-items-center font-cinzel text-2xl" aria-hidden>NA</div>
          <div><p className="text-sm text-stone-600">Designed and developed by</p><h1 className="font-cinzel text-2xl text-maroon">Natwar Acharya</h1></div>
        </div>
        <p className="mt-4 text-stone-700">
          Natwar Acharya built Vedic Janma Patrika &amp; Namakaran AI to help families prepare a traditional, Sanskrit-first birth report and choose a name that begins with the correct Janma Akshara, without needing to understand technical terms like latitude and longitude.
        </p>
        <p className="mt-3 text-stone-700">
          The project combines classical Vedic calendar knowledge with modern, openly documented astronomy (Swiss Ephemeris), and is built to stay free, private and easy to use on any phone.
        </p>
        <p className="mt-3 text-sm text-stone-600">Feedback and corrections from scholars and priests are welcome and help improve the verified content.</p>
      </section>
      <SelfTest />
      <section className="card p-5 sm:p-6 space-y-3">
        <h2 className="font-cinzel text-xl text-maroon">About the calculations</h2>
        <p>Positions are computed with the Swiss Ephemeris using the sidereal zodiac and Lahiri (Chitra Paksha) ayanamsa. Local birth time is converted to UTC using historical timezone data. The Vedic day starts at local sunrise.</p>
        <p>Nakshatra, Gana, Nadi, Yoni, numerology and naming content are traditional cultural information, not scientifically proven predictions. Name meanings and Sanskrit texts show a verification status; items marked “unverified” should be checked with a scholar or priest before ceremonial use.</p>
        <p>Not implemented in this version: East Indian chart layout, Adhika/Kshaya masa, and verified deity artwork.</p>
      </section>
    </article>
  );
}
export function Privacy() {
  return (
    <article className="card max-w-3xl mx-auto p-5 sm:p-6 space-y-3">
      <h1 className="font-cinzel text-2xl text-maroon">Privacy</h1>
      <p>No account is needed. By default your birth details are used only to compute your report and are not stored. If you tick “Save a link to this report”, the calculated report is stored in our database and you receive a private delete key; use it on the report page to delete the data at any time.</p>
      <p>Place search sends your typed place name to OpenStreetMap Nominatim through our server. We do not use analytics or advertising trackers. Favorite names are kept only in your own browser.</p>
    </article>
  );
}
