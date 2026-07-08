interface AspekData {
  frekuensi: number;
  skor:      number;
  sentimen_dominan: string;
}

interface Props {
  aspek:  string;
  data:   AspekData;
}

const SENTIMEN_COLOR: Record<string, string> = {
  positif: "bg-forest-500",
  netral:  "bg-amber-400",
  negatif: "bg-red-400",
};

export default function AspectBar({ aspek, data }: Props) {
  const pct    = Math.min(Math.round(data.skor * 100), 100);
  const color  = SENTIMEN_COLOR[data.sentimen_dominan] ?? "bg-forest-500";

  return (
    <div className="flex items-center gap-3">
      {/* Label */}
      <span className="text-sm text-gray-600 capitalize w-32 flex-shrink-0">
        {aspek}
      </span>
      {/* Bar */}
      <div className="flex-1 bg-gray-100 rounded-full h-2 overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-700 ${color}`}
          style={{ width: `${pct}%` }}
        />
      </div>
      {/* Persentase */}
      <span className="text-xs text-gray-400 w-10 text-right">{pct}%</span>
    </div>
  );
}
