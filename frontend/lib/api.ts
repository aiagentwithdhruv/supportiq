import { authService } from '@/services/auth';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? '/api/v1';

type RequestMethod = 'GET' | 'POST' | 'PATCH' | 'PUT' | 'DELETE';

interface ApiOptions {
  method?: RequestMethod;
  body?: unknown;
  token?: string;
  skipAuth?: boolean;
}

interface ApiError {
  code: string;
  message: string;
  details?: unknown;
}

export class ApiException extends Error {
  readonly status: number;
  readonly code: string;
  readonly details: unknown;

  constructor(status: number, error: ApiError) {
    super(error.message);
    this.name = 'ApiException';
    this.status = status;
    this.code = error.code;
    this.details = error.details;
  }
}

async function request<T>(path: string, options: ApiOptions = {}): Promise<T> {
  const { method = 'GET', body, token, skipAuth = false } = options;

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };

  // Auto-inject auth token: explicit token > stored token
  const authToken = token ?? (skipAuth ? null : authService.getToken());
  if (authToken) {
    headers['Authorization'] = `Bearer ${authToken}`;
  }

  const res = await fetch(`${BASE_URL}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  // If 401, try refreshing token once
  if (res.status === 401 && !skipAuth) {
    const newToken = await authService.refresh();
    if (newToken) {
      headers['Authorization'] = `Bearer ${newToken}`;
      const retry = await fetch(`${BASE_URL}${path}`, {
        method,
        headers,
        body: body !== undefined ? JSON.stringify(body) : undefined,
      });
      if (retry.ok) {
        if (retry.status === 204) return undefined as T;
        return retry.json() as Promise<T>;
      }
    }
    // Refresh failed — clear session and redirect
    authService.logout();
    throw new ApiException(401, { code: 'UNAUTHORIZED', message: 'Session expired' });
  }

  if (!res.ok) {
    const error = (await res.json().catch(() => ({
      code: 'UNKNOWN_ERROR',
      message: 'An unexpected error occurred',
    }))) as ApiError;
    throw new ApiException(res.status, error);
  }

  if (res.status === 204) {
    return undefined as T;
  }

  return res.json() as Promise<T>;
}

export const api = {
  get: <T>(path: string, token?: string) => request<T>(path, { token }),
  post: <T>(path: string, body: unknown, token?: string) =>
    request<T>(path, { method: 'POST', body, token }),
  patch: <T>(path: string, body: unknown, token?: string) =>
    request<T>(path, { method: 'PATCH', body, token }),
  put: <T>(path: string, body: unknown, token?: string) =>
    request<T>(path, { method: 'PUT', body, token }),
  delete: <T>(path: string, token?: string) =>
    request<T>(path, { method: 'DELETE', token }),
  // For multipart uploads (no Content-Type header — browser sets boundary)
  upload: async <T>(path: string, formData: FormData): Promise<T> => {
    const authToken = authService.getToken();
    const headers: Record<string, string> = {};
    if (authToken) {
      headers['Authorization'] = `Bearer ${authToken}`;
    }
    const res = await fetch(`${BASE_URL}${path}`, {
      method: 'POST',
      headers,
      body: formData,
    });
    if (!res.ok) {
      const error = (await res.json().catch(() => ({
        code: 'UPLOAD_ERROR',
        message: 'Upload failed',
      }))) as ApiError;
      throw new ApiException(res.status, error);
    }
    return res.json() as Promise<T>;
  },
};
