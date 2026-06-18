import React, { useEffect } from 'react';
import { X } from 'lucide-react';
import { Clausula } from './ClausulaItem';

interface ClausulaModalProps {
  clausula: Clausula;
  onClose: () => void;
  searchQuery?: string;
}

export const ClausulaModal = ({ clausula, onClose, searchQuery = '' }: ClausulaModalProps) => {
  // Función para resaltar la búsqueda ignorando acentos
  const highlightText = (text: string, search: string) => {
    if (!search.trim()) return text;
    
    // Función auxiliar para escapar regex
    const escapeRegExp = (string: string) => {
      return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    };

    // Crea la cadena regex para un término individual insensible a acentos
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

    // Si tiene '&', separamos y hacemos un OR entre los términos
    const terms = search.includes('&')
      ? search.split('&').map(t => t.trim()).filter(Boolean)
      : [search.trim()];

    if (terms.length === 0) return text;

    // Crear un patrón único combinando todos los términos con '|'
    const combinedPattern = terms.map(t => getAccentInsensitivePattern(t)).join('|');
    const regex = new RegExp(`(${combinedPattern})`, 'gi');
    
    const parts = text.split(regex);
    
    return parts.map((part, i) =>
      regex.test(part) ? (
        <mark key={i} className="bg-yellow-300 text-black font-bold rounded px-0.5">
          {part}
        </mark>
      ) : (
        part
      )
    );
  };

  // El JSON ya viene limpio y con los párrafos formados y separados por dobles saltos de línea (\n\n)
  const getParagraphs = (text: string) => {
    if (!text) return [];
    
    // Separamos por bloques de texto (doble salto de línea o salto simple si es necesario)
    const blocks = text.split(/\n\s*\n/);
    
    return blocks.map(block => {
      const trimmed = block.trim();
      // Si el bloque entero está en mayúsculas, lo consideramos un subtítulo menor
      const isSubtitle = trimmed === trimmed.toUpperCase() && /[A-ZÁÉÍÓÚÑ]/.test(trimmed) && trimmed.length < 150;
      // Detectamos si es una tabla ASCII
      const isTable = trimmed.startsWith('|') || trimmed.startsWith('+') || (trimmed.split('\n')[0] || '').includes('|');
      return { text: trimmed, isHeader: isSubtitle, isTable: isTable };
    }).filter(p => p.text.length > 0);
  };

  const paragraphs = getParagraphs(clausula.contenido);

  // Bloquear el scroll del body cuando el modal está abierto
  useEffect(() => {
    document.body.style.overflow = 'hidden';
    return () => {
      document.body.style.overflow = 'unset';
    };
  }, []);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 bg-black/60 backdrop-blur-sm animate-in fade-in duration-200">
      {/* Fondo oscuro clickable para cerrar */}
      <div className="absolute inset-0" onClick={onClose}></div>
      
      {/* Contenedor principal del modal */}
      <div className="relative bg-white w-full max-w-2xl max-h-[85vh] rounded-2xl shadow-2xl flex flex-col overflow-hidden transform scale-100 animate-in zoom-in-95 duration-200">
        
        {/* Cabecera del modal */}
        <div className="flex items-start justify-between px-6 py-4 border-b border-gray-200 bg-gray-50/80">
          <div>
            <div className="text-emerald-600 font-mono text-sm font-bold tracking-widest mb-1">
              CLÁUSULA {clausula.numero}
            </div>
            <h2 className="text-xl sm:text-2xl font-extrabold text-gray-900 leading-tight">
              {highlightText(clausula.titulo, searchQuery)}
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-2 -mr-2 text-gray-400 hover:text-gray-700 hover:bg-gray-200 rounded-full transition-colors flex-shrink-0"
            aria-label="Cerrar"
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        {/* Contenido scrolleable */}
        <div className="px-6 py-6 overflow-y-auto text-base sm:text-lg text-gray-800 leading-relaxed bg-white">
          <div className="mb-6 inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-100 text-emerald-800 text-xs font-bold uppercase tracking-wider">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
            Página Ref: {clausula.pagina}
          </div>
          <div className="mt-2 text-justify">
            {paragraphs.map((para, idx) => {
              if (para.isTable) {
                return (
                  <div key={idx} className="my-6 overflow-x-auto border border-neutral-200 bg-neutral-50 p-4 rounded-xl shadow-inner font-mono text-[9px] sm:text-[11px] md:text-xs text-neutral-800 leading-normal whitespace-pre text-left">
                    {highlightText(para.text, searchQuery)}
                  </div>
                );
              }
              return para.isHeader ? (
                <strong key={idx} className="block mt-6 mb-2 text-emerald-900 text-lg">
                  {highlightText(para.text, searchQuery)}
                </strong>
              ) : (
                <p key={idx} className="mb-4 last:mb-0">
                  {highlightText(para.text, searchQuery)}
                </p>
              );
            })}
          </div>
        </div>
        
        {/* Pie del modal */}
        <div className="px-6 py-4 border-t border-gray-200 bg-gray-50 flex justify-end">
          <button
            onClick={onClose}
            className="px-6 py-2 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-lg shadow-sm transition-colors"
          >
            Entendido
          </button>
        </div>
      </div>
    </div>
  );
};
