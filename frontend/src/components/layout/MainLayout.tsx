import React from 'react';
import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { Topbar } from './Topbar';
import { CopilotDrawer } from '../copilot/CopilotDrawer';

export const MainLayout: React.FC = () => {
  return (
    <div className="flex min-h-screen bg-[#0E1117] text-gray-100 font-sans">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Topbar />
        <main className="flex-1 p-6 max-w-7xl w-full mx-auto space-y-6">
          <Outlet />
        </main>
      </div>
      <CopilotDrawer />
    </div>
  );
};
