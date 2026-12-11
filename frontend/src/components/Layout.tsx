import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  BarChart3,
  BookOpen,
  Bot,
  CheckSquare,
  ClipboardCheck,
  FileText,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquareHeart,
  ShieldCheck,
  Users,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const isHR = user?.role === 'hr_admin';

  const navItems = isHR
    ? [
        { label: 'HR Dashboard', path: '/hr/dashboard', icon: LayoutDashboard },
        { label: 'Employees', path: '/hr/employees', icon: Users },
        { label: 'Onboarding Plans', path: '/onboarding', icon: ClipboardCheck },
        { label: 'Documents', path: '/documents', icon: FileText },
        { label: 'HR Approvals', path: '/hr/approvals', icon: ShieldCheck },
        { label: 'Training', path: '/training', icon: BookOpen },
        { label: 'Policy Assistant', path: '/policy-assistant', icon: Bot },
        { label: 'Weekly Check-ins', path: '/checkins', icon: MessageSquareHeart },
        { label: 'Reports', path: '/reports', icon: BarChart3 },
      ]
    : [
        { label: 'My Dashboard', path: '/employee/dashboard', icon: LayoutDashboard },
        { label: 'Onboarding Plan', path: '/onboarding', icon: ClipboardCheck },
        { label: 'My Documents', path: '/documents', icon: FileText },
        { label: 'My Training', path: '/training', icon: BookOpen },
        { label: 'Policy Assistant', path: '/policy-assistant', icon: Bot },
        { label: 'Weekly Check-in', path: '/checkins', icon: MessageSquareHeart },
      ];

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-[#F8FAFC]">
      {/* Mobile backdrop */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-20 bg-slate-900/50 backdrop-blur-xs lg:hidden"
          onClick={() => setMobileOpen(false)}
        />
      )}

      {/* Fixed Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-30 w-64 bg-[#101B33] text-white flex flex-col transform transition-transform duration-200 ease-in-out lg:translate-x-0 ${
          mobileOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        {/* Top Logo */}
        <div className="h-16 shrink-0 flex items-center justify-between px-6 border-b border-white/10">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-[#0D9488] flex items-center justify-center font-bold text-white shadow-sm">
              OP
            </div>
            <span className="font-semibold text-lg tracking-tight text-white">OnboardPilot</span>
          </Link>
          <button
            className="lg:hidden text-slate-400 hover:text-white"
            onClick={() => setMobileOpen(false)}
            aria-label="Close sidebar"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Scrollable Navigation */}
        <nav className="flex-1 overflow-y-auto p-4 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                onClick={() => setMobileOpen(false)}
                className={`flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  active
                    ? 'bg-[#0D9488] text-white shadow-sm'
                    : 'text-slate-300 hover:bg-white/10 hover:text-white'
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </Link>
            );
          })}
        </nav>

        {/* Bottom User Profile & Sign Out */}
        <div className="shrink-0 p-4 border-t border-white/10 bg-[#101B33]">
          <div className="mb-3 px-2">
            <p className="text-sm font-medium text-white truncate">{user?.full_name}</p>
            <p className="text-xs text-teal-400 capitalize">{user?.role?.replace('_', ' ')}</p>
          </div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm text-slate-300 hover:bg-white/10 hover:text-white transition-colors"
          >
            <LogOut className="w-4 h-4" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="lg:pl-64 flex flex-col min-h-screen">
        <header className="sticky top-0 z-10 h-16 bg-white border-b border-slate-200 flex items-center justify-between px-6 lg:hidden">
          <button
            onClick={() => setMobileOpen(true)}
            className="text-slate-700 hover:text-slate-900"
            aria-label="Open sidebar"
          >
            <Menu className="w-6 h-6" />
          </button>
          <span className="font-semibold text-[#101B33]">OnboardPilot</span>
          <CheckSquare className="w-5 h-5 text-[#0D9488]" />
        </header>
        <main className="flex-1 p-6 lg:p-8 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
};
