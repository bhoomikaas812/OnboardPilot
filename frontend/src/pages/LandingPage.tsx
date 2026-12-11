import React from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BookOpen,
  Bot,
  CheckCircle2,
  ClipboardList,
  FileCheck2,
  MessageSquareHeart,
  ShieldCheck,
  UserCheck,
  Users,
} from 'lucide-react';

const SEVEN_AGENTS = [
  { name: 'Supervisor Agent', role: 'Orchestrates workflow state, routes requests, and coordinates specialists.', icon: Bot },
  { name: 'Profile & Onboarding Agent', role: 'Builds personalized 30/60/90-day plans by role and department.', icon: Users },
  { name: 'Documentation & Task Agent', role: 'Generates joining checklists and tracks document submissions.', icon: ClipboardList },
  { name: 'Training & Development Agent', role: 'Recommends role-based courses and tracks learning progress.', icon: BookOpen },
  { name: 'Company Policy RAG Agent', role: 'Answers policy questions strictly from uploaded PDFs with citations.', icon: FileCheck2 },
  { name: 'Employee Check-in Agent', role: 'Summarizes weekly feedback and flags onboarding blockers for HR.', icon: MessageSquareHeart },
  { name: 'Verification Agent', role: 'Audits every AI output against data and prevents unsupported claims.', icon: ShieldCheck },
];

export const LandingPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-[#F8FAFC] text-[#101B33] flex flex-col">
      {/* Navbar */}
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-lg bg-[#101B33] text-[#0D9488] flex items-center justify-center font-bold text-sm">
              OP
            </div>
            <span className="font-bold text-lg tracking-tight text-[#101B33]">OnboardPilot</span>
          </Link>
          <div className="flex items-center gap-3">
            <Link
              to="/login"
              className="px-4 py-2 text-sm font-medium text-[#64748B] hover:text-[#101B33] transition-colors"
            >
              Sign In
            </Link>
            <Link
              to="/register"
              className="px-4 py-2 text-sm font-semibold bg-[#101B33] text-white rounded-lg hover:bg-slate-800 transition-colors"
            >
              Get Started
            </Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="bg-[#101B33] text-white py-24 px-6">
        <div className="max-w-5xl mx-auto text-center">
          <span className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-[#0D9488]/15 border border-[#0D9488]/40 text-teal-300 text-xs font-semibold tracking-wide mb-6">
            <Bot className="w-3.5 h-3.5" /> 7 Cooperating LangGraph AI Agents
          </span>
          <h1 className="text-4xl md:text-6xl font-bold tracking-tight leading-tight mb-6">
            Orchestrate Every New Hire&apos;s First 90 Days with Agentic AI
          </h1>
          <p className="text-lg md:text-xl text-slate-300 max-w-3xl mx-auto mb-10 leading-relaxed">
            OnboardPilot automates 30/60/90-day onboarding plans, document verification, role-based training,
            RAG-powered policy Q&amp;A, and weekly check-ins with human-in-the-loop HR approvals.
          </p>
          <div className="flex flex-wrap justify-center gap-4">
            <Link
              to="/login"
              className="inline-flex items-center gap-2 px-7 py-3.5 rounded-xl bg-[#0D9488] text-white font-semibold hover:bg-teal-700 transition-colors shadow-sm"
            >
              Launch Workspace <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/register"
              className="inline-flex items-center gap-2 px-7 py-3.5 rounded-xl border border-white/20 text-white font-medium hover:bg-white/10 transition-colors"
            >
              Create Account
            </Link>
          </div>
        </div>
      </section>

      {/* Seven Cooperating AI Agents */}
      <section className="py-20 px-6 max-w-7xl mx-auto w-full">
        <div className="text-center mb-14">
          <span className="text-xs font-bold uppercase tracking-widest text-[#0D9488]">Multi-Agent Architecture</span>
          <h2 className="text-3xl font-bold text-[#101B33] mt-2">Seven Cooperating AI Agent Roles</h2>
          <p className="text-[#64748B] mt-2 max-w-2xl mx-auto">
            Connected in a single LangGraph workflow with shared state, conditional routing, and automated verification.
          </p>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
          {SEVEN_AGENTS.map((agent) => {
            const Icon = agent.icon;
            return (
              <div
                key={agent.name}
                className="p-6 rounded-2xl border border-slate-200 bg-white shadow-xs hover:shadow-md transition-shadow"
              >
                <div className="w-10 h-10 rounded-xl bg-teal-50 text-[#0D9488] flex items-center justify-center mb-4">
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="font-semibold text-[#101B33] mb-1.5">{agent.name}</h3>
                <p className="text-sm text-[#64748B] leading-relaxed">{agent.role}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* 30/60/90-Day Onboarding Workflow */}
      <section className="bg-white border-y border-slate-200 py-20 px-6">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-14">
            <span className="text-xs font-bold uppercase tracking-widest text-[#0D9488]">Structured Journey</span>
            <h2 className="text-3xl font-bold text-[#101B33] mt-2">30 / 60 / 90-Day Onboarding Workflow</h2>
          </div>
          <div className="grid md:grid-cols-3 gap-6">
            {[
              {
                phase: 'DAYS 1–30',
                title: 'Foundation & Compliance',
                desc: 'IT setup, document submission with HR approval, company policy Q&A, and mandatory security training.',
              },
              {
                phase: 'DAYS 31–60',
                title: 'Role Integration',
                desc: 'Role-specific learning paths, first independent deliverables, and AI-summarized weekly check-ins.',
              },
              {
                phase: 'DAYS 61–90',
                title: 'Full Ownership',
                desc: 'Cross-functional initiatives, 90-day milestone completion, and HR readiness sign-off.',
              },
            ].map((item) => (
              <div key={item.phase} className="bg-[#F8FAFC] p-7 rounded-2xl border border-slate-200">
                <span className="text-xs font-bold text-[#0D9488] tracking-wider">{item.phase}</span>
                <h3 className="font-semibold text-lg text-[#101B33] mt-2 mb-2 flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-[#0D9488]" /> {item.title}
                </h3>
                <p className="text-sm text-[#64748B] leading-relaxed">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="mt-auto bg-[#101B33] text-slate-300 py-10 px-6">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-sm">
          <div className="flex items-center gap-2">
            <UserCheck className="w-4 h-4 text-[#0D9488]" />
            <span className="font-semibold text-white">OnboardPilot</span>
            <span className="text-slate-400">— Agentic AI Employee Onboarding System</span>
          </div>
          <p className="text-xs text-slate-400">© {new Date().getFullYear()} OnboardPilot. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
};
