import { Avatar } from '@/components/ui/avatar';

interface HeaderProps {
  title?: string;
  displayName: string;
}

export function Header({ title, displayName }: HeaderProps) {
  return (
    <header className="h-16 bg-surface border-b border-border px-6 flex items-center justify-between flex-shrink-0">
      {/* Left: page title slot */}
      <div>
        {title && (
          <h2 className="text-sm font-semibold text-text-primary">{title}</h2>
        )}
      </div>

      {/* Right: user info */}
      <div className="flex items-center gap-3">
        <span className="text-sm text-text-muted hidden sm:block">{displayName}</span>
        <Avatar name={displayName} size="sm" />
      </div>
    </header>
  );
}
