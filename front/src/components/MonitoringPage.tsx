import { useState } from 'react';

import DaySelector from './Monitoring/DaySelector';
import TimeSelector from './Monitoring/TimeSelector';
import ChannelSearch from './Monitoring/ChannelSearch';
import SelectedChannels from './Monitoring/SelectedChannels';
import SummaryLimitSelector from './Monitoring/SummaryLimitSelector';

export interface SelectedChannel {
  channelId: string;
  title: string;
  thumbnail: string;
}

const MonitoringPage = () => {
  const [days, setDays] = useState<string[]>([]);
  const [hour, setHour] = useState<number>(14);
  const [channels, setChannels] = useState<SelectedChannel[]>([]);
  const [maxVideos, setMaxVideos] = useState<number>(1);

  const handleSave = () => {
    const config = {
      days,
      hour,
      channels,
      maxVideos,
    };

    console.log('[INFO] Monitoring Config:', config);
  };

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto bg-white rounded-xl shadow p-8 space-y-8">
        <h1 className="text-2xl font-bold">🛎 Monitoring 설정</h1>

        <DaySelector value={days} onChange={setDays} />
        <TimeSelector value={hour} onChange={setHour} />

        <ChannelSearch
          selectedChannels={channels}
          onAdd={ch => {
            if (channels.length >= 3) return;
            setChannels([...channels, ch]);
          }} />

        <SelectedChannels
          channels={channels}
          onRemove={id => setChannels(channels.filter((c) => c.channelId !== id))} />

        <SummaryLimitSelector value={maxVideos} onChange={setMaxVideos} />

        <div className="pt-4">
          <button
            onClick={handleSave}
            className="w-full bg-indigo-600 text-white py-3 rounded-lg font-semibold hover:bg-indigo-700">
            저장하기
          </button>
        </div>
      </div>
    </div>
  );
};

export default MonitoringPage;
