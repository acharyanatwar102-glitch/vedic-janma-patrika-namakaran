import { Link } from "react-router-dom";

function Mandala() {
  const petals = Array.from({ length: 16 }, (_, i) => i * 22.5);
  return (
    <svg viewBox="-100 -100 200 200" aria-hidden className="mx-auto w-44 sm:w-60 h-auto drop-shadow" fill="none" stroke="#D4AF37">
      {petals.map((a) => <ellipse key={a} cx="0" cy="-58" rx="9" ry="26" transform={`rotate(${a})`} strokeWidth="1.4" />)}
      {petals.map((a) => <ellipse key={"i" + a} cx="0" cy="-34" rx="5" ry="14" transform={`rotate(${a + 11.25})`} stroke="#FF9933" strokeWidth="1.2" />)}
      <circle r="90" stroke="#800000" strokeWidth="1.5" /><circle r="12" fill="#800000" stroke="none" />
      <text y="6" textAnchor="middle" fontSize="16" fill="#FDF5E6" stroke="none" className="deva">ॐ</text>
    </svg>
  );
}

const features = [
  ["पञ्चाङ्ग", "Panchang", "Tithi, Nakshatra, Yoga, Karana, Vara, sunrise and moonrise for the exact birth place and time."],
  ["कुण्डली", "Kundli", "North and South Indian charts drawn from real calculated planetary positions."],
  ["नामकरण", "Namakaran", "Names matched to the Janma Akshara with a transparent, adjustable ranking."],
  ["दशा", "Vimshottari Dasha", "Mahadasha and Antardasha timeline calculated from the birth Moon."],
  ["नवांश", "Navamsa and Yogas", "D9 chart, planetary dignity, house lords and classical yogas."],
  ["शास्त्र", "Sacred Library", "Verses from the Vedas, Upanishads, Gita and stotras with transliteration, meaning and source."],
  ["वर्ग", "Divisional charts", "D2 to D12 charts, Chara Karakas, aspects, combustion, Hora and Ishta Kala."],
  ["वार्षिक पञ्चाङ्ग", "Yearly Panchang", "Enter any year and get the full Hindu calendar with festivals, Ekadashis, Sankrantis and Adhika months, computed by rule."],
  ["दस्तावेज़", "Document studio", "Printable invitation, naming certificate and birth announcement cards, plus a monthly Panchang PDF."],
  ["शुद्धता", "Accuracy checks", "Warns when the birth time is close to a Lagna or Pada change, compares ayanamsas, and offers an engine self-test."],
];
const steps = [["1", "Enter birth details", "Date, time and your city. No latitude or longitude needed."], ["2", "We calculate", "Swiss Ephemeris with Lahiri ayanamsa."], ["3", "Download", "A4 PDF, PNG, name cards and shareable summary."]];

export default function Home() {
  return (
    <div className="space-y-10">
      <section className="text-center rounded-2xl border border-gold/60 bg-white/50 px-4 py-8 sm:py-12 shadow-sm">
        <Mandala />
        <p className="deva text-2xl sm:text-3xl text-maroon mt-4">श्री गणेशाय नमः</p>
        <h1 className="font-cinzel text-[1.7rem] sm:text-5xl text-maroon mt-3 leading-tight">Vedic Janma Patrika<br className="sm:hidden" /> &amp; Namakaran</h1>
        <p className="max-w-2xl mx-auto mt-4 text-stone-700 text-[15px] sm:text-lg">A Sanskrit-first birth report for your baby: Panchang, Nakshatra and Pada, Janma Akshara, Kundli, numerology and name suggestions.</p>
        <div className="flex flex-wrap justify-center gap-2 mt-4 text-xs sm:text-sm">
          {["Swiss Ephemeris", "Lahiri Ayanamsa", "Sanskrit + English", "No sign-up"].map((t) => <span key={t} className="rounded-full border border-gold bg-parchment px-3 py-1 text-maroon">{t}</span>)}
        </div>
        <Link to="/create" className="btn mt-6 !px-8 text-lg w-full sm:w-auto">Create Janma Patrika</Link>
      </section>

      <section aria-labelledby="feat" className="text-left">
        <h2 id="feat" className="font-cinzel text-xl text-maroon text-center mb-4">What you get</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {features.map(([sa, en, d]) => (
            <div key={en} className="card p-5"><p className="deva text-xl text-maroon">{sa}</p><h3 className="font-cinzel text-maroon">{en}</h3><p className="text-sm mt-2 text-stone-700">{d}</p></div>))}
        </div>
      </section>

      <section aria-labelledby="how" className="text-left">
        <h2 id="how" className="font-cinzel text-xl text-maroon text-center mb-4">How it works</h2>
        <ol className="grid gap-3 sm:grid-cols-3">
          {steps.map(([n, t, d]) => (
            <li key={n} className="card p-4 flex gap-3 items-start">
              <span className="shrink-0 h-9 w-9 rounded-full bg-maroon text-gold grid place-items-center font-cinzel">{n}</span>
              <span><b className="text-maroon">{t}</b><br /><span className="text-sm text-stone-700">{d}</span></span>
            </li>))}
        </ol>
      </section>

      <section className="card p-5 text-center">
        <p className="text-sm text-stone-600">Designed and developed by</p>
        <p className="font-cinzel text-xl text-maroon">Natwar Acharya</p>
        <p className="text-sm text-stone-700 max-w-xl mx-auto mt-1">Data Analyst and software developer building ERP systems, 3D design software, and automation solutions. Currently working on agentic AI.</p>
        <Link to="/about" className="text-sm underline decoration-gold underline-offset-4 text-maroon">About the developer</Link>
      </section>
    </div>
  );
}
