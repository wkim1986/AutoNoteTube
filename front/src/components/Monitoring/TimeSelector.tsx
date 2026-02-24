import { ChevronDown } from 'lucide-react';

interface Props {
  value: number;
  onChange: (hour: number) => void;
}

const TimeSelector = ({ value, onChange }: Props) => {
  return (
    <div>
      <h2 className="font-semibold mb-2">⏰ 요약 시간</h2>

      <div className="relative inline-block">
        <select
          value={value}
          onChange={(e) => onChange(Number(e.target.value))}
          className="border rounded-lg px-4 py-2 pr-10 appearance-none">

          {Array.from({ length: 24 }).map((_, i) => (
            <option key={i} value={i}>{i}시</option>
          ))}
        </select>

        <ChevronDown className="w-4 h-4 text-gray-500 absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none" />
      </div>
    </div>
  );
};

export default TimeSelector;
