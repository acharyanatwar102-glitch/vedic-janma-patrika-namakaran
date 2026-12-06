import { Link, NavLink, Route, Routes } from "react-router-dom";
import { CalendarDays, Home as HomeIcon, LayoutGrid, Sparkles, Type } from "lucide-react";
import Home from "./pages/Home"; import Create from "./pages/Create"; import Report from "./pages/Report";
import { About, Privacy } from "./pages/Static";
import Panchang from "./pages/Panchang"; import Names from "./pages/Names"; import Nakshatras from "./pages/Nakshatras";
import MonthPanchang from "./pages/MonthPanchang"; import YearPanchang from "./pages/YearPanchang"; import Documents from "./pages/Documents";
import Library from "./pages/Library"; import Learn from "./pages/Learn"; import TimeHelper from "./pages/TimeHelper"; import More from "./pages/More";

const tabs = [
  { to: "/", label: "Home", Icon: HomeIcon, end: true }, { to: "/create", label: "Create", Icon: Sparkles, end: false },
  { to: "/panchang", label: "Panchang", Icon: CalendarDays, end: false }, { to: "/names", label: "Names", Icon: Type, end: false },
  { to: "/more", label: "More", Icon: LayoutGrid, end: false },
];

export default function App() {
  const top = ({ isActive }: { isActive: boolean }) =>
    `px-3 py-2 rounded-md whitespace-nowrap ${isActive ? "bg-saffron/30 text-white" : "hover:bg-white/10"}`;
  return (
    <div className="min-h-dvh flex flex-col">
      <a href="#main" className="sr-only focus:not-sr-only p-2">Skip to content</a>
      <header className="bg-maroon text-parchment sticky top-0 z-30 shadow-md" style={{ paddingTop: "env(safe-area-inset-top)" }}>
        <div className="max-w-6xl mx-auto flex items-center justify-between gap-4 px-4 py-2.5">
          <Link to="/" className="flex items-center gap-2 min-w-0">
            <span className="deva text-2xl text-gold leading-none" aria-hidden>ॐ</span>
            <span className="font-cinzel text-base sm:text-xl text-gold truncate">Janma Patrika</span>
          </Link>
          <nav className="hidden md:flex gap-1" aria-label="Main">
            {tabs.map((t) => <NavLink key={t.to} to={t.to} end={t.end} className={top}>{t.label}</NavLink>)}
          </nav>
          <Link to="/create" className="md:hidden rounded-full bg-saffron text-maroon font-semibold text-sm px-4 py-1.5">Start</Link>
        </div>
      </header>

      <main id="main" className="flex-1 max-w-6xl w-full mx-auto px-3 sm:px-6 py-4 sm:py-8 pb-24 md:pb-8">
        <Routes>
          <Route path="/" element={<Home />} /><Route path="/create" element={<Create />} />
          <Route path="/report" element={<Report />} /><Route path="/report/:id" element={<Report />} />
          <Route path="/panchang" element={<Panchang />} /><Route path="/names" element={<Names />} /><Route path="/nakshatras" element={<Nakshatras />} /><Route path="/month" element={<MonthPanchang />} /><Route path="/year" element={<YearPanchang />} /><Route path="/documents" element={<Documents />} /><Route path="/library" element={<Library />} /><Route path="/learn" element={<Learn />} /><Route path="/time-helper" element={<TimeHelper />} /><Route path="/more" element={<More />} /><Route path="/about" element={<About />} /><Route path="/privacy" element={<Privacy />} />
          <Route path="*" element={<p>Page not found. <Link className="underline" to="/">Go home</Link></p>} />
        </Routes>
      </main>

      <footer className="text-center text-xs text-stone-600 px-4 pb-6 mb-16 md:mb-0 space-y-1">
        <p className="text-sm text-maroon font-medium">Developed by <Link to="/about" className="underline decoration-gold underline-offset-4">Natwar Acharya</Link></p>
        <p className="space-x-3"><Link className="underline" to="/about">About</Link><Link className="underline" to="/privacy">Privacy</Link></p>
        <p>Place search © OpenStreetMap contributors. Traditional interpretations are cultural information, not predictions.</p>
      </footer>

      <nav className="md:hidden fixed bottom-0 inset-x-0 z-30 bg-maroon text-parchment border-t border-gold/50 grid grid-cols-5" style={{ paddingBottom: "env(safe-area-inset-bottom)" }} aria-label="Primary">
        {tabs.map(({ to, label, Icon, end }) => (
          <NavLink key={to} to={to} end={end} className={({ isActive }) => `flex flex-col items-center gap-0.5 py-2 text-[11px] ${isActive ? "text-gold" : "text-parchment/75"}`}>
            <Icon size={20} aria-hidden /><span>{label}</span>
          </NavLink>))}
      </nav>
    </div>
  );
}
