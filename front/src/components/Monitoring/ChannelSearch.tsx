import { useState } from 'react';
import { SelectedChannel } from '../MonitoringPage';

const MOCK_CHANNELS: SelectedChannel[] = [
  {
    channelId: 'ch1',
    title: '개발자 TV',
    thumbnail: 'https://via.placeholder.com/48',
  },
  {
    channelId: 'ch2',
    title: 'AI 뉴스',
    thumbnail: 'https://via.placeholder.com/48',
  },
  {
    channelId: 'ch3',
    title: '테크 리뷰',
    thumbnail: 'https://via.placeholder.com/48',
  },
];

interface Props {
  selectedChannels: SelectedChannel[];
  onAdd: (ch: SelectedChannel) => void;
}

const ChannelSearch = ({ selectedChannels, onAdd }: Props) => {
  const [query, setQuery] = useState('');

  const results = MOCK_CHANNELS.filter(c => c.title.toLowerCase().includes(query.toLowerCase()));

  return (
    <div>

      <h2 className="font-semibold mb-2">📺 YouTube 채널 검색</h2>
      
      <input
        value={query}
        onChange={e => setQuery(e.target.value)}
        placeholder="채널명 검색"
        className="w-full border rounded-lg px-4 py-2 mb-3" />

      <div className="space-y-2">
        {results.map(ch => {
          const already = selectedChannels.some(s => s.channelId === ch.channelId);

          return (
            <div
              key={ch.channelId}
              className="flex items-center justify-between border rounded-lg p-2">

              <div className="flex items-center gap-3">
                <img src={ch.thumbnail} className="w-8 h-8 rounded" />
                <span>{ch.title}</span>
              </div>

              <button
                disabled={already}
                onClick={() => onAdd(ch)}
                className="text-sm px-3 py-1 rounded bg-indigo-600 text-white disabled:opacity-50">
                {already ? '추가됨' : '+ 추가'}
              </button>
            </div>
          );
        })}
      </div>

    </div>
  );
};

export default ChannelSearch;
