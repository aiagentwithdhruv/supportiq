'use client';

import { useEffect, useState } from 'react';
import { Sidebar } from "@/components/layout/sidebar";
import { Header } from "@/components/layout/header";
import { authService, type AuthUser } from "@/services/auth";

export default function AdminLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const [user, setUser] = useState<AuthUser | null>(null);

  useEffect(() => {
    setUser(authService.getUser());
  }, []);

  return (
    <div className="flex h-screen bg-bg overflow-hidden">
      <Sidebar variant="admin" />
      <div className="flex flex-col flex-1 min-w-0">
        <Header displayName={user?.display_name ?? 'Admin'} />
        <main className="flex-1 overflow-y-auto p-6">
          {children}
        </main>
      </div>
    </div>
  );
}
