import { api } from '@/lib/api';

export interface AuthUser {
  id: string;
  email: string;
  display_name: string;
  role: string;
  tenant_id: string;
}

export interface LoginResponse {
  data: {
    user: AuthUser;
    access_token: string;
    refresh_token: string;
    expires_in: number;
  };
}

export interface SignupResponse {
  data: {
    user: AuthUser;
    access_token?: string;
    refresh_token?: string;
    expires_in?: number;
    email_confirmation_required?: boolean;
  };
  message: string;
}

const TOKEN_KEY = 'supportiq_token';
const REFRESH_KEY = 'supportiq_refresh';
const USER_KEY = 'supportiq_user';

export const authService = {
  async login(email: string, password: string): Promise<AuthUser> {
    const res = await api.post<LoginResponse>('/auth/login', { email, password });
    this.saveSession(res.data);
    return res.data.user;
  },

  async signup(email: string, password: string, fullName: string, role: string): Promise<AuthUser> {
    const res = await api.post<SignupResponse>('/auth/signup', {
      email,
      password,
      full_name: fullName,
      role,
    });

    // If email confirmation required, save user but skip token
    if (res.data.email_confirmation_required) {
      if (typeof window !== 'undefined') {
        localStorage.setItem(USER_KEY, JSON.stringify(res.data.user));
      }
      return res.data.user;
    }

    this.saveSession(res.data as { user: AuthUser; access_token: string; refresh_token: string });
    return res.data.user;
  },

  async refresh(): Promise<string | null> {
    const refreshToken = this.getRefreshToken();
    if (!refreshToken) return null;

    try {
      const res = await api.post<{ data: { access_token: string; refresh_token: string; expires_in: number } }>(
        '/auth/refresh',
        { refresh_token: refreshToken }
      );
      localStorage.setItem(TOKEN_KEY, res.data.access_token);
      localStorage.setItem(REFRESH_KEY, res.data.refresh_token);
      return res.data.access_token;
    } catch {
      this.clearSession();
      return null;
    }
  },

  saveSession(data: { user: AuthUser; access_token: string; refresh_token: string }) {
    if (typeof window === 'undefined') return;
    localStorage.setItem(TOKEN_KEY, data.access_token);
    localStorage.setItem(REFRESH_KEY, data.refresh_token);
    localStorage.setItem(USER_KEY, JSON.stringify(data.user));
  },

  getToken(): string | null {
    if (typeof window === 'undefined') return null;
    return localStorage.getItem(TOKEN_KEY);
  },

  getRefreshToken(): string | null {
    if (typeof window === 'undefined') return null;
    return localStorage.getItem(REFRESH_KEY);
  },

  getUser(): AuthUser | null {
    if (typeof window === 'undefined') return null;
    const raw = localStorage.getItem(USER_KEY);
    if (!raw) return null;
    try {
      return JSON.parse(raw) as AuthUser;
    } catch {
      return null;
    }
  },

  clearSession() {
    if (typeof window === 'undefined') return;
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(REFRESH_KEY);
    localStorage.removeItem(USER_KEY);
  },

  isAuthenticated(): boolean {
    return !!this.getToken();
  },

  logout() {
    this.clearSession();
    window.location.href = '/login';
  },
};
