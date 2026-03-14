'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { clsx } from 'clsx';
import {
  MessageSquare,
  Ticket,
  HelpCircle,
  BarChart3,
  BookOpen,
  Users,
  Settings,
  LogOut,
} from 'lucide-react';

interface NavItem {
  label: string;
  href: string;
  icon: React.ElementType;
}

const USER_NAV: NavItem[] = [
  { label: 'Chat', href: '/chat', icon: MessageSquare },
  { label: 'Tickets', href: '/tickets', icon: Ticket },
  { label: 'Help Center', href: '/help', icon: HelpCircle },
];

const ADMIN_NAV: NavItem[] = [
  { label: 'Dashboard', href: '/dashboard', icon: BarChart3 },
  { label: 'Knowledge Base', href: '/knowledge', icon: BookOpen },
  { label: 'Agents', href: '/agents', icon: Users },
  { label: 'Settings', href: '/settings', icon: Settings },
];

interface SidebarProps {
  variant: 'user' | 'admin';
}

function NavSection({ label, items, pathname }: { label: string; items: NavItem[]; pathname: string }) {
  return (
    <div>
      <p className="px-2 pb-2 pt-4 first:pt-0 text-[11px] font-semibold text-text-muted uppercase tracking-wider">
        {label}
      </p>
      {items.map((item) => {
        const Icon = item.icon;
        const isActive = pathname === item.href || pathname.startsWith(item.href + '/');

        return (
          <Link
            key={item.href}
            href={item.href}
            className={clsx(
              'flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-colors duration-100',
              isActive
                ? 'bg-brand/10 text-brand'
                : 'text-text-muted hover:text-text-primary hover:bg-bg'
            )}
          >
            <Icon size={18} strokeWidth={isActive ? 2 : 1.75} />
            {item.label}
          </Link>
        );
      })}
    </div>
  );
}

export function Sidebar({ variant }: SidebarProps) {
  const pathname = usePathname();

  return (
    <aside className="w-64 h-screen bg-surface border-r border-border flex flex-col flex-shrink-0">
      {/* Logo */}
      <div className="h-16 flex items-center px-5 border-b border-border">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-brand flex items-center justify-center flex-shrink-0">
            <span className="text-white text-xs font-bold">AI</span>
          </div>
          <span className="text-sm font-semibold text-text-primary leading-tight">
            Support Copilot
          </span>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {variant === 'admin' ? (
          <>
            <NavSection label="Admin" items={ADMIN_NAV} pathname={pathname} />
            <NavSection label="Support" items={USER_NAV} pathname={pathname} />
          </>
        ) : (
          USER_NAV.map((item) => {
            const Icon = item.icon;
            const isActive = pathname === item.href || pathname.startsWith(item.href + '/');
            return (
              <Link
                key={item.href}
                href={item.href}
                className={clsx(
                  'flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-colors duration-100',
                  isActive
                    ? 'bg-brand/10 text-brand'
                    : 'text-text-muted hover:text-text-primary hover:bg-bg'
                )}
              >
                <Icon size={18} strokeWidth={isActive ? 2 : 1.75} />
                {item.label}
              </Link>
            );
          })
        )}
      </nav>

      {/* Sign out */}
      <div className="px-3 py-4 border-t border-border">
        <button
          onClick={() => {
            localStorage.clear();
            window.location.href = '/login';
          }}
          className="flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium text-text-muted hover:text-error hover:bg-error/5 transition-colors duration-100 w-full"
        >
          <LogOut size={18} strokeWidth={1.75} />
          Sign out
        </button>
      </div>
    </aside>
  );
}
