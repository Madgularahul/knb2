import React, { useState } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { BoardProvider } from './context/BoardContext';
import { LoginForm } from './components/auth/LoginForm';
import { RegisterForm } from './components/auth/RegisterForm';
import { Navbar } from './components/layout/Navbar';
import { BoardHeader } from './components/board/BoardHeader';
import { KanbanBoard } from './components/board/KanbanBoard';
import { CreateBoardModal } from './components/board/CreateBoardModal';
import { Kanban, Loader2 } from 'lucide-react';

const MainApp = () => {
  const { isAuthenticated, loading } = useAuth();
  const [authMode, setAuthMode] = useState('login');
  const [createBoardModalOpen, setCreateBoardModalOpen] = useState(false);
  const [createTaskModalOpen, setCreateTaskModalOpen] = useState(false);

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex flex-col items-center justify-center">
        <Loader2 className="w-9 h-9 text-emerald-600 animate-spin mb-3" />
        <p className="text-sm font-medium text-slate-500">Initializing TaskFlow v2...</p>
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 via-emerald-50/30 to-slate-100 flex flex-col items-center justify-center p-4">
        <div className="flex items-center gap-3 mb-8">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-emerald-600 to-teal-500 flex items-center justify-center text-white shadow-lg shadow-emerald-500/25">
            <Kanban className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
              Task<span className="text-emerald-600">Flow</span>{' '}
              <span className="text-sm font-bold text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded-md align-middle">
                v2
              </span>
            </h1>
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              FastAPI + React Kanban Workspace
            </p>
          </div>
        </div>

        {authMode === 'login' ? (
          <LoginForm onSwitchToRegister={() => setAuthMode('register')} />
        ) : (
          <RegisterForm onSwitchToLogin={() => setAuthMode('login')} />
        )}
      </div>
    );
  }

  return (
    <BoardProvider>
      <div className="min-h-screen flex flex-col bg-slate-50">
        <Navbar
          onOpenCreateBoard={() => setCreateBoardModalOpen(true)}
          onOpenCreateTask={() => setCreateTaskModalOpen(true)}
        />
        <BoardHeader />
        <main className="flex-1 flex flex-col">
          <KanbanBoard
            createTaskModalOpen={createTaskModalOpen}
            setCreateTaskModalOpen={setCreateTaskModalOpen}
            onOpenCreateBoard={() => setCreateBoardModalOpen(true)}
          />
        </main>

        {createBoardModalOpen && (
          <CreateBoardModal onClose={() => setCreateBoardModalOpen(false)} />
        )}
      </div>
    </BoardProvider>
  );
};

export default function App() {
  return (
    <AuthProvider>
      <MainApp />
    </AuthProvider>
  );
}
