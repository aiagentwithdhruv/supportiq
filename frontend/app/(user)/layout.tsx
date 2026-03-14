'use client';

import { useEffect, useState } from 'react';
import { Sidebar } from "@/components/layout/sidebar";
import { Header } from "@/components/layout/header";
import { authService, type AuthUser } from "@/services/auth";

export default function UserLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const [user, setUser] = useState<AuthUser | null>(null);

  useEffect(() => {
    setUser(authService.getUser());
  }, []);

  const isAdmin = user?.role === 'admin';

  return (
    <div className="flex h-screen bg-bg overflow-hidden">
      <Sidebar variant={isAdmin ? 'admin' : 'user'} />
      <div className="flex flex-col flex-1 min-w-0">
        <Header displayName={user?.display_name ?? 'User'} />
        <main className="flex-1 overflow-y-auto p-6">
          {children}
        </main>
      </div>
    </div>
  );
}
