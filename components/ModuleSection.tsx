import React from 'react';

interface ModuleSectionProps {
  title: string;
  items: string[];
  color: 'green' | 'blue' | 'yellow';
  searchQuery?: string;
  scope?: string;
}

export const ModuleSection = ({ title, items, color, searchQuery = '', scope }: ModuleSectionProps) => {
  const borderColors = {
    green: 'border-emerald-500/20 hover:border-emerald-500/40',
    blue: 'border-blue-500/20 hover:border-blue-500/40',
    yellow: 'border-amber-500/20 hover:border-amber-500/40',
  };

  const titleColors = {
    green: 'text-emerald-400',
    blue: 'text-blue-400',
    yellow: 'text-amber-400',
  };

  const bulletColors = {
    green: 'bg-emerald-500/20 text-emerald-400',
    blue: 'bg-blue-500/20 text-blue-400',
    yellow: 'bg-amber-500/20 text-amber-400',
  };

  // Función para resaltar la coincidencia de texto
  const highlightText = (text: string, search: string) => {
    if (!search.trim()) return text;
    const regex = new RegExp(`(${search.replace(/[-\/\\^$*+?.()|[\]{}]/g, '\\$&')})`, 'gi');
    const parts = text.split(regex);
    return parts.map((part, i) => 
      regex.test(part) ? (
        <mark key={i} className="bg-yellow-500/30 text-yellow-200 rounded px-0.5">
          {part}
        </mark>
      ) : (
        part
      )
    );
  };

  return (
    <div className={`bg-neutral-900/40 backdrop-blur-md p-6 rounded-xl border ${borderColors[color]} shadow-lg transition-all duration-300`}>
      <div className="flex justify-between items-center mb-4 border-b border-neutral-800/80 pb-3">
        <h2 className={`text-lg font-bold tracking-wide ${titleColors[color]}`}>{title}</h2>
        {scope && (
          <span className="text-[10px] bg-neutral-800 text-neutral-400 px-2 py-0.5 rounded-full font-mono">
            {scope}
          </span>
        )}
      </div>
      {items.length === 0 ? (
        <p className="text-neutral-500 text-sm italic py-4">No se encontraron resultados.</p>
      ) : (
        <ul className="space-y-3.5">
          {items.map((item, index) => (
            <li key={index} className="text-neutral-300 text-sm leading-relaxed flex items-start">
              <span className={`flex-shrink-0 w-2 h-2 rounded-full mt-2 mr-3 ${bulletColors[color].split(' ')[0]}`} />
              <span className="flex-1">{highlightText(item, searchQuery)}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};