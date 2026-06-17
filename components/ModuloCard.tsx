import React from 'react';
import { ClausulaItem, Clausula } from './ClausulaItem';
import { BookOpen } from 'lucide-react';

export interface Modulo {
  id: string;
  titulo: string;
  clausulas: Clausula[];
}

interface ModuloCardProps {
  modulo: Modulo;
  searchQuery?: string;
  onSelectClausula: (clausula: Clausula) => void;
}

export const ModuloCard = ({ modulo, searchQuery = '', onSelectClausula }: ModuloCardProps) => {
  if (modulo.clausulas.length === 0) return null;

  return (
    <div className="bg-neutral-900/30 backdrop-blur-md p-6 rounded-2xl border border-neutral-800 shadow-xl transition-all duration-300 relative overflow-hidden group hover:border-emerald-500/20">
      
      {/* Background Glow */}
      <div className="absolute top-0 right-0 w-32 h-32 bg-emerald-500/5 rounded-full blur-[50px] pointer-events-none group-hover:bg-emerald-500/10 transition-colors" />

      <div className="flex items-center gap-3 mb-6 border-b border-neutral-800/80 pb-4 relative z-10">
        <div className="p-2 bg-neutral-800 rounded-lg text-emerald-400">
          <BookOpen className="w-5 h-5" />
        </div>
        <div>
          <span className="text-[10px] text-emerald-500/80 font-mono font-bold tracking-widest uppercase block mb-1">
            Módulo {modulo.id}
          </span>
          <h2 className="text-xl font-bold tracking-wide text-neutral-100">
            {modulo.titulo}
          </h2>
        </div>
      </div>
      
      <div className="relative z-10">
        {modulo.clausulas.map((clausula, index) => (
          <ClausulaItem 
            key={index} 
            clausula={{...clausula, moduloId: modulo.id}} 
            searchQuery={searchQuery} 
            onSelect={onSelectClausula} 
          />
        ))}
      </div>
    </div>
  );
};
