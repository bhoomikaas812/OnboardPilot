import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { ProtectedRoute } from './components/ProtectedRoute';
import { AuthProvider } from './context/AuthContext';
import { ActivateAccountPage } from './pages/ActivateAccountPage';
import { ApprovalsPage } from './pages/ApprovalsPage';
import { DocumentManagement } from './pages/DocumentManagement';
import { EmployeeDashboard } from './pages/EmployeeDashboard';
import { EmployeeManagement } from './pages/EmployeeManagement';
import { HRDashboard } from './pages/HRDashboard';
import { LandingPage } from './pages/LandingPage';
import { LoginPage } from './pages/LoginPage';
import { OnboardingManagement } from './pages/OnboardingManagement';
import { PolicyAssistant } from './pages/PolicyAssistant';
import { RegisterPage } from './pages/RegisterPage';
import { ReportsPage } from './pages/ReportsPage';
import { TrainingManagement } from './pages/TrainingManagement';
import { WeeklyCheckin } from './pages/WeeklyCheckin';

export function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/activate" element={<ActivateAccountPage />} />

          <Route
            path="/hr/dashboard"
            element={
              <ProtectedRoute allowedRoles={['hr_admin']}>
                <HRDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/hr/employees"
            element={
              <ProtectedRoute allowedRoles={['hr_admin']}>
                <EmployeeManagement />
              </ProtectedRoute>
            }
          />
          <Route
            path="/hr/approvals"
            element={
              <ProtectedRoute allowedRoles={['hr_admin']}>
                <ApprovalsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/reports"
            element={
              <ProtectedRoute allowedRoles={['hr_admin']}>
                <ReportsPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/employee/dashboard"
            element={
              <ProtectedRoute allowedRoles={['employee']}>
                <EmployeeDashboard />
              </ProtectedRoute>
            }
          />

          <Route
            path="/onboarding"
            element={
              <ProtectedRoute>
                <OnboardingManagement />
              </ProtectedRoute>
            }
          />
          <Route
            path="/documents"
            element={
              <ProtectedRoute>
                <DocumentManagement />
              </ProtectedRoute>
            }
          />
          <Route
            path="/training"
            element={
              <ProtectedRoute>
                <TrainingManagement />
              </ProtectedRoute>
            }
          />
          <Route
            path="/policy-assistant"
            element={
              <ProtectedRoute>
                <PolicyAssistant />
              </ProtectedRoute>
            }
          />
          <Route
            path="/checkins"
            element={
              <ProtectedRoute>
                <WeeklyCheckin />
              </ProtectedRoute>
            }
          />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
