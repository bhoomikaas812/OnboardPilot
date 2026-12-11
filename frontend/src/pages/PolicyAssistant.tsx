import React, { useEffect, useState } from 'react';
import { Bot, FileText, Send, ShieldCheck, Sparkles, Upload, User as UserIcon } from 'lucide-react';
import apiClient from '../api/client';
import { Layout } from '../components/Layout';
import { useAuth } from '../context/AuthContext';
import type { CompanyPolicy, PolicyAnswer } from '../types';

interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  answerData?: PolicyAnswer;
}

export const PolicyAssistant: React.FC = () => {
  const { user } = useAuth();
  const isHR = user?.role === 'hr_admin';
  const [policies, setPolicies] = useState<CompanyPolicy[]>([]);
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: 'assistant',
      content:
        'Hello! I am the Company Policy RAG Agent. Ask me anything about leave, remote work, benefits, or company policies.',
    },
  ]);
  const [question, setQuestion] = useState('');
  const [asking, setAsking] = useState(false);

  const [policyTitle, setPolicyTitle] = useState('');
  const [policyFile, setPolicyFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);

  const loadPolicies = async () => {
    const res = await apiClient.get<CompanyPolicy[]>('/api/policies');
    setPolicies(res.data);
  };

  useEffect(() => {
    loadPolicies();
  }, []);

  const handleAsk = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim() || asking) return;
    const q = question.trim();
    setQuestion('');
    setMessages((prev) => [...prev, { role: 'user', content: q }]);
    setAsking(true);
    try {
      const res = await apiClient.post<PolicyAnswer>('/api/policies/ask', { question: q });
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: res.data.answer, answerData: res.data },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: 'Sorry, I encountered an error searching company policies.' },
      ]);
    } finally {
      setAsking(false);
    }
  };

  const handleUploadPolicy = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!policyFile || !policyTitle) return;
    setUploading(true);
    try {
      const fd = new FormData();
      fd.append('title', policyTitle);
      fd.append('category', 'HR Policy');
      fd.append('file', policyFile);
      await apiClient.post('/api/policies/upload', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setPolicyTitle('');
      setPolicyFile(null);
      await loadPolicies();
    } finally {
      setUploading(false);
    }
  };

  return (
    <Layout>
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-[#101B33]">AI Policy Assistant (RAG)</h1>
          <p className="text-sm text-[#64748B] mt-1">
            Coordinated by Supervisor → Policy RAG Agent → Verifier Agent
          </p>
        </div>
        <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-teal-50 border border-teal-200 text-[#0D9488] text-xs font-medium">
          <Sparkles className="w-3.5 h-3.5" /> Grounded in Uploaded PDFs
        </span>
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Chat Panel */}
        <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 shadow-sm flex flex-col h-[620px] overflow-hidden">
          <div className="px-5 py-3.5 border-b border-slate-200 bg-white flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-[#101B33] text-[#0D9488] flex items-center justify-center">
                <Bot className="w-4 h-4" />
              </div>
              <div>
                <p className="text-sm font-semibold text-[#101B33]">Policy RAG Assistant</p>
                <p className="text-xs text-[#64748B]">Answers strictly from verified company documents</p>
              </div>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-5 space-y-5 bg-[#F8FAFC]">
            {messages.map((m, i) => (
              <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div
                  className={`max-w-[85%] rounded-2xl p-4 text-sm shadow-xs ${
                    m.role === 'user'
                      ? 'bg-[#101B33] text-white rounded-br-sm'
                      : 'bg-white border border-slate-200 text-slate-800 rounded-bl-sm'
                  }`}
                >
                  <div className="flex items-center justify-between gap-3 mb-2">
                    <div className="flex items-center gap-1.5 text-xs font-semibold">
                      {m.role === 'user' ? (
                        <span className="inline-flex items-center gap-1 text-teal-300">
                          <UserIcon className="w-3.5 h-3.5" /> You
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-[#0D9488]">
                          <Bot className="w-3.5 h-3.5" /> Policy RAG Agent
                        </span>
                      )}
                    </div>
                    {m.answerData && (
                      <span
                        className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium ${
                          m.answerData.verified
                            ? 'bg-teal-50 text-[#0D9488] border border-teal-200'
                            : 'bg-amber-50 text-amber-700 border border-amber-200'
                        }`}
                      >
                        <ShieldCheck className="w-3 h-3" />
                        {m.answerData.verified ? 'Verified' : 'Needs Review'}
                      </span>
                    )}
                  </div>

                  <p className="whitespace-pre-wrap leading-relaxed">{m.content}</p>

                  {m.answerData?.references && m.answerData.references.length > 0 && (
                    <div className="mt-4 pt-3 border-t border-slate-200 space-y-2">
                      <p className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
                        Supporting Policy Citations
                      </p>
                      {m.answerData.references.map((ref, idx) => (
                        <div
                          key={idx}
                          className="text-xs bg-[#F8FAFC] p-3 rounded-xl border border-slate-200"
                        >
                          <div className="flex items-center justify-between gap-2 mb-1">
                            <span className="font-semibold text-[#101B33]">
                              {ref.policy_title}
                            </span>
                            <span className="px-2 py-0.5 rounded bg-slate-200/70 text-[#101B33] font-medium text-[11px]">
                              Page {ref.page_number}
                            </span>
                          </div>
                          <p className="text-[#64748B] leading-relaxed line-clamp-2">{ref.excerpt}</p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}
            {asking && (
              <div className="flex justify-start">
                <div className="bg-white border border-slate-200 rounded-2xl px-4 py-3 text-xs text-[#64748B] shadow-xs">
                  Searching indexed policy documents...
                </div>
              </div>
            )}
          </div>

          <form onSubmit={handleAsk} className="p-4 border-t border-slate-200 bg-white flex gap-3">
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask e.g. 'What is the annual leave policy?'"
              className="flex-1 px-4 py-2.5 rounded-xl border border-slate-300 text-sm text-[#101B33] placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-[#0D9488] focus:border-transparent"
            />
            <button
              type="submit"
              disabled={asking || !question.trim()}
              className="px-5 py-2.5 rounded-xl bg-[#0D9488] text-white text-sm font-semibold hover:bg-teal-700 disabled:opacity-50 transition-colors inline-flex items-center gap-2 shadow-xs"
            >
              <Send className="w-4 h-4" /> Ask
            </button>
          </form>
        </div>

        {/* Indexed Policies */}
        <div className="space-y-6">
          {isHR && (
            <form
              onSubmit={handleUploadPolicy}
              className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-3.5"
            >
              <h2 className="font-semibold text-[#101B33] text-sm">Upload Policy PDF</h2>
              <input
                required
                value={policyTitle}
                onChange={(e) => setPolicyTitle(e.target.value)}
                placeholder="Policy Title"
                className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-[#0D9488]"
              />
              <input
                type="file"
                accept=".pdf"
                required
                onChange={(e) => setPolicyFile(e.target.files?.[0] || null)}
                className="w-full text-xs text-[#64748B] file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:text-xs file:font-medium file:bg-slate-100 file:text-[#101B33] hover:file:bg-slate-200"
              />
              <button
                type="submit"
                disabled={uploading}
                className="w-full py-2.5 rounded-xl bg-[#101B33] text-white text-sm font-medium hover:bg-slate-800 disabled:opacity-50 inline-flex items-center justify-center gap-1.5 transition-colors"
              >
                <Upload className="w-4 h-4" /> {uploading ? 'Indexing...' : 'Upload & Index PDF'}
              </button>
            </form>
          )}

          <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
            <h2 className="font-semibold text-[#101B33] text-sm mb-3">Indexed Company Policies</h2>
            <div className="space-y-2.5">
              {policies.map((p) => (
                <div
                  key={p.id}
                  className="p-3.5 rounded-xl bg-[#F8FAFC] border border-slate-200 flex items-start gap-3"
                >
                  <FileText className="w-4 h-4 text-[#0D9488] mt-0.5 shrink-0" />
                  <div>
                    <p className="text-xs font-semibold text-[#101B33]">{p.title}</p>
                    <p className="text-xs text-[#64748B] mt-0.5">
                      {p.total_pages} pages • {p.category}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
};
