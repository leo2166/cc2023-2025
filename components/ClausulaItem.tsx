import React from 'react';
import { ChevronRight } from 'lucide-react';

export interface Clausula {
  numero: string;
  titulo: string;
  pagina: string;
  contenido: string;
  moduloId?: string; // Para identificar de dónde viene en búsquedas globales
}

interface ClausulaItemProps {
  clausula: Clausula;
  searchQuery: string;
  onSelect: (clausula: Clausula) => void;
}

export const ClausulaItem = ({ clausula, searchQuery, onSelect }: ClausulaItemProps) => {
  const highlightText = (text: string, search: string) => {
    if (!search.trim()) return text;
    
    const escapeRegExp = (string: string) => {
      return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    };

    const getAccentInsensitivePattern = (term: string) => {
      const accentMap: Record<string, string> = {
        'a': '[aáAÁ]', 'e': '[eéEÉ]', 'i': '[iíIÍ]', 'o': '[oóOÓ]', 'u': '[uúüUÚÜ]', 'n': '[nñNÑ]',
        'A': '[aáAÁ]', 'E': '[eéEÉ]', 'I': '[iíIÍ]', 'O': '[oóOÓ]', 'U': '[uúüUÚÜ]', 'N': '[nñNÑ]'
      };
      
      const normalizedTerm = term.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
      let regexStr = '';
      for (const char of normalizedTerm) {
        if (accentMap[char]) {
          regexStr += accentMap[char];
        } else {
          regexStr += escapeRegExp(char);
        }
      }
      return regexStr;
    };

    const terms = search.includes('&')
      ? search.split('&').map(t => t.trim()).filter(Boolean)
      : [search.trim()];

    if (terms.length === 0) return text;

    const combinedPattern = terms.map(t => getAccentInsensitivePattern(t)).join('|');
    const regex = new RegExp(`(${combinedPattern})`, 'gi');
    
    const parts = text.split(regex);
    
    return parts.map((part, i) =>
      regex.test(part) ? (
        <mark key={i} className="bg-emerald-500/40 text-emerald-100 rounded px-0.5">
          {part}
        </mark>
      ) : (
        part
      )
    );
  };

  return (
    <div className="border border-neutral-800/60 rounded-lg overflow-hidden bg-neutral-900/40 mb-3 transition-colors hover:border-emerald-500/30 group">
      <button
        onClick={() => onSelect(clausula)}
        className="w-full text-left px-4 py-4 flex justify-between items-center bg-neutral-900/50 hover:bg-neutral-800/50 transition-colors focus:outline-none"
      >
        <div className="pr-4">
          <span className="text-emerald-400 font-mono text-xs font-bold mr-2">
            CLÁUSULA {clausula.numero}
          </span>
          <span className="text-neutral-200 font-semibold text-sm group-hover:text-emerald-300 transition-colors">
            {highlightText(clausula.titulo, searchQuery)}
          </span>
        </div>
        <div className="flex-shrink-0 text-neutral-500 group-hover:text-emerald-400 transition-colors">
          <ChevronRight className="w-5 h-5" />
        </div>
      </button>
    </div>
  );
};
