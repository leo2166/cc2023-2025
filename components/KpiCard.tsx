import React from 'react';
import * as Icons from 'lucide-react';

interface KpiCardProps {
  title: string;
  value: string;
  color: 'green' | 'blue' | 'yellow';
  icon: keyof typeof Icons;
}

export const KpiCard = ({ title, value, color, icon }: KpiCardProps) => {
  const IconComponent = Icons[icon] as React.ComponentType<{ className?: string }>;

  const colorStyles = {
    green: {
      border: 'border-emerald-500/30 hover:border-emerald-400',
      text: 'text-emerald-400',
      glow: 'shadow-emerald-950/20 hover:shadow-emerald-500/10',
      bgIcon: 'bg-emerald-500/10 text-emerald-400',
    },
    blue: {
      border: 'border-blue-500/30 hover:border-blue-400',
      text: 'text-blue-400',
      glow: 'shadow-blue-950/20 hover:shadow-blue-500/10',
      bgIcon: 'bg-blue-500/10 text-blue-400',
    },
    yellow: {
      border: 'border-amber-500/30 hover:border-amber-400',
      text: 'text-amber-400',
      glow: 'shadow-amber-950/20 hover:shadow-amber-500/10',
      bgIcon: 'bg-amber-500/10 text-amber-400',
    },
  };

  const style = colorStyles[color];

  return (
    <div className={`bg-neutral-900/60 backdrop-blur-md p-6 rounded-xl border ${style.border} ${style.glow} shadow-xl hover:scale-[1.02] transition-all duration-300 flex items-center justify-between`}>
      <div>
        <h3 className="text-neutral-400 text-xs font-semibold uppercase tracking-wider">{title}</h3>
        <p className="text-white text-2xl font-extrabold mt-2 tracking-tight">{value}</p>
      </div>
      {IconComponent && (
        <div className={`p-3 rounded-lg ${style.bgIcon}`}>
          <IconComponent className="w-6 h-6" />
        </div>
      )}
    </div>
  );
};