import React, { useEffect, useState } from 'react';
import { UserPlus } from 'lucide-react';
import apiClient from '../api/client';
import { Layout } from '../components/Layout';
import { StatusBadge } from '../components/StatusBadge';
import { useAuth } from '../context/AuthContext';
import type { Employee, EmployeeTraining, TrainingCourse } from '../types';

export const TrainingManagement: React.FC = () => {
  const { user } = useAuth();
  const isHR = user?.role === 'hr_admin';
  const [courses, setCourses] = useState<TrainingCourse[]>([]);
  const [assignments, setAssignments] = useState<EmployeeTraining[]>([]);
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [message, setMessage] = useState('');

  const [assignModalCourse, setAssignModalCourse] = useState<TrainingCourse | null>(null);
  const [selectedEmployeeIds, setSelectedEmployeeIds] = useState<number[]>([]);
  const [assigning, setAssigning] = useState(false);

  const loadData = async () => {
    const requests: Promise<any>[] = [
      apiClient.get<TrainingCourse[]>('/api/training/courses'),
      apiClient.get<EmployeeTraining[]>('/api/training/assignments'),
    ];
    if (isHR) {
      requests.push(apiClient.get<Employee[]>('/api/employees'));
    }
    const [cRes, aRes, eRes] = await Promise.all(requests);
    setCourses(cRes.data);
    setAssignments(aRes.data);
    if (eRes) setEmployees(eRes.data);
  };

  useEffect(() => {
    loadData();
  }, [isHR]);

  const createCourse = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiClient.post('/api/training/courses', { title, description, duration_hours: 3 });
    setTitle('');
    setDescription('');
    setMessage('Course added to catalog.');
    await loadData();
  };

  const toggleEmployee = (id: number) => {
    setSelectedEmployeeIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const handleAssignSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!assignModalCourse || selectedEmployeeIds.length === 0) return;
    setAssigning(true);
    setMessage('');
    try {
      const res = await apiClient.post('/api/training/assign-bulk', {
        course_id: assignModalCourse.id,
        employee_ids: selectedEmployeeIds,
      });
      setAssignModalCourse(null);
      setSelectedEmployeeIds([]);
      setMessage(
        `Assigned "${assignModalCourse.title}" to ${res.data.created} employee(s)` +
          (res.data.skipped > 0 ? ` (${res.data.skipped} already assigned).` : '.')
      );
      await loadData();
    } finally {
      setAssigning(false);
    }
  };

  const updateProgress = async (id: number, status: 'in_progress' | 'completed', progress_percent: number) => {
    await apiClient.patch(`/api/training/assignments/${id}`, { status, progress_percent });
    await loadData();
  };

  return (
    <Layout>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-[#101B33]">Training &amp; Development</h1>
        <p className="text-sm text-[#64748B] mt-1">Role-based learning paths recommended by the Training Agent</p>
      </div>

      {message && (
        <div className="mb-4 p-3.5 rounded-xl bg-teal-50 border border-teal-200 text-teal-800 text-sm">
          {message}
        </div>
      )}

      {isHR && (
        <form onSubmit={createCourse} className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm mb-6 grid sm:grid-cols-3 gap-4 items-end">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Course Title</label>
            <input
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              placeholder="e.g. Secure Coding Practices"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Description</label>
            <input
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              placeholder="Short summary"
            />
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-[#101B33] text-white text-sm font-medium hover:bg-slate-800">
            + Add Course
          </button>
        </form>
      )}

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
          <h2 className="font-semibold text-[#101B33] mb-4">
            {isHR ? 'Assigned Training' : 'My Training'}
          </h2>
          {assignments.length === 0 ? (
            <p className="text-sm text-[#64748B]">No training courses assigned yet.</p>
          ) : (
            <div className="space-y-4">
              {assignments.map((a) => (
                <div key={a.id} className="p-4 rounded-xl border border-slate-200 bg-[#F8FAFC]">
                  <div className="flex items-center justify-between gap-2 mb-1">
                    <h3 className="font-medium text-[#101B33] text-sm">{a.course_title}</h3>
                    <StatusBadge status={a.status} />
                  </div>
                  {isHR && a.employee_name && (
                    <p className="text-xs text-[#64748B] mb-2">Employee: {a.employee_name}</p>
                  )}
                  <div className="w-full h-2 bg-slate-200 rounded-full overflow-hidden mb-3">
                    <div className="h-full bg-[#0D9488]" style={{ width: `${a.progress_percent}%` }} />
                  </div>
                  <div className="flex items-center justify-between text-xs text-[#64748B]">
                    <span>{a.progress_percent}% complete</span>
                    {!isHR && a.status !== 'completed' && (
                      <div className="flex items-center gap-3">
                        {a.status === 'assigned' && (
                          <button
                            onClick={() => updateProgress(a.id, 'in_progress', 50)}
                            className="text-blue-600 font-medium hover:underline"
                          >
                            Start Course
                          </button>
                        )}
                        <button
                          onClick={() => updateProgress(a.id, 'completed', 100)}
                          className="text-[#0D9488] font-medium hover:underline"
                        >
                          Mark Completed
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
          <h2 className="font-semibold text-[#101B33] mb-4">Course Catalog</h2>
          <div className="divide-y divide-slate-100">
            {courses.map((c) => (
              <div key={c.id} className="py-3.5 flex items-start justify-between gap-4">
                <div>
                  <p className="font-medium text-[#101B33] text-sm">{c.title}</p>
                  <p className="text-xs text-[#64748B] mt-0.5">{c.description}</p>
                  <p className="text-xs text-[#0D9488] mt-1">
                    {c.duration_hours} hrs • {c.provider}
                  </p>
                </div>
                {isHR && (
                  <button
                    onClick={() => {
                      setAssignModalCourse(c);
                      setSelectedEmployeeIds([]);
                    }}
                    className="shrink-0 inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#0D9488] text-white text-xs font-medium hover:bg-teal-700"
                  >
                    <UserPlus className="w-3.5 h-3.5" /> Assign Course
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {assignModalCourse && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-xl">
            <h2 className="text-lg font-semibold text-[#101B33] mb-1">Assign Course</h2>
            <p className="text-xs text-[#64748B] mb-4">{assignModalCourse.title}</p>
            <form onSubmit={handleAssignSubmit} className="space-y-4">
              <div className="max-h-60 overflow-y-auto border border-slate-200 rounded-xl divide-y divide-slate-100">
                {employees.map((emp) => (
                  <label
                    key={emp.id}
                    className="flex items-center gap-3 p-3 hover:bg-slate-50 cursor-pointer text-sm"
                  >
                    <input
                      type="checkbox"
                      checked={selectedEmployeeIds.includes(emp.id)}
                      onChange={() => toggleEmployee(emp.id)}
                      className="rounded border-slate-300 text-[#0D9488] focus:ring-[#0D9488]"
                    />
                    <div>
                      <p className="font-medium text-[#101B33]">{emp.full_name}</p>
                      <p className="text-xs text-[#64748B]">{emp.designation}</p>
                    </div>
                  </label>
                ))}
              </div>
              <div className="flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setAssignModalCourse(null)}
                  className="px-4 py-2 rounded-lg border border-slate-300 text-sm text-slate-700"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={assigning || selectedEmployeeIds.length === 0}
                  className="px-4 py-2 rounded-lg bg-[#101B33] text-white text-sm font-medium disabled:opacity-50"
                >
                  {assigning ? 'Assigning...' : `Assign (${selectedEmployeeIds.length})`}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </Layout>
  );
};
