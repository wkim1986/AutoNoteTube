import { useEffect, useState } from 'react';
import { Clock, List, ChevronRight, AlertCircle } from 'lucide-react';
import '../styles/VideoViewer.css';

interface Topic {
  start: string;
  title: string;
  summary: string;
  key_points: string[];
}

interface VideoData {
  video_id: string;
  video_title: string;
  video_url: string;
  topics: Topic[];
}

const VideoViewer = () => {
  const [videoData, setVideoData] = useState<VideoData | null>(null);
  const [error] = useState<string | null>(null);
  const [isShorts, setIsShorts] = useState(false);
  const [embedUrl, setEmbedUrl] = useState<string>('');

  useEffect(() => {
    const pathSegments = window.location.pathname.split('/').filter(Boolean);
    const videoIdFromPath = pathSegments[0];
    const isRoot = !videoIdFromPath;

    const videoId = videoIdFromPath || 'default';
    const jsonFile = `/${videoId}.json`;

    fetch(jsonFile)
      .then((response) => {
        if (response.ok)
          return response.json();
        else
          throw new Error('Unable to load data. Please try again.');
      })
      .then((data: VideoData) => {
        if (!data) {
          window.location.replace('/');
          return;
        }

        setVideoData(data);

        const isShort = data.video_url.includes('/shorts/');
        setIsShorts(isShort);

        setEmbedUrl(
          `https://www.youtube.com/embed/${data.video_id}?autoplay=0&controls=1`
        );

        if (!isRoot && videoId !== data.video_id)
          window.history.replaceState(null, '', `/${data.video_id}`);
      })
      .catch(_ => window.location.replace('/'));
  }, []);

  const timeToSeconds = (timeStr: string): number => {
    const parts = timeStr.split(':');
    let seconds = 0;

    if (parts.length === 3) {
      seconds =
        parseInt(parts[0]) * 3600 +
        parseInt(parts[1]) * 60 +
        parseFloat(parts[2]);
    } else if (parts.length === 2) {
      seconds = parseInt(parts[0]) * 60 + parseFloat(parts[1]);
    } else {
      seconds = parseFloat(parts[0]);
    }

    return Math.floor(seconds);
  };

  const handleTopicClick = (topic: Topic) => {
    if (!videoData) return;

    const seconds = timeToSeconds(topic.start);
    const newUrl = `https://www.youtube.com/embed/${videoData.video_id}?start=${seconds}&autoplay=1&controls=1`;
    setEmbedUrl(newUrl);
  };

  if (error) {
    return (
      <div className="video-viewer-container">
        <div className="error-message">
          <AlertCircle size={24} />
          <span>{error}</span>
        </div>
      </div>
    );
  }

  return (
    <div className="video-viewer-container">
      <div className="video-viewer-content">
        <div className="video-header">
          <h1 className="video-title">{videoData?.video_title}</h1>
        </div>

        <div className="video-layout">
          <div className="video-section">
            <h2 className="section-title">
              <Clock size={24} />
              Video
            </h2>

            <div className={`video-wrapper ${isShorts ? 'shorts' : ''}`}>
              {embedUrl && (
                <iframe
                  src={embedUrl}
                  title={videoData?.video_title || 'Video Player'}
                  allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                  allowFullScreen />
              )}
            </div>
          </div>

          <div className="summary-section">
            <h2 className="section-title">
              <List size={24} />
              Timeline Summary
            </h2>

            <div className="topics-list">

              {videoData?.topics.map((topic, index) => (

                <div
                  key={index}
                  className="topic-card"
                  onClick={() => handleTopicClick(topic)}>

                  <div className="topic-header">
                    <div className="topic-timestamp">
                      <Clock size={14} />
                      {topic.start}
                    </div>
                    <h3 className="topic-title">{topic.title}</h3>
                  </div>

                  <p className="topic-summary">{topic.summary}</p>

                  <div className="topic-key-points">
                    {topic.key_points.map((point, idx) => (
                      <span key={idx} className="key-point">
                        <ChevronRight size={12} />
                        {point}
                      </span>
                    ))}
                  </div>

                </div>

              ))}

            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default VideoViewer;
