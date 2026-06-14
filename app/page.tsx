'use client';

import React, { useState } from 'react';
import { KpiCard } from '@/components/KpiCard';
import { ModuleSection } from '@/components/ModuleSection';
import { Search, Sparkles, BookOpen, UserCheck, ShieldAlert, Award } from 'lucide-react';
import data from '@/data/data.json';

export default function Dashboard() {
  const [searchQuery, setSearchQuery] = useState('');

  // Lógica de filtrado de cláusulas de personal activo
  const filteredActivos = data.personal_activo.clausulas_clave
    .filter(
      (c) =>
        c.titulo.toLowerCase().includes(searchQuery.toLowerCase()) ||
        c.descripcion.toLowerCase().includes(searchQuery.toLowerCase())
    )
    .map((c) => `Cláusula ${c.id}: ${c.titulo} - ${c.descripcion}`);

  // Lógica de filtrado del Anexo C
  const filteredAnexoC = data.anexo_c.beneficios.filter((b) =>
    b.toLowerCase().includes(searchQuery.toLowerCase())
  );

  // Lógica de filtrado del Anexo D
  const filteredAnexoD = data.anexo_d.beneficios.filter((b) =>
    b.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const totalResults = filteredActivos.length + filteredAnexoC.length + filteredAnexoD.length;

  return (
    <main className="min-h-screen bg-black text-white relative overflow-hidden font-sans">
      {/* Fondo decorativo con gradientes suaves */}
      <div className="absolute top-[-10%] left-[-10%] w-[500px] h-[500px] rounded-full bg-emerald-500/5 blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[500px] h-[500px] rounded-full bg-blue-500/5 blur-[120px] pointer-events-none" />

      <div className="max-w-7xl mx-auto px-4 py-10 relative z-10">
        
        {/* Cabecera Premium */}
        <header className="mb-12 text-center">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-neutral-900 border border-neutral-800 text-emerald-400 text-xs font-semibold uppercase tracking-wider mb-4">
            <Sparkles className="w-3.5 h-3.5" />
            CANTV-FETRATEL
          </div>
          <h1 className="text-4xl md:text-5xl font-extrabold uppercase tracking-wider bg-clip-text text-transparent bg-gradient-to-r from-white via-neutral-200 to-neutral-400">
            Convención Colectiva
          </h1>
          <p className="text-neutral-400 font-medium tracking-widest mt-2 uppercase text-sm md:text-base">
            Período de Consulta 2023 - 2025
          </p>
        </header>

        {/* Buscador Reactivo */}
        <div className="max-w-2xl mx-auto mb-12">
          <div className="relative group">
            <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <Search className="h-5 w-5 text-neutral-500 group-focus-within:text-emerald-400 transition-colors" />
            </div>
            <input
              type="text"
              placeholder="Buscar cláusulas, beneficios, salud, bonos..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="block w-full pl-11 pr-4 py-3.5 bg-neutral-900/80 border border-neutral-800 rounded-xl text-white placeholder-neutral-500 focus:outline-none focus:ring-1 focus:ring-emerald-500/50 focus:border-emerald-500/50 transition-all text-sm backdrop-blur-sm"
            />
            {searchQuery && (
              <button
                onClick={() => setSearchQuery('')}
                className="absolute inset-y-0 right-0 pr-4 flex items-center text-xs text-neutral-500 hover:text-white transition-colors"
              >
                Limpiar
              </button>
            )}
          </div>
          {searchQuery && (
            <p className="text-xs text-neutral-500 mt-2 text-center">
              Se encontraron <span className="text-neutral-300 font-semibold">{totalResults}</span> coincidencias
            </p>
          )}
        </div>

        {/* Grid de KPIs */}
        <section className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          <KpiCard title="Bono Base (Alimentación)" value="Bs. 2.311,32" color="green" icon="Award" />
          <KpiCard title="Salud Básica (Anexo C)" value="Bs. 270.000,00" color="blue" icon="ShieldAlert" />
          <KpiCard title="Bono Solidario (Anexo D)" value="Homologado" color="yellow" icon="UserCheck" />
        </section>

        {/* Grid de Bloques / Secciones */}
        <section className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <ModuleSection
            title="🟢 Bloque 1: Personal Activo"
            items={filteredActivos}
            color="green"
            searchQuery={searchQuery}
            scope="Activos"
          />
          <ModuleSection
            title="🔵 Bloque 2: Anexo C"
            items={filteredAnexoC}
            color="blue"
            searchQuery={searchQuery}
            scope="Jubilados Históricos"
          />
          <ModuleSection
            title="🟡 Bloque 3: Anexo D"
            items={filteredAnexoD}
            color="yellow"
            searchQuery={searchQuery}
            scope="Transición / Recientes"
          />
        </section>

        {/* Footer */}
        <footer className="mt-24 pt-6 border-t border-neutral-900 flex justify-between items-center text-xs text-neutral-600">
          <div>Dashboard de Consulta CC23-25</div>
          <div className="font-extrabold tracking-widest text-neutral-500">ING LF</div>
        </footer>
      </div>
    </main>
  );
}