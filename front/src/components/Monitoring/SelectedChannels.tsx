import { SelectedChannel } from '../MonitoringPage';

interface Props {
  channels: SelectedChannel[];
  onRemove: (id: string) => void;
}

const SelectedChannels = ({ channels, onRemove }: Props) => {
  if (channels.length === 0) {
    return (
      <div>
        <h2 className="font-semibold mb-2">✅ 선택된 채널</h2>
        <p className="text-gray-500 text-sm">
          선택된 채널이 없습니다.
        </p>
      </div>
    );
  }

  return (
    <div>
      <h2 className="font-semibold mb-2">✅ 선택된 채널</h2>

      <div className="space-y-2">
        {channels.map((ch) => (
          <div
            key={ch.channelId}
            className="flex items-center justify-between border rounded-lg p-3">

            <div className="flex items-center gap-3">
              <img
                src={ch.thumbnail}
                alt={ch.title}
                className="w-8 h-8 rounded-full" />
              <span className="font-medium">{ch.title}</span>
            </div>

            <button
              onClick={() => onRemove(ch.channelId)}
              className="px-3 py-1 text-sm rounded bg-red-100 text-red-600 hover:bg-red-200">
              삭제
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

export default SelectedChannels;
