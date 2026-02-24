const DAYS = [
  { key: 'mon', label: '월' },
  { key: 'tue', label: '화' },
  { key: 'wed', label: '수' },
  { key: 'thu', label: '목' },
  { key: 'fri', label: '금' },
  { key: 'sat', label: '토' },
  { key: 'sun', label: '일' },
];

interface Props {
  value: string[];
  onChange: (days: string[]) => void;
}

const DaySelector = ({ value, onChange }: Props) => {
  const toggle = (day: string) => {
    if (value.includes(day))
      onChange(value.filter(d => d !== day));
    else
      onChange([...value, day]);
  };

  return (
    <div>
      <h2 className="font-semibold mb-2">📅 요일 선택</h2>

      <div className="flex gap-2 flex-wrap">

        {DAYS.map(d => (
          <button
            key={d.key}
            onClick={() => toggle(d.key)}
            className={`px-4 py-2 rounded-lg border ${
              value.includes(d.key)
                ? 'bg-indigo-600 text-white border-indigo-600'
                : 'bg-white'
            }`}>
            {d.label}
          </button>
        ))}
        
      </div>
    </div>
  );
};

export default DaySelector;
