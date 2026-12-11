import React, { useEffect, useState } from 'react';
import { Check, X } from 'lucide-react';
import apiClient from '../api/client';
import { Layout } from '../components/Layout';
import { StatusBadge } from '../components/StatusBadge';
import type { HRApproval } from '../types';

export const ApprovalsPage: React.FC = () => {
  const [approvals, setApprovals] = useState<HRApproval[]>([]);
  const [loading, setLoading] = useState(true);

  const loadApprovals = async () => {
    setLoading(true);
    try {
      const res = await apiClient.get<HRApproval[]>('/api/approvals');
      setApprovals(res.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadApprovals();
  }, []);

  const decide = async (id: number, decision: 'approved' | 'rejected') => {
    await apiClient.post(`/api/approvals/${id}/decide`, {
      decision,
      comment: `Reviewed by HR Admin (${decision})`,
    });
    await loadApprovals();
  };

  return (
    <Layout>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900">Human-in-the-Loop HR Approvals</h1>
        <p className="text-sm text-slate-500 mt-1">Review sensitive actions proposed by AI agents before execution</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-x-auto">
        {loading ? (
          <div className="p-10 text-center text-sm text-slate-500">Loading approval queue...</div>
        ) : approvals.length === 0 ? (
          <div className="p-10 text-center text-sm text-slate-500">No approval requests found.</div>
        ) : (
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-xs font-semibold text-slate-600 uppercase">
                <th className="py-3.5 px-4">Employee</th>
                <th className="py-3.5 px-4">Action Type</th>
                <th className="py-3.5 px-4">Requested By</th>
                <th className="py-3.5 px-4">Status</th>
                <th className="py-3.5 px-4 text-right">Decision</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-sm">
              {approvals.map((a) => (
                <tr key={a.id}>
                  <td className="py-3.5 px-4 font-medium text-slate-900">{a.employee_name || `Employee #${a.employee_id}`}</td>
                  <td className="py-3.5 px-4 capitalize text-slate-700">{a.action_type.replace(/_/g, ' ')}</td>
                  <td className="py-3.5 px-4 text-xs font-mono text-slate-500">{a.requested_by_agent || 'System'}</td>
                  <td className="py-3.5 px-4">
                    <StatusBadge status={a.status} />
                  </td>
                  <td className="py-3.5 px-4 text-right space-x-2">
                    {a.status === 'pending' ? (
                      <>
                        <button
                          onClick={() => decide(a.id, 'approved')}
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-teal-600 text-white text-xs font-medium hover:bg-teal-700"
                        >
                          <Check className="w-3.5 h-3.5" /> Approve
                        </button>
                        <button
                          onClick={() => decide(a.id, 'rejected')}
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-rose-600 text-white text-xs font-medium hover:bg-rose-700"
                        >
                          <X className="w-3.5 h-3.5" /> Reject
                        </button>
                      </>
                    ) : (
                      <span className="text-xs text-slate-400">
                        {a.reviewed_at ? new Date(a.reviewed_at).toLocaleDateString() : 'Completed'}
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </Layout>
  );
};
