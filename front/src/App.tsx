import { BrowserRouter, Routes, Route } from 'react-router-dom';
import VideoViewer from './components/VideoViewer';
import MonitoringPage from './components/MonitoringPage';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<VideoViewer />} />
        <Route path="/:videoId" element={<VideoViewer />} />
        <Route path="/monitoring" element={<MonitoringPage />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
