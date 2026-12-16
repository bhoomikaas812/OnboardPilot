import React, { createContext, useContext, useEffect, useState } from 'react';
import apiClient from '../api/client';
import type { User } from '../types';

interface AuthContextType {
  user: User | null;
  token: string | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<User>;
  register: (fullName: string, email: string, password: string, role: string, hrInviteCode?: string) => Promise<User>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(() => {
    const saved = localStorage.getItem('onboardpilot_user');
    return saved ? JSON.parse(saved) : null;
  });
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('onboardpilot_token'));
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    const verify = async () => {
      if (!token) {
        setLoading(false);
        return;
      }
      try {
        const res = await apiClient.get<User>('/api/auth/me');
        setUser(res.data);
        localStorage.setItem('onboardpilot_user', JSON.stringify(res.data));
      } catch {
        setToken(null);
        setUser(null);
        localStorage.removeItem('onboardpilot_token');
        localStorage.removeItem('onboardpilot_user');
      } finally {
        setLoading(false);
      }
    };
    verify();
  }, [token]);

  const login = async (email: string, password: string): Promise<User> => {
    const res = await apiClient.post('/api/auth/login', { email, password });
    const { access_token, user: loggedUser } = res.data;
    localStorage.setItem('onboardpilot_token', access_token);
    localStorage.setItem('onboardpilot_user', JSON.stringify(loggedUser));
    setToken(access_token);
    setUser(loggedUser);
    return loggedUser;
  };

  const register = async (
    fullName: string,
    email: string,
    password: string,
    role: string,
    hrInviteCode?: string
  ): Promise<User> => {
    const res = await apiClient.post('/api/auth/register', {
      full_name: fullName,
      email,
      password,
      role,
      ...(hrInviteCode ? { hr_invite_code: hrInviteCode } : {}),
    });
    const { access_token, user: newUser } = res.data;
    localStorage.setItem('onboardpilot_token', access_token);
    localStorage.setItem('onboardpilot_user', JSON.stringify(newUser));
    setToken(access_token);
    setUser(newUser);
    return newUser;
  };

  const logout = () => {
    localStorage.removeItem('onboardpilot_token');
    localStorage.removeItem('onboardpilot_user');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
};
