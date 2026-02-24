interface Props {
  value: number;
  onChange: (v: number) => void;
}

const SummaryLimitSelector = ({ value, onChange }: Props) => {
  return (
    <div>
      <h2 className="font-semibold mb-2">🎥 채널별 요약 개수</h2>
      <div className="flex gap-4">
        {[1, 2, 3].map((n) => (
          <label key={n} className="flex items-center gap-2">
            <input
              type="radio"
              checked={value === n}
              onChange={() => onChange(n)} />
            {n}개
          </label>
        ))}
      </div>
    </div>
  );
};

export default SummaryLimitSelector;
