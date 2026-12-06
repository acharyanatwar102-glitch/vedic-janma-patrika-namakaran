import { Link } from "react-router-dom";
import { BookOpen, CalendarDays, CalendarRange, Clock, FileText, GraduationCap, Info, ShieldCheck, Star } from "lucide-react";

const items = [
  { to: "/nakshatras", label: "Nakshatras", sa: "नक्षत्र", text: "All 27 stars with Janma Akshara syllables.", Icon: Star },
  { to: "/year", label: "Yearly Panchang and festivals", sa: "वार्षिक", text: "Any year: every tithi, Ekadashi, festival and Sankranti, calculated by rule.", Icon: CalendarDays },
  { to: "/month", label: "Monthly Panchang", sa: "मासिक", text: "Tithi, nakshatra and yoga for every day, as a PDF.", Icon: CalendarRange },
  { to: "/documents", label: "Document studio", sa: "दस्तावेज़", text: "Namakaran invitation, naming certificate and birth announcement cards.", Icon: FileText },
  { to: "/library", label: "Sacred Library", sa: "शास्त्र", text: "Veda, Upanishad, Gita and stotra verses with sources.", Icon: BookOpen },
  { to: "/learn", label: "Learn", sa: "ज्ञान", text: "Glossary of Jyotish terms and classical sources.", Icon: GraduationCap },
  { to: "/time-helper", label: "Birth time helper", sa: "समय", text: "Uncertain time? See which Lagna and syllable are possible.", Icon: Clock },
  { to: "/about", label: "About", sa: "परिचय", text: "About the project and its developer.", Icon: Info },
  { to: "/privacy", label: "Privacy", sa: "गोपनीयता", text: "How your data is handled.", Icon: ShieldCheck },
];
export default function More() {
  return (
    <div className="space-y-4">
      <h1 className="font-cinzel text-2xl text-maroon">More tools</h1>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">{items.map(({ to, label, sa, text, Icon }) => (
        <Link key={to} to={to} className="card p-4 flex gap-3 items-start hover:bg-orange-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-saffron">
          <Icon className="text-maroon shrink-0 mt-1" size={22} aria-hidden /><span><span className="deva text-maroon">{sa}</span> <b className="font-cinzel text-maroon">{label}</b><br /><span className="text-sm text-stone-700">{text}</span></span>
        </Link>))}</div>
    </div>
  );
}
