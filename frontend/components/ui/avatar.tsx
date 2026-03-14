import { clsx } from 'clsx';

interface AvatarProps {
  name: string;
  src?: string;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

const SIZE_CLASSES = {
  sm: 'w-7 h-7 text-xs',
  md: 'w-9 h-9 text-sm',
  lg: 'w-12 h-12 text-base',
};

function getInitials(name: string): string {
  return name
    .split(' ')
    .map((n) => n[0])
    .slice(0, 2)
    .join('')
    .toUpperCase();
}

function Avatar({ name, src, size = 'md', className }: AvatarProps) {
  const sizeClass = SIZE_CLASSES[size];

  if (src) {
    return (
      // eslint-disable-next-line @next/next/no-img-element
      <img
        src={src}
        alt={name}
        className={clsx(
          'rounded-full object-cover flex-shrink-0',
          sizeClass,
          className
        )}
      />
    );
  }

  return (
    <div
      aria-label={name}
      className={clsx(
        'rounded-full bg-brand/10 text-brand font-semibold flex items-center justify-center flex-shrink-0 select-none',
        sizeClass,
        className
      )}
    >
      {getInitials(name)}
    </div>
  );
}

export { Avatar };
export type { AvatarProps };
