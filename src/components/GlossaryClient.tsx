"use client";

import { useMemo, useState } from "react";
import type { GlossaryEntry } from "@/lib/glossary";

const CATEGORIES = [
  "Todas",
  "Estrategia",
  "Aerodinámica",
  "Reglamento",
  "Unidad de Potencia",
  "Banderas FIA",
] as const;

export default function GlossaryClient({
  entries,
}: {
  entries: GlossaryEntry[];
}) {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState<(typeof CATEGORIES)[number]>("Todas");

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return entries.filter((entry) => {
      const matchCat = category === "Todas" || entry.category === category;
      if (!matchCat) return false;
      if (!q) return true;
      return (
        entry.term.toLowerCase().includes(q) ||
        entry.summary.toLowerCase().includes(q) ||
        entry.detail.toLowerCase().includes(q)
      );
    });
  }, [entries, query, category]);

  return (
    <div>
      <div className="mb-8 flex flex-col gap-4 rounded-xl border border-white/10 bg-zinc-950 p-4">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Buscar término (ej. undercut, parc fermé, porpoising)..."
            aria-label="Buscar término en el glosario"
            className="w-full sm:max-w-md rounded border border-white/15 bg-black px-4 py-2.5 text-sm text-white placeholder:text-zinc-500 focus:border-[#E10600] focus:outline-none"
          />
          <p className="text-xs text-zinc-500">
            Mostrando <span className="text-white font-semibold">{filtered.length}</span> de{" "}
            {entries.length} términos
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => setCategory(cat)}
              className={`px-3 py-1.5 text-xs font-bold uppercase tracking-wider rounded transition ${
                category === cat
                  ? "bg-[#E10600] text-white"
                  : "border border-white/15 text-zinc-300 hover:border-white/40"
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {filtered.length === 0 ? (
        <div className="rounded-xl border border-white/10 bg-zinc-950 p-8 text-center text-sm text-zinc-400">
          No se encontraron términos que coincidan con tu búsqueda.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {filtered.map((item) => (
            <article
              key={item.term}
              className="rounded-xl border border-white/10 bg-zinc-950 p-5 flex flex-col justify-between"
            >
              <div>
                <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-[#E10600] mb-1.5">
                  {item.category}
                </p>
                <h2 className="text-lg font-bold text-white mb-2">
                  {item.term}
                </h2>
                <p className="text-sm font-medium text-zinc-200 leading-relaxed mb-2">
                  {item.summary}
                </p>
                <p className="text-sm text-zinc-400 leading-relaxed">
                  {item.detail}
                </p>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
