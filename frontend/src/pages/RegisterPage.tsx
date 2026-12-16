import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Eye, EyeOff, KeyRound, Lock, Mail, User as UserIcon } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const RegisterPage: React.FC = () => {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [role, setRole] = useState<'employee' | 'hr_admin'>('employee');
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [hrInviteCode, setHrInviteCode] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const user = await register(
        fullName,
        email,
        password,
        role,
        role === 'hr_admin' ? hrInviteCode : undefined
      );
      navigate(user.role === 'hr_admin' ? '/hr/dashboard' : '/employee/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#F8FAFC] flex flex-col">
      <header className="border-b border-slate-200 bg-white sticky top-0 z-20">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-lg bg-[#101B33] text-[#0D9488] flex items-center justify-center font-bold text-sm">
              OP
            </div>
            <span className="font-bold text-lg tracking-tight text-[#101B33]">OnboardPilot</span>
          </Link>
          <nav className="flex items-center gap-5">
            <Link to="/" className="text-sm font-medium text-[#64748B] hover:text-[#101B33] transition-colors">
              Home
            </Link>
            <Link
              to="/login"
              className="px-4 py-2 text-sm font-semibold bg-[#101B33] text-white rounded-lg hover:bg-slate-800 transition-colors"
            >
              Sign In
            </Link>
          </nav>
        </div>
      </header>
      <main className="flex-1 flex items-center justify-center p-6">
      <div className="w-full max-w-md bg-white rounded-2xl border border-slate-200 shadow-sm p-8">
        <div className="text-center mb-7">
          <Link to="/" className="inline-flex items-center gap-2.5 mb-5">
            <div className="w-9 h-9 rounded-lg bg-[#101B33] text-[#0D9488] flex items-center justify-center font-bold text-sm">
              OP
            </div>
            <span className="font-bold text-xl text-[#101B33]">OnboardPilot</span>
          </Link>
          <h1 className="text-2xl font-bold text-[#101B33]">Create your account</h1>
          <p className="text-sm text-[#64748B] mt-1">Get started with AI-orchestrated onboarding</p>
        </div>

        {error && (
          <div className="mb-5 p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm">
            {error}
          </div>
        )}

        <div className="grid grid-cols-2 gap-2 p-1 rounded-xl bg-slate-100 mb-5">
          <button
            type="button"
            onClick={() => {
              setRole('employee');
              setError('');
            }}
            className={`py-2 rounded-lg text-xs font-semibold transition-colors ${
              role === 'employee' ? 'bg-white text-[#101B33] shadow-xs' : 'text-[#64748B] hover:text-[#101B33]'
            }`}
          >
            Employee Registration
          </button>
          <button
            type="button"
            onClick={() => {
              setRole('hr_admin');
              setError('');
            }}
            className={`py-2 rounded-lg text-xs font-semibold transition-colors ${
              role === 'hr_admin' ? 'bg-white text-[#101B33] shadow-xs' : 'text-[#64748B] hover:text-[#101B33]'
            }`}
          >
            HR Admin Registration
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-[#64748B] mb-1.5">
              Full Name
            </label>
            <div className="relative">
              <UserIcon className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
              <input
                type="text"
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 text-sm text-[#101B33] focus:outline-none focus:ring-2 focus:ring-[#0D9488] focus:border-transparent"
                placeholder="Alex Rivera"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-[#64748B] mb-1.5">
              Email Address
            </label>
            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 text-sm text-[#101B33] focus:outline-none focus:ring-2 focus:ring-[#0D9488] focus:border-transparent"
                placeholder="you@company.com"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-[#64748B] mb-1.5">
              Password
            </label>
            <div className="relative">
              <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
              <input
                type={showPassword ? 'text' : 'password'}
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full pl-10 pr-10 py-2.5 rounded-xl border border-slate-300 text-sm text-[#101B33] focus:outline-none focus:ring-2 focus:ring-[#0D9488] focus:border-transparent"
                placeholder="Minimum 6 characters"
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-3 top-2.5 text-slate-400 hover:text-[#101B33]"
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </div>

          {role === 'hr_admin' && (
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-[#64748B] mb-1.5">
                HR Invitation Code
              </label>
              <div className="relative">
                <KeyRound className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
                <input
                  type="password"
                  required
                  value={hrInviteCode}
                  onChange={(e) => setHrInviteCode(e.target.value)}
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 text-sm text-[#101B33] focus:outline-none focus:ring-2 focus:ring-[#0D9488] focus:border-transparent"
                  placeholder="Enter HR invitation code"
                />
              </div>
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 rounded-xl bg-[#0D9488] text-white font-semibold text-sm hover:bg-teal-700 disabled:opacity-50 transition-colors"
          >
            {loading ? 'Creating account...' : 'Create Account'}
          </button>
        </form>

        <p className="text-center text-sm text-[#64748B] mt-6">
          Already have an account?{' '}
          <Link to="/login" className="text-[#0D9488] font-semibold hover:underline">
            Sign In
          </Link>
        </p>
      </div>
      </main>
    </div>
  );
};
