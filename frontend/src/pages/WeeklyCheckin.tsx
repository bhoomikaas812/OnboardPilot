import React, { useEffect, useState } from 'react';
import apiClient from '../api/client';
import { Layout } from '../components/Layout';
import { StatusBadge } from '../components/StatusBadge';
import { useAuth } from '../context/AuthContext';
import type { CheckIn } from '../types';

export const WeeklyCheckin: React.FC = () => {
  const { user } = useAuth();
  const isHR = user?.role === 'hr_admin';
  const [checkins, setCheckins] = useState<CheckIn[]>([]);
  const [weekNumber, setWeekNumber] = useState(1);
  const [moodScore, setMoodScore] = useState(4);
  const [accomplishments, setAccomplishments] = useState('');
  const [challenges, setChallenges] = useState('');
  const [supportNeeded, setSupportNeeded] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const loadCheckins = async () => {
    const res = await apiClient.get<CheckIn[]>('/api/checkins');
    setCheckins(res.data);
  };

  useEffect(() => {
    loadCheckins();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await apiClient.post('/api/checkins', {
        week_number: weekNumber,
        mood_score: moodScore,
        accomplishments,
        challenges,
        support_needed: supportNeeded,
      });
      setAccomplishments('');
      setChallenges('');
      setSupportNeeded('');
      await loadCheckins();
    } finally {
      setSubmitting(false);
    }
  };

  const markReviewed = async (id: number) => {
    await apiClient.patch(`/api/checkins/${id}/review`);
    await loadCheckins();
  };

  return (
    <Layout>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900">Weekly Check-ins</h1>
        <p className="text-sm text-slate-500 mt-1">AI-summarized weekly progress and onboarding feedback</p>
      </div>

      {!isHR && (
        <form onSubmit={handleSubmit} className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm mb-8 space-y-4">
          <h2 className="font-semibold text-slate-900">Submit Weekly Check-in</h2>
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Week Number</label>
              <input
                type="number"
                min={1}
                max={52}
                value={weekNumber}
                onChange={(e) => setWeekNumber(Number(e.target.value))}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Mood / Confidence (1–5)</label>
              <select
                value={moodScore}
                onChange={(e) => setMoodScore(Number(e.target.value))}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              >
                <option value={5}>5 — Great</option>
                <option value={4}>4 — Good</option>
                <option value={3}>3 — Neutral</option>
                <option value={2}>2 — Struggling</option>
                <option value={1}>1 — Blocked</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Key Accomplishments</label>
            <textarea
              required
              rows={2}
              value={accomplishments}
              onChange={(e) => setAccomplishments(e.target.value)}
              className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              placeholder="What did you complete this week?"
            />
          </div>
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Challenges / Blockers</label>
              <input
                value={challenges}
                onChange={(e) => setChallenges(e.target.value)}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Support Needed</label>
              <input
                value={supportNeeded}
                onChange={(e) => setSupportNeeded(e.target.value)}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              />
            </div>
          </div>
          <button
            type="submit"
            disabled={submitting}
            className="px-5 py-2.5 rounded-lg bg-slate-900 text-white text-sm font-medium hover:bg-slate-800 disabled:opacity-50"
          >
            {submitting ? 'Submitting & Analyzing...' : 'Submit Check-in'}
          </button>
        </form>
      )}

      <div className="space-y-4">
        {checkins.map((c) => (
          <div key={c.id} className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
            <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
              <div>
                <span className="font-semibold text-slate-900">
                  {c.employee_name || `Employee #${c.employee_id}`} — Week {c.week_number}
                </span>
                <span className="ml-3 text-xs text-slate-500">Mood: {c.mood_score}/5</span>
              </div>
              <div className="flex items-center gap-2">
                <StatusBadge status={c.hr_reviewed} />
                {isHR && c.hr_reviewed === 'pending' && (
                  <button
                    onClick={() => markReviewed(c.id)}
                    className="px-2.5 py-1 rounded bg-teal-600 text-white text-xs font-medium"
                  >
                    Mark Reviewed
                  </button>
                )}
              </div>
            </div>
            <p className="text-sm text-slate-700 mb-2">
              <strong className="text-slate-900">Accomplishments:</strong> {c.accomplishments}
            </p>
            {c.ai_summary && (
              <div className="mt-3 p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-700 space-y-1">
                <p><strong>AI Check-in Summary:</strong> {c.ai_summary}</p>
                {c.follow_up_actions && <p><strong>Suggested Follow-up:</strong> {c.follow_up_actions}</p>}
              </div>
            )}
          </div>
        ))}
      </div>
    </Layout>
  );
};
