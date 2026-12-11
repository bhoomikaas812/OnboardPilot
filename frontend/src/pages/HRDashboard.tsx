import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { CheckCircle2, Clock, FileWarning, ShieldAlert, UserPlus, Users } from 'lucide-react';
import apiClient from '../api/client';
import { Layout } from '../components/Layout';

export const HRDashboard: React.FC = () => {
  const [metrics, setMetrics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiClient
      .get('/api/reports/dashboard')
      .then((res) => setMetrics(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <Layout>
        <div className="flex justify-center py-20">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-teal-600" />
        </div>
      </Layout>
    );
  }

  const cards = [
    { label: 'Total Employees', value: metrics?.total_employees ?? 0, icon: Users, color: 'text-slate-900 bg-slate-100' },
    { label: 'New Joiners (Active)', value: metrics?.new_joiners ?? 0, icon: UserPlus, color: 'text-teal-700 bg-teal-50' },
    { label: 'Pending Documents', value: metrics?.pending_documents ?? 0, icon: FileWarning, color: 'text-amber-700 bg-amber-50' },
    { label: 'Pending Tasks', value: metrics?.pending_tasks ?? 0, icon: Clock, color: 'text-blue-700 bg-blue-50' },
    { label: 'Pending HR Approvals', value: metrics?.pending_approvals ?? 0, icon: ShieldAlert, color: 'text-rose-700 bg-rose-50' },
    { label: 'Completed Onboarding', value: metrics?.completed_onboarding ?? 0, icon: CheckCircle2, color: 'text-teal-700 bg-teal-50' },
  ];

  return (
    <Layout>
      <div className="flex flex-wrap items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">HR Administrator Dashboard</h1>
          <p className="text-sm text-slate-500 mt-1">Monitor onboarding progress, approvals, and AI agent activity</p>
        </div>
        <Link
          to="/hr/employees"
          className="px-4 py-2.5 rounded-lg bg-slate-900 text-white text-sm font-medium hover:bg-slate-800"
        >
          + Add New Employee
        </Link>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5 mb-8">
        {cards.map((c) => {
          const Icon = c.icon;
          return (
            <div key={c.label} className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">{c.label}</p>
                <p className="text-3xl font-bold text-slate-900 mt-2">{c.value}</p>
              </div>
              <div className={`w-11 h-11 rounded-xl flex items-center justify-center ${c.color}`}>
                <Icon className="w-5 h-5" />
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
          <h2 className="font-semibold text-slate-900 mb-4">Overall Task Completion</h2>
          <div className="flex items-end justify-between mb-2">
            <span className="text-3xl font-bold text-teal-600">{metrics?.task_completion_rate ?? 0}%</span>
            <span className="text-xs text-slate-500">Across all active employees</span>
          </div>
          <div className="w-full h-3 bg-slate-100 rounded-full overflow-hidden">
            <div
              className="h-full bg-teal-600 rounded-full transition-all"
              style={{ width: `${metrics?.task_completion_rate ?? 0}%` }}
            />
          </div>
        </div>

        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
          <h2 className="font-semibold text-slate-900 mb-4">Recent Audit Activities</h2>
          {metrics?.recent_activities?.length ? (
            <ul className="divide-y divide-slate-100">
              {metrics.recent_activities.map((a: any) => (
                <li key={a.id} className="py-2.5 flex items-center justify-between text-sm">
                  <span className="font-medium text-slate-700 capitalize">{a.action.replace(/_/g, ' ')}</span>
                  <span className="text-xs text-slate-400">{new Date(a.created_at).toLocaleString()}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-slate-500">No recent activities recorded.</p>
          )}
        </div>
      </div>
    </Layout>
  );
};
