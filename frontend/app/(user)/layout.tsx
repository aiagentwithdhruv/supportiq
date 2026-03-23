'use client';

import { useEffect, useState } from 'react';
import { Sidebar, type SidebarVariant } from "@/components/layout/sidebar";
import { Header } from "@/components/layout/header";
import { AuthGuard } from "@/components/auth/auth-guard";
import { authService, type AuthUser } from "@/services/auth";

function getRoleVariant(role?: string): SidebarVariant {
  if (role === 'admin') return 'admin';
  if (role === 'agent') return 'agent';
  return 'customer';
}

export default function UserLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const [user, setUser] = useState<AuthUser | null>(null);

  useEffect(() => {
    setUser(authService.getUser());
  }, []);

  return (
    <AuthGuard>
      <div className="flex h-screen bg-bg overflow-hidden">
        <Sidebar variant={getRoleVariant(user?.role)} />
        <div className="flex flex-col flex-1 min-w-0">
          <Header displayName={user?.display_name ?? 'User'} />
          <main className="flex-1 overflow-y-auto p-6">
            {children}
          </main>
        </div>
      </div>
    </AuthGuard>
  );
}
