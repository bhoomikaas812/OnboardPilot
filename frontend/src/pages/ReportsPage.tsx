import React, { useEffect, useState } from 'react';
import apiClient from '../api/client';
import { Layout } from '../components/Layout';

export const ReportsPage: React.FC = () => {
  const [metrics, setMetrics] = useState<any>(null);

  useEffect(() => {
    apiClient.get('/api/reports/dashboard').then((res) => setMetrics(res.data));
  }, []);

  return (
    <Layout>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900">Onboarding Reports &amp; Analytics</h1>
        <p className="text-sm text-slate-500 mt-1">30/60/90-day completion, documents, and check-in metrics</p>
      </div>

      {metrics && (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
            <p className="text-xs font-medium text-slate-500 uppercase">Task Completion Rate</p>
            <p className="text-3xl font-bold text-teal-600 mt-2">{metrics.task_completion_rate ?? 0}%</p>
          </div>
          <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
            <p className="text-xs font-medium text-slate-500 uppercase">Pending Documents</p>
            <p className="text-3xl font-bold text-amber-600 mt-2">{metrics.pending_documents ?? 0}</p>
          </div>
          <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
            <p className="text-xs font-medium text-slate-500 uppercase">Weekly Check-ins Logged</p>
            <p className="text-3xl font-bold text-slate-900 mt-2">{metrics.total_checkins ?? 0}</p>
          </div>
        </div>
      )}
    </Layout>
  );
};
