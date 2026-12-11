import React, { useEffect, useState } from 'react';
import { CheckCircle2, Circle } from 'lucide-react';
import apiClient from '../api/client';
import { Layout } from '../components/Layout';
import { StatusBadge } from '../components/StatusBadge';
import type { OnboardingPlan, OnboardingTask } from '../types';

export const OnboardingManagement: React.FC = () => {
  const [plans, setPlans] = useState<OnboardingPlan[]>([]);
  const [tasks, setTasks] = useState<OnboardingTask[]>([]);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    setLoading(true);
    try {
      const [pRes, tRes] = await Promise.all([
        apiClient.get<OnboardingPlan[]>('/api/onboarding/plans'),
        apiClient.get<OnboardingTask[]>('/api/onboarding/tasks'),
      ]);
      setPlans(pRes.data);
      setTasks(tRes.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const toggleTask = async (task: OnboardingTask) => {
    const nextStatus = task.status === 'completed' ? 'pending' : 'completed';
    await apiClient.patch(`/api/onboarding/tasks/${task.id}`, { status: nextStatus });
    await loadData();
  };

  return (
    <Layout>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900">Onboarding Plans &amp; Tasks</h1>
        <p className="text-sm text-slate-500 mt-1">30 / 60 / 90-day milestones and joining checklist</p>
      </div>

      {loading ? (
        <div className="p-10 text-center text-slate-500 text-sm">Loading onboarding data...</div>
      ) : (
        <div className="space-y-8">
          {plans.map((plan) => (
            <div key={plan.id} className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                <h2 className="text-lg font-semibold text-slate-900">{plan.title}</h2>
                <StatusBadge status={plan.status} />
              </div>
              {plan.summary && <p className="text-sm text-slate-600 mb-5">{plan.summary}</p>}

              <div className="grid md:grid-cols-3 gap-4">
                {[
                  { label: 'First 30 Days', items: plan.milestones_30 },
                  { label: 'Days 31–60', items: plan.milestones_60 },
                  { label: 'Days 61–90', items: plan.milestones_90 },
                ].map((col) => (
                  <div key={col.label} className="bg-slate-50 rounded-lg p-4 border border-slate-200">
                    <h3 className="text-xs font-bold uppercase tracking-wider text-teal-700 mb-3">{col.label}</h3>
                    <ul className="space-y-2 text-sm text-slate-700">
                      {col.items.map((m, i) => (
                        <li key={i} className="flex items-start gap-2">
                          <span className="text-teal-600 font-bold">•</span>
                          <span>{m}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
          ))}

          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
            <h2 className="text-lg font-semibold text-slate-900 mb-4">Onboarding Tasks</h2>
            {tasks.length === 0 ? (
              <p className="text-sm text-slate-500">No tasks assigned yet.</p>
            ) : (
              <div className="divide-y divide-slate-100">
                {tasks.map((task) => (
                  <div key={task.id} className="py-3.5 flex items-center justify-between gap-4">
                    <div className="flex items-start gap-3">
                      <button onClick={() => toggleTask(task)} className="mt-0.5 text-teal-600">
                        {task.status === 'completed' ? (
                          <CheckCircle2 className="w-5 h-5" />
                        ) : (
                          <Circle className="w-5 h-5 text-slate-300 hover:text-teal-500" />
                        )}
                      </button>
                      <div>
                        <p className={`text-sm font-medium ${task.status === 'completed' ? 'line-through text-slate-400' : 'text-slate-900'}`}>
                          {task.title}
                        </p>
                        {task.description && <p className="text-xs text-slate-500 mt-0.5">{task.description}</p>}
                      </div>
                    </div>
                    <div className="flex items-center gap-3 shrink-0">
                      {task.due_date && <span className="text-xs text-slate-400">Due {task.due_date}</span>}
                      <StatusBadge status={task.status} />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </Layout>
  );
};
