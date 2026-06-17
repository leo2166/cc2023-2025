import React from 'react';
import * as Icons from 'lucide-react';
import { ChevronRight } from 'lucide-react';

interface KpiCardProps {
  title: string;
  value: string;
  color: 'green' | 'blue' | 'yellow';
  icon: keyof typeof Icons;
  onClick?: () => void;
}

export const KpiCard = ({ title, value, color, icon, onClick }: KpiCardProps) => {
  const IconComponent = Icons[icon] as React.ComponentType<{ className?: string }>;

  const colorStyles = {
    green: {
      border: 'border-emerald-500/30 hover:border-emerald-400',
      text: 'text-emerald-400',
      glow: 'shadow-emerald-950/20 hover:shadow-emerald-500/10',
      bgIcon: 'bg-emerald-500/10 text-emerald-400',
      badge: 'bg-emerald-500/10 text-emerald-400',
    },
    blue: {
      border: 'border-blue-500/30 hover:border-blue-400',
      text: 'text-blue-400',
      glow: 'shadow-blue-950/20 hover:shadow-blue-500/10',
      bgIcon: 'bg-blue-500/10 text-blue-400',
      badge: 'bg-blue-500/10 text-blue-400',
    },
    yellow: {
      border: 'border-amber-500/30 hover:border-amber-400',
      text: 'text-amber-400',
      glow: 'shadow-amber-950/20 hover:shadow-amber-500/10',
      bgIcon: 'bg-amber-500/10 text-amber-400',
      badge: 'bg-amber-500/10 text-amber-400',
    },
  };

  const style = colorStyles[color];
  const isClickable = !!onClick;

  return (
    <div
      onClick={onClick}
      role={isClickable ? 'button' : undefined}
      tabIndex={isClickable ? 0 : undefined}
      onKeyDown={isClickable ? (e) => { if (e.key === 'Enter' || e.key === ' ') onClick?.(); } : undefined}
      className={`
        bg-neutral-900/60 backdrop-blur-md p-6 rounded-xl border ${style.border} ${style.glow}
        shadow-xl hover:scale-[1.02] transition-all duration-300 flex items-center justify-between
        ${isClickable ? 'cursor-pointer focus:outline-none focus:ring-2 focus:ring-white/20 active:scale-[0.98]' : ''}
      `}
    >
      <div className="flex-1">
        <h3 className="text-neutral-400 text-xs font-semibold uppercase tracking-wider">{title}</h3>
        <p className="text-white text-xl font-extrabold mt-2 tracking-tight leading-tight">{value}</p>
        {isClickable && (
          <div className={`mt-3 inline-flex items-center gap-1 text-xs font-semibold ${style.text}`}>
            Ver cláusula <ChevronRight className="w-3.5 h-3.5" />
          </div>
        )}
      </div>
      {IconComponent && (
        <div className={`p-3 rounded-lg ${style.bgIcon} ml-4 flex-shrink-0`}>
          <IconComponent className="w-6 h-6" />
        </div>
      )}
    </div>
  );
};