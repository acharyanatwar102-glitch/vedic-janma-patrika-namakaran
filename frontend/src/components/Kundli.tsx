type P = { abbr: string; house: number; rashi: number; retrograde: boolean };
type K = { style: "north" | "south"; asc_rashi: number; houses: { house: number; rashi: number }[]; planets: P[] };
const label = (p: P) => p.abbr + (p.retrograde && p.abbr !== "Ra" && p.abbr !== "Ke" ? "ᴿ" : "");

// North Indian diamond: 400x400, house polygons (house 1 = top centre kite, anticlockwise)
const NORTH: number[][][] = [
  [[100,100],[200,0],[300,100],[200,200]], [[0,0],[200,0],[100,100]], [[0,0],[100,100],[0,200]],
  [[0,200],[100,100],[200,200],[100,300]], [[0,200],[100,300],[0,400]], [[0,400],[100,300],[200,400]],
  [[100,300],[200,200],[300,300],[200,400]], [[200,400],[300,300],[400,400]], [[400,400],[300,300],[400,200]],
  [[400,200],[300,300],[200,200],[300,100]], [[400,200],[300,100],[400,0]], [[400,0],[300,100],[200,0]],
];
const centroid = (pts: number[][]) => [pts.reduce((a, p) => a + p[0], 0) / pts.length, pts.reduce((a, p) => a + p[1], 0) / pts.length];

function Wrap({ children, title }: { children: React.ReactNode; title: string }) {
  return <svg viewBox="0 0 400 400" role="img" aria-label={title} className="w-full h-auto" style={{ maxWidth: 420, background: "#FFF8E7" }}>{children}</svg>;
}

export function KundliNorth({ k }: { k: K }) {
  return (
    <Wrap title="North Indian Kundli chart">
      <rect x="2" y="2" width="396" height="396" fill="none" stroke="#800000" strokeWidth="3" />
      <line x1="0" y1="0" x2="400" y2="400" stroke="#800000" strokeWidth="2" /><line x1="400" y1="0" x2="0" y2="400" stroke="#800000" strokeWidth="2" />
      <polygon points="200,0 400,200 200,400 0,200" fill="none" stroke="#800000" strokeWidth="2" />
      {NORTH.map((poly, i) => {
        const [cx, cy] = centroid(poly); const h = i + 1; const rashi = k.houses[i].rashi;
        const ps = k.planets.filter((p) => p.house === h);
        const small = [2,3,5,6,8,9,11,12].includes(h);
        return (<g key={h}>
          <text x={cx} y={cy - (ps.length ? 12 : 0) * (small ? 0.6 : 1)} textAnchor="middle" fontSize="13" fill="#D4AF37" fontWeight="700">{rashi}</text>
          {ps.map((p, j) => <text key={p.abbr} x={cx + (j % 2 ? 14 : -14) * (small ? 0.7 : 1)} y={cy + 6 + Math.floor(j / 2) * 13} textAnchor="middle" fontSize={small ? 10.5 : 12} fill="#3b1d12" fontWeight="600">{label(p)}</text>)}
        </g>);
      })}
    </Wrap>
  );
}

// South Indian: fixed rashi boxes, Pisces top-left, clockwise
const POS: Record<number, [number, number]> = { 12:[0,0],1:[1,0],2:[2,0],3:[3,0],4:[3,1],5:[3,2],6:[3,3],7:[2,3],8:[1,3],9:[0,3],10:[0,2],11:[0,1] };
export function KundliSouth({ k }: { k: K }) {
  return (
    <Wrap title="South Indian Kundli chart">
      {Object.entries(POS).map(([r, [cx, cy]]) => {
        const rn = Number(r); const ps = k.planets.filter((p) => p.rashi === rn); const x = cx * 100, y = cy * 100;
        return (<g key={r}>
          <rect x={x} y={y} width="100" height="100" fill="none" stroke="#800000" strokeWidth="2" />
          <text x={x + 6} y={y + 14} fontSize="10" fill="#D4AF37" fontWeight="700">{rn}</text>
          {rn === k.asc_rashi && <line x1={x} y1={y} x2={x + 22} y2={y + 22} stroke="#800000" strokeWidth="2" />}
          {ps.map((p, j) => <text key={p.abbr} x={x + 14 + (j % 3) * 30} y={y + 40 + Math.floor(j / 3) * 18} fontSize="13" fill="#3b1d12" fontWeight="600">{label(p)}</text>)}
        </g>);
      })}
      <text x="200" y="195" textAnchor="middle" fontSize="14" fill="#800000" className="deva">राशि कुण्डली</text>
      <text x="200" y="215" textAnchor="middle" fontSize="10" fill="#800000">Lagna = diagonal mark</text>
    </Wrap>
  );
}
export const KUNDLI_LEGEND = "Su Sun · Mo Moon · Ma Mars · Me Mercury · Ju Jupiter · Ve Venus · Sa Saturn · Ra Rahu · Ke Ketu · ᴿ retrograde";
