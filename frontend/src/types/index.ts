export type UserRole = 'hr_admin' | 'employee';

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  employee_id?: number | null;
  created_at: string;
}

export interface Department {
  id: number;
  name: string;
  description?: string | null;
}

export interface Employee {
  id: number;
  user_id: number;
  employee_code: string;
  full_name: string;
  email: string;
  department_id?: number | null;
  department_name?: string | null;
  designation: string;
  joining_date: string;
  manager_name?: string | null;
  phone?: string | null;
  location?: string | null;
  onboarding_status: string;
  is_active: boolean;
  activation_status?: string;
  activation_link?: string | null;
  created_at: string;
}

export interface OnboardingPlan {
  id: number;
  employee_id: number;
  title: string;
  summary?: string | null;
  milestones_30: string[];
  milestones_60: string[];
  milestones_90: string[];
  status: string;
  generated_by_agent: string;
  created_at: string;
}

export interface OnboardingTask {
  id: number;
  employee_id: number;
  plan_id?: number | null;
  title: string;
  description?: string | null;
  category: string;
  phase: string;
  due_date?: string | null;
  status: 'pending' | 'in_progress' | 'completed' | 'overdue';
  priority: string;
  completed_at?: string | null;
  created_at: string;
}

export interface EmployeeDocument {
  id: number;
  employee_id: number;
  document_type: string;
  file_name?: string | null;
  file_size?: number | null;
  mime_type?: string | null;
  status: 'pending' | 'submitted' | 'approved' | 'rejected';
  review_notes?: string | null;
  submitted_at?: string | null;
  reviewed_at?: string | null;
  created_at: string;
}

export interface TrainingCourse {
  id: number;
  title: string;
  description?: string | null;
  target_designation?: string | null;
  department_name?: string | null;
  duration_hours: number;
  provider: string;
  created_at: string;
}

export interface EmployeeTraining {
  id: number;
  employee_id: number;
  employee_name?: string | null;
  course_id: number;
  course_title?: string | null;
  course_description?: string | null;
  duration_hours?: number | null;
  status: 'assigned' | 'in_progress' | 'completed';
  progress_percent: number;
  recommended_by_agent?: string | null;
  assigned_at: string;
  completed_at?: string | null;
}

export interface CompanyPolicy {
  id: number;
  title: string;
  category: string;
  file_name: string;
  total_pages: number;
  created_at: string;
}

export interface PolicyReference {
  policy_id: number;
  policy_title: string;
  page_number: number;
  excerpt: string;
  score: number;
}

export interface PolicyAnswer {
  question: string;
  answer: string;
  references: PolicyReference[];
  verified: boolean;
  verification_notes?: string | null;
  agents_invoked: string[];
}

export interface CheckIn {
  id: number;
  employee_id: number;
  employee_name?: string | null;
  week_number: number;
  mood_score: number;
  accomplishments: string;
  challenges?: string | null;
  support_needed?: string | null;
  ai_summary?: string | null;
  follow_up_actions?: string | null;
  hr_reviewed: string;
  created_at: string;
}

export interface HRApproval {
  id: number;
  employee_id: number;
  employee_name?: string | null;
  action_type: string;
  entity_type: string;
  entity_id: number;
  proposed_changes?: Record<string, unknown> | null;
  requested_by_agent?: string | null;
  status: 'pending' | 'approved' | 'rejected';
  reviewer_id?: number | null;
  review_comment?: string | null;
  reviewed_at?: string | null;
  created_at: string;
}
