'use client';

import { useEffect, useState } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { authService } from '@/services/auth';

// Routes only admin can access
const ADMIN_ONLY_ROUTES = ['/dashboard', '/agents', '/settings'];

// Routes admin + agent can access
const STAFF_ROUTES = ['/dashboard', '/knowledge', '/agents', '/settings', '/chat', '/tickets', '/help'];

// Routes customer can access
const CUSTOMER_ROUTES = ['/chat', '/tickets', '/help'];

interface AuthGuardProps {
  children: React.ReactNode;
  /** If set, only these roles can access the wrapped content */
  allowedRoles?: string[];
}

function getDefaultRoute(role: string): string {
  if (role === 'admin') return '/dashboard';
  return '/chat';
}

function canAccessRoute(role: string, pathname: string): boolean {
  if (role === 'admin') return true; // admin can access everything

  if (role === 'agent') {
    // Agent can access everything except admin-only routes
    return !ADMIN_ONLY_ROUTES.some((r) => pathname === r || pathname.startsWith(r + '/'));
  }

  // Customer (viewer) — only customer routes
  return CUSTOMER_ROUTES.some((r) => pathname === r || pathname.startsWith(r + '/'));
}

export function AuthGuard({ children, allowedRoles }: AuthGuardProps) {
  const router = useRouter();
  const pathname = usePathname();
  const [state, setState] = useState<'loading' | 'authorized' | 'redirecting'>('loading');

  useEffect(() => {
    const token = authService.getToken();
    const user = authService.getUser();

    if (!token || !user) {
      setState('redirecting');
      router.replace('/login');
      return;
    }

    // Check explicit role restriction from layout
    if (allowedRoles && !allowedRoles.includes(user.role)) {
      setState('redirecting');
      router.replace(getDefaultRoute(user.role));
      return;
    }

    // Check route-level access
    if (!canAccessRoute(user.role, pathname)) {
      setState('redirecting');
      router.replace(getDefaultRoute(user.role));
      return;
    }

    setState('authorized');
  }, [router, allowedRoles, pathname]);

  if (state === 'loading' || state === 'redirecting') {
    return (
      <div className="flex items-center justify-center h-screen bg-bg">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-brand" />
      </div>
    );
  }

  return <>{children}</>;
}
