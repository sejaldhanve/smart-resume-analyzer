import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import SidebarNav from './components/SidebarNav';

import Dashboard from './pages/Dashboard';
import Analysis from './pages/Analysis';
import JobMatches from './pages/JobMatches';
import GitHubInsights from './pages/GitHubInsights';
import CloudHistory from './pages/CloudHistory';

function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <div className="flex bg-background min-h-screen">
          {/* Fixed Left Sidebar Navigation */}
          <SidebarNav />
          
          {/* Main Content Area (offset by sidebar width 256px) */}
          <div className="flex-1 ml-64 pl-8 pt-8 pr-8 pb-12 overflow-x-hidden min-h-screen relative">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/analysis" element={<Analysis />} />
              <Route path="/matches" element={<JobMatches />} />
              <Route path="/github" element={<GitHubInsights />} />
              <Route path="/history" element={<CloudHistory />} />
              {/* Fallback to Dashboard */}
              <Route path="*" element={<Navigate to="/" />} />
            </Routes>
          </div>
        </div>
      </BrowserRouter>
    </AppProvider>
  );
}

export default App;
