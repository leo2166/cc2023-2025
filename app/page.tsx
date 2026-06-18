'use client';

import React, { useState, useMemo, useEffect, useRef } from 'react';
import { KpiCard } from '@/components/KpiCard';
import { ModuloCard, Modulo } from '@/components/ModuloCard';
import { ClausulaModal } from '@/components/ClausulaModal';
import { Clausula } from '@/components/ClausulaItem';
import { Search, Sparkles, FileText, ChevronRight } from 'lucide-react';

// JSON de la convención colectiva
import convencionData from '@/data/convencion_colectiva.json';

// ─────────────────────────────────────────────────────────────────────────────
// Helpers
// ─────────────────────────────────────────────────────────────────────────────

/** Todas las cláusulas aplanadas, con el campo moduloId. */
const allClausulas: Clausula[] = (convencionData.modulos as any[]).flatMap(
  (modulo: any) =>
    (modulo.clausulas as any[]).map((c: any) => ({
      ...c,
      moduloId: modulo.id,
      moduloTitulo: modulo.titulo,
    }))
);

/**
 * Busca la primera cláusula que cumpla una condición.
 * Prioriza módulos en MAYÚSCULAS (la versión más completa).
 */
function findClausula(predicate: (c: any) => boolean): Clausula | null {
  // Ordenar módulos: primero los de título en mayúsculas (versión actualizada)
  const mods = [...(convencionData.modulos as any[])].sort((a, b) => {
    const aUpper = a.titulo === a.titulo.toUpperCase() ? -1 : 1;
    const bUpper = b.titulo === b.titulo.toUpperCase() ? -1 : 1;
    return aUpper - bUpper;
  });

  for (const modulo of mods) {
    const found = (modulo.clausulas as any[]).find(predicate);
    if (found) return { ...found, moduloId: modulo.id, moduloTitulo: modulo.titulo };
  }
  return null;
}

// Cláusulas para los KPI cards (calculadas una sola vez)
const clausulaAumento = findClausula(
  (c) => c.titulo?.toUpperCase().includes('AUMENTO GENERAL DE SALARIO')
);

const clausulaAnexoC = findClausula(
  (c) => c.titulo?.trim().toUpperCase() === 'ANEXO "C"'
);

const clausulaAnexoD = findClausula(
  (c) => c.titulo?.trim().toUpperCase() === 'ANEXO "D"'
);

// ─────────────────────────────────────────────────────────────────────────────
// Componente principal
// ─────────────────────────────────────────────────────────────────────────────

export default function Dashboard() {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedClausula, setSelectedClausula] = useState<Clausula | null>(null);
  const searchContainerRef = useRef<HTMLDivElement>(null);

  // Función para normalizar texto (quitar acentos)
  const removeAccents = (str: string) => {
    return str ? str.normalize("NFD").replace(/[\u0300-\u036f]/g, "") : "";
  };

  // Lógica de búsqueda plana para el dropdown flotante
  const flatSearchResults = useMemo(() => {
    const rawQuery = searchQuery.toLowerCase().trim();
    if (!rawQuery) return [];

    const normalizedQuery = removeAccents(rawQuery);

    // Si la consulta contiene '&', separamos por '&' para indicar condicional AND.
    // Si no contiene '&', tratamos la consulta completa como una sola frase exacta de búsqueda.
    const searchPhrases = normalizedQuery.includes('&')
      ? normalizedQuery.split('&').map(p => p.trim()).filter(Boolean)
      : [normalizedQuery];

    let results: Clausula[] = [];
    (convencionData.modulos as any[]).forEach((modulo: any) => {
      const matches = (modulo.clausulas as any[]).filter((clausula: any) => {
        // Formamos un searchPool que contiene también el número de página y palabras clave asociadas
        const searchPool = removeAccents(
          `clausula ${clausula.numero || ''} anexo ${clausula.titulo || ''} pagina ${clausula.pagina || ''} pag ${clausula.pagina || ''} pág ${clausula.pagina || ''} ${clausula.contenido || ''}`
        ).toLowerCase();
        
        // Cada frase de búsqueda debe ser encontrada exactamente en el searchPool
        return searchPhrases.every(phrase => searchPool.includes(phrase));
      });
      
      const matchesWithModule = matches.map((m: any) => ({ ...m, moduloId: modulo.id, moduloTitulo: modulo.titulo }));
      results = [...results, ...matchesWithModule];
    });

    // Eliminar duplicados por (numero + moduloId)
    const seen = new Set<string>();
    return results.filter((c) => {
      const key = `${c.moduloId}-${c.numero}-${c.titulo}`;
      if (seen.has(key)) return false;
      seen.add(key);
      return true;
    });
  }, [searchQuery]);

  // Cerrar el buscador al hacer clic afuera (sin limpiar, según petición del usuario)
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        searchContainerRef.current &&
        !searchContainerRef.current.contains(event.target as Node)
      ) {
        // Dejar el query intacto
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Módulos deduplicados (preferimos los de título en MAYÚSCULAS)
  const modulosDeduplicados = useMemo(() => {
    const seen = new Map<string, any>();
    // Ordenar: MAYÚSCULAS primero
    const sorted = [...(convencionData.modulos as any[])].sort((a, b) => {
      const aUp = a.titulo === a.titulo.toUpperCase() ? -1 : 1;
      const bUp = b.titulo === b.titulo.toUpperCase() ? -1 : 1;
      return aUp - bUp;
    });
    for (const mod of sorted) {
      const key = mod.id + mod.titulo.trim().toUpperCase().substring(0, 15);
      if (!seen.has(key)) seen.set(key, mod);
    }
    return Array.from(seen.values());
  }, []);

  return (
    <main className="min-h-screen bg-black text-white relative overflow-hidden font-sans">
      {/* Fondos decorativos */}
      <div className="absolute top-[-10%] left-[-10%] w-[500px] h-[500px] rounded-full bg-emerald-500/5 blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[500px] h-[500px] rounded-full bg-blue-500/5 blur-[120px] pointer-events-none" />

      <div className="max-w-5xl mx-auto px-4 py-10 relative z-10">

        {/* Cabecera */}
        <header className="mb-12 text-center">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-neutral-900 border border-neutral-800 text-emerald-400 text-xs font-semibold uppercase tracking-wider mb-4">
            <Sparkles className="w-3.5 h-3.5" />
            CANTV-FETRATEL
          </div>
          <h1 className="text-4xl md:text-5xl font-extrabold uppercase tracking-wider bg-clip-text text-transparent bg-gradient-to-r from-white via-neutral-200 to-neutral-400">
            Convención Colectiva
          </h1>
          <p className="text-neutral-400 font-medium tracking-widest mt-2 uppercase text-sm md:text-base">
            Período 2023 – 2025
          </p>
        </header>

        {/* ── Buscador ── */}
        <div className="max-w-2xl mx-auto mb-12 relative z-40" ref={searchContainerRef}>
          <div className="relative group">
            <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <Search className="h-5 w-5 text-neutral-500 group-focus-within:text-emerald-400 transition-colors" />
            </div>
            <input
              id="search-input"
              type="text"
              placeholder="Buscar cláusulas, beneficios, palabras clave…"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="block w-full pl-11 pr-20 py-4 bg-neutral-900 border border-neutral-800 rounded-xl text-white placeholder-neutral-500 focus:outline-none focus:ring-2 focus:ring-emerald-500/50 focus:border-transparent transition-all text-sm md:text-base shadow-2xl"
            />
            {searchQuery && (
              <button
                id="search-clear-btn"
                onClick={() => setSearchQuery('')}
                className="absolute inset-y-0 right-0 pr-4 flex items-center text-xs text-green-400 hover:text-green-300 transition-colors font-bold tracking-wide"
              >
                Limpiar
              </button>
            )}
          </div>

          {/* Resultados flotantes */}
          {searchQuery && (
            <div className="absolute top-full left-0 right-0 mt-2 bg-neutral-900 border border-neutral-800 rounded-xl shadow-2xl overflow-hidden max-h-[60vh] flex flex-col animate-in slide-in-from-top-2 duration-200">
              <div className="px-4 py-3 border-b border-neutral-800 bg-neutral-950/50 flex justify-between items-center text-xs text-neutral-400">
                <span>Resultados de búsqueda</span>
                <span className="bg-neutral-800 px-2 py-0.5 rounded-full text-neutral-300 font-bold">
                  {flatSearchResults.length} coincidencias
                </span>
              </div>

              <div className="overflow-y-auto flex-1">
                {flatSearchResults.length === 0 ? (
                  <div className="p-8 text-center text-neutral-500">
                    No se encontraron coincidencias para &quot;{searchQuery}&quot;
                  </div>
                ) : (
                  <ul className="divide-y divide-neutral-800/50">
                    {flatSearchResults.map((clausula, idx) => (
                      <li key={idx}>
                        <button
                          onClick={() => setSelectedClausula(clausula)}
                          className="w-full text-left px-4 py-4 hover:bg-neutral-800/50 transition-colors flex items-start gap-3 group focus:outline-none focus:bg-neutral-800/50"
                        >
                          <div className="mt-1 text-emerald-500 group-hover:text-emerald-400 transition-colors">
                            <FileText className="w-5 h-5" />
                          </div>
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-1">
                              <span className="text-emerald-400 text-[10px] font-mono font-bold">
                                MÓD. {clausula.moduloId}
                              </span>
                              <span className="text-neutral-500 text-[10px]">&bull;</span>
                              <span className="text-emerald-400 text-[10px] font-mono font-bold">
                                CL. {clausula.numero}
                              </span>
                              <span className="text-neutral-500 text-[10px]">&bull;</span>
                              <span className="text-neutral-400 text-[10px] font-mono">
                                PÁG. {clausula.pagina}
                              </span>
                            </div>
                            <h3 className="text-sm font-semibold text-neutral-200 group-hover:text-white transition-colors line-clamp-1">
                              {clausula.titulo}
                            </h3>
                          </div>
                          <ChevronRight className="w-5 h-5 text-neutral-600 group-hover:text-emerald-400 transition-colors self-center" />
                        </button>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </div>
          )}
        </div>

        {/* ── KPI Cards ── */}
        <section className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          <KpiCard
            title="Aumento General de Salario"
            value="70% Salario Escala"
            color="green"
            icon="TrendingUp"
            onClick={clausulaAumento ? () => setSelectedClausula(clausulaAumento) : undefined}
          />
          <KpiCard
            title='ANEXO "C"'
            value="PAG. 248-260"
            color="blue"
            icon="ShieldAlert"
            onClick={clausulaAnexoC ? () => setSelectedClausula(clausulaAnexoC) : undefined}
          />
          <KpiCard
            title='ANEXO "D"'
            value="PAG. 261-264"
            color="yellow"
            icon="FileText"
            onClick={clausulaAnexoD ? () => setSelectedClausula(clausulaAnexoD) : undefined}
          />
        </section>

        {/* ── Módulos ── */}
        <section className="grid grid-cols-1 gap-8 relative z-0">
          {modulosDeduplicados.map((modulo: any, index: number) => (
            <ModuloCard
              key={`${modulo.id}-${modulo.titulo.substring(0, 10)}-${index}`}
              modulo={modulo}
              onSelectClausula={(clausula) => setSelectedClausula(clausula)}
            />
          ))}
        </section>

        {/* Footer */}
        <footer className="mt-24 pt-6 border-t border-neutral-900 flex justify-between items-center text-xs text-neutral-600 relative z-0">
          <div>Dashboard de Consulta CC23-25</div>
          <div className="font-extrabold tracking-widest text-neutral-500">ING LF</div>
        </footer>
      </div>

      {/* Modal de cláusula */}
      {selectedClausula && (
        <ClausulaModal
          clausula={selectedClausula}
          onClose={() => setSelectedClausula(null)}
          searchQuery={searchQuery}
        />
      )}
    </main>
  );
}