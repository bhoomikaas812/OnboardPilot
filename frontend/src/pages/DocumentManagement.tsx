import React, { useEffect, useState } from 'react';
import { Upload } from 'lucide-react';
import apiClient from '../api/client';
import { Layout } from '../components/Layout';
import { StatusBadge } from '../components/StatusBadge';
import { useAuth } from '../context/AuthContext';
import type { EmployeeDocument } from '../types';

export const DocumentManagement: React.FC = () => {
  const { user } = useAuth();
  const isHR = user?.role === 'hr_admin';
  const [docs, setDocs] = useState<EmployeeDocument[]>([]);
  const [docType, setDocType] = useState('Government ID Proof');
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [msg, setMsg] = useState('');

  const loadDocs = async () => {
    const res = await apiClient.get<EmployeeDocument[]>('/api/documents');
    setDocs(res.data);
  };

  useEffect(() => {
    loadDocs();
  }, []);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setUploading(true);
    setMsg('');
    try {
      const formData = new FormData();
      formData.append('document_type', docType);
      formData.append('file', file);
      await apiClient.post('/api/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setFile(null);
      setMsg('Document uploaded and sent for HR verification.');
      await loadDocs();
    } finally {
      setUploading(false);
    }
  };

  const handleReview = async (id: number, status: 'approved' | 'rejected') => {
    await apiClient.patch(`/api/documents/${id}/review`, { status });
    await loadDocs();
  };

  return (
    <Layout>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900">Document Management</h1>
        <p className="text-sm text-slate-500 mt-1">Upload onboarding documents and track HR verification status</p>
      </div>

      {!isHR && (
        <form onSubmit={handleUpload} className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm mb-6">
          <h2 className="font-semibold text-slate-900 mb-4">Submit New Document</h2>
          {msg && <div className="mb-3 p-3 rounded-lg bg-teal-50 text-teal-800 text-sm">{msg}</div>}
          <div className="grid sm:grid-cols-3 gap-4 items-end">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Document Type</label>
              <select
                value={docType}
                onChange={(e) => setDocType(e.target.value)}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              >
                <option>Government ID Proof</option>
                <option>Tax Withholding Form</option>
                <option>Signed NDA</option>
                <option>Bank Direct Deposit</option>
                <option>Offer Letter</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">File (PDF, PNG, JPG, DOCX)</label>
              <input
                type="file"
                required
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="w-full text-sm text-slate-600"
              />
            </div>
            <button
              type="submit"
              disabled={uploading || !file}
              className="inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-slate-900 text-white text-sm font-medium hover:bg-slate-800 disabled:opacity-50"
            >
              <Upload className="w-4 h-4" />
              {uploading ? 'Uploading...' : 'Upload Document'}
            </button>
          </div>
        </form>
      )}

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-slate-200 bg-slate-50 text-xs font-semibold text-slate-600 uppercase">
              <th className="py-3.5 px-4">Document Type</th>
              <th className="py-3.5 px-4">File Name</th>
              <th className="py-3.5 px-4">Status</th>
              <th className="py-3.5 px-4">Submitted</th>
              {isHR && <th className="py-3.5 px-4 text-right">HR Review</th>}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 text-sm">
            {docs.map((d) => (
              <tr key={d.id}>
                <td className="py-3.5 px-4 font-medium text-slate-900">{d.document_type}</td>
                <td className="py-3.5 px-4 text-slate-600">{d.file_name || 'Not uploaded'}</td>
                <td className="py-3.5 px-4">
                  <StatusBadge status={d.status} />
                </td>
                <td className="py-3.5 px-4 text-slate-500 text-xs">
                  {d.submitted_at ? new Date(d.submitted_at).toLocaleDateString() : '—'}
                </td>
                {isHR && (
                  <td className="py-3.5 px-4 text-right space-x-2">
                    {d.status === 'submitted' && (
                      <>
                        <button
                          onClick={() => handleReview(d.id, 'approved')}
                          className="px-2.5 py-1 rounded bg-teal-600 text-white text-xs font-medium hover:bg-teal-700"
                        >
                          Approve
                        </button>
                        <button
                          onClick={() => handleReview(d.id, 'rejected')}
                          className="px-2.5 py-1 rounded bg-rose-600 text-white text-xs font-medium hover:bg-rose-700"
                        >
                          Reject
                        </button>
                      </>
                    )}
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Layout>
  );
};
