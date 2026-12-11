import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { BookOpen, Bot, CheckSquare, FileText } from 'lucide-react';
import apiClient from '../api/client';
import { Layout } from '../components/Layout';
import { useAuth } from '../context/AuthContext';

export const EmployeeDashboard: React.FC = () => {
  const { user } = useAuth();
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

  return (
    <Layout>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-900">Welcome, {user?.full_name}</h1>
        <p className="text-sm text-slate-500 mt-1">Track your 30/60/90-day onboarding milestones, documents, and training</p>
      </div>

      {!metrics?.has_profile ? (
        <div className="bg-amber-50 border border-amber-200 rounded-xl p-6 text-amber-800 text-sm">
          Your employee profile has not been linked yet. Please contact HR to complete your onboarding setup.
        </div>
      ) : (
        <>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-8">
            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-xs font-medium text-slate-500 uppercase">Onboarding Progress</p>
              <p className="text-3xl font-bold text-teal-600 mt-2">{metrics.task_completion_rate}%</p>
              <p className="text-xs text-slate-500 mt-1">{metrics.completed_tasks} of {metrics.total_tasks} tasks done</p>
            </div>
            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-xs font-medium text-slate-500 uppercase">Pending Tasks</p>
              <p className="text-3xl font-bold text-slate-900 mt-2">{metrics.pending_tasks}</p>
              <Link to="/onboarding" className="text-xs text-teal-600 font-medium hover:underline mt-1 inline-block">
                View tasks →
              </Link>
            </div>
            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-xs font-medium text-slate-500 uppercase">Documents Approved</p>
              <p className="text-3xl font-bold text-slate-900 mt-2">
                {metrics.approved_documents}/{metrics.total_documents}
              </p>
              <Link to="/documents" className="text-xs text-teal-600 font-medium hover:underline mt-1 inline-block">
                Manage documents →
              </Link>
            </div>
            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-xs font-medium text-slate-500 uppercase">Assigned Training</p>
              <p className="text-3xl font-bold text-slate-900 mt-2">
                {metrics.completed_trainings}/{metrics.total_trainings}
              </p>
              <Link to="/training" className="text-xs text-teal-600 font-medium hover:underline mt-1 inline-block">
                Open courses →
              </Link>
            </div>
          </div>

          <div className="grid md:grid-cols-2 gap-6">
            <Link
              to="/policy-assistant"
              className="bg-slate-900 text-white p-6 rounded-xl shadow-sm hover:bg-slate-800 transition-colors flex items-start gap-4"
            >
              <div className="w-11 h-11 rounded-lg bg-teal-500/20 text-teal-400 flex items-center justify-center shrink-0">
                <Bot className="w-6 h-6" />
              </div>
              <div>
                <h3 className="font-semibold text-lg">AI Policy Assistant</h3>
                <p className="text-sm text-slate-300 mt-1">
                  Ask questions about leave, remote work, or benefits. Answers are verified against company policy PDFs.
                </p>
              </div>
            </Link>

            <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm flex items-start gap-4">
              <div className="w-11 h-11 rounded-lg bg-teal-50 text-teal-700 flex items-center justify-center shrink-0">
                <CheckSquare className="w-6 h-6" />
              </div>
              <div>
                <h3 className="font-semibold text-slate-900 text-lg">Quick Actions</h3>
                <div className="flex flex-wrap gap-2 mt-3">
                  <Link to="/documents" className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-100 text-xs font-medium text-slate-700 hover:bg-slate-200">
                    <FileText className="w-3.5 h-3.5" /> Upload Document
                  </Link>
                  <Link to="/training" className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-100 text-xs font-medium text-slate-700 hover:bg-slate-200">
                    <BookOpen className="w-3.5 h-3.5" /> Continue Training
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </>
      )}
    </Layout>
  );
};
