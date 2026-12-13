import type { Metadata } from "next";
import Link from "next/link";
import GlossaryClient from "@/components/GlossaryClient";
import { glossaryEntries } from "@/lib/glossary";

export const metadata: Metadata = {
  title: "Glosario Técnico F1 — Diccionario de Fórmula 1",
  description:
    "Diccionario técnico y deportivo de Fórmula 1 en español: estrategia, aerodinámica, reglamento FIA, unidad de potencia y significado de las banderas.",
};

export default function GlossaryPage() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-10 md:px-6 md:py-14">
      <div className="mb-8 flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
        <div>
          <p className="text-[10px] uppercase tracking-[0.25em] text-[#E10600] font-bold mb-2">
            Guía técnica permanente
          </p>
          <h1 className="text-3xl md:text-5xl font-black text-white">
            Glosario Técnico de F1
          </h1>
          <p className="mt-2 max-w-2xl text-sm text-zinc-400">
            Todos los conceptos clave de estrategia, aerodinámica, unidad de
            potencia, reglamento y banderas FIA explicados en español claro.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link
            href="/equipos"
            className="border border-white/15 px-4 py-2 text-xs font-bold uppercase tracking-wider text-zinc-200 hover:border-[#E10600] hover:text-white transition"
          >
            Ver escuderías
          </Link>
          <Link
            href="/clasificacion"
            className="bg-[#E10600] px-4 py-2 text-xs font-bold uppercase tracking-wider text-white hover:bg-red-700 transition"
          >
            Clasificación
          </Link>
        </div>
      </div>

      <GlossaryClient entries={glossaryEntries} />
    </div>
  );
}
