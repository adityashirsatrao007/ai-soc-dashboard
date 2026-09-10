interface Props {
  data: Array<{ country: string; count: number }>;
}

const countryCoordinates: Record<string, { x: number; y: number }> = {
  'Russia': { x: 65, y: 25 },
  'China': { x: 78, y: 35 },
  'United States': { x: 22, y: 32 },
  'Brazil': { x: 32, y: 60 },
  'India': { x: 72, y: 40 },
  'Germany': { x: 50, y: 25 },
  'United Kingdom': { x: 47, y: 24 },
  'France': { x: 48, y: 28 },
  'Japan': { x: 85, y: 32 },
  'South Korea': { x: 82, y: 33 },
  'Netherlands': { x: 49, y: 25 },
  'Vietnam': { x: 77, y: 40 },
  'Indonesia': { x: 78, y: 52 },
  'Taiwan': { x: 81, y: 37 },
  'Unknown': { x: 50, y: 50 },
};

export function WorldMap({ data }: Props) {
  if (!data || data.length === 0) {
    return <div className="h-64 flex items-center justify-center text-gray-500">No geographic data</div>;
  }

  const maxCount = Math.max(...data.map((d) => d.count));

  return (
    <div className="relative h-64 bg-soc-bg rounded-lg overflow-hidden">
      {/* Simplified world map background */}
      <svg viewBox="0 0 100 70" className="w-full h-full opacity-20">
        <rect x="0" y="0" width="100" height="70" fill="transparent" />
        {/* Simplified continent outlines */}
        <path d="M15,20 Q20,15 30,18 L35,22 Q30,28 20,25 Z" fill="#1f2937" /> {/* N America */}
        <path d="M25,45 Q30,40 35,45 L33,58 Q28,62 25,55 Z" fill="#1f2937" /> {/* S America */}
        <path d="M45,15 Q55,12 60,18 L55,30 Q48,32 45,25 Z" fill="#1f2937" /> {/* Europe */}
        <path d="M48,30 Q58,28 65,35 L60,55 Q50,58 48,45 Z" fill="#1f2937" /> {/* Africa */}
        <path d="M60,15 Q75,10 85,20 L82,40 Q70,45 60,35 Z" fill="#1f2937" /> {/* Asia */}
        <path d="M75,50 Q82,48 85,52 L83,58 Q78,60 75,55 Z" fill="#1f2937" /> {/* Australia */}
      </svg>

      {/* Attack origin dots */}
      {data.map((item) => {
        const coords = countryCoordinates[item.country] || { x: 50, y: 50 };
        const size = Math.max(4, (item.count / maxCount) * 12);

        return (
          <div
            key={item.country}
            className="absolute transform -translate-x-1/2 -translate-y-1/2 group"
            style={{ left: `${coords.x}%`, top: `${coords.y}%` }}
          >
            <div
              className="rounded-full bg-red-500 animate-pulse-slow"
              style={{ width: size, height: size, opacity: 0.7 + (item.count / maxCount) * 0.3 }}
            />
            <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 hidden group-hover:block z-10">
              <div className="bg-soc-card border border-soc-border rounded-lg px-3 py-2 text-xs whitespace-nowrap shadow-lg">
                <p className="font-medium">{item.country}</p>
                <p className="text-gray-400">{item.count} attacks</p>
              </div>
            </div>
          </div>
        );
      })}

      {/* Legend */}
      <div className="absolute bottom-3 right-3 bg-soc-card/80 backdrop-blur rounded-lg px-3 py-2 text-xs">
        <p className="text-gray-400 mb-1">Attack volume</p>
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-red-500 opacity-50"></div>
          <span className="text-gray-500">Low</span>
          <div className="w-3 h-3 rounded-full bg-red-500 opacity-80"></div>
          <span className="text-gray-500">High</span>
        </div>
      </div>
    </div>
  );
}
