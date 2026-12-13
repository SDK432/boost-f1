import type { Metadata } from "next";
import Link from "next/link";
import CalendarSchedule from "@/components/CalendarSchedule";
import { seasonCalendar, upcoming2027Calendar } from "@/lib/races";

export const metadata: Metadata = {
  title: "Calendario F1 — Fechas, circuitos y horarios",
  description:
    "Calendario completo de Fórmula 1 con fechas, circuitos y horarios de carrera adaptables a tu zona horaria (Ecuador, México, Argentina, Colombia y España).",
};

export default function CalendarPage() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-10 md:px-6 md:py-14">
      <div className="mb-8 flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
        <div>
          <p className="text-[10px] uppercase tracking-[0.25em] text-[#E10600] font-bold mb-2">
            Temporada FIA
          </p>
          <h1 className="text-3xl md:text-5xl font-black text-white">
            Calendario y Horarios F1
          </h1>
          <p className="mt-2 max-w-2xl text-sm text-zinc-400">
            Consulta las 23 rondas disputadas en 2026 y las primeras fechas
            confirmadas para el arranque del campeonato 2027 en tu horario
            local.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link
            href="/clasificacion"
            className="border border-white/15 px-4 py-2 text-xs font-bold uppercase tracking-wider text-zinc-200 hover:border-[#E10600] hover:text-white transition"
          >
            Ver clasificación
          </Link>
          <Link
            href="/articulo/f1-fia-confirman-horarios-2027-diez-sprints-monaco-suzuka-bahrein"
            className="bg-[#E10600] px-4 py-2 text-xs font-bold uppercase tracking-wider text-white hover:bg-red-700 transition"
          >
            Horarios y Sprints 2027
          </Link>
        </div>
      </div>

      <CalendarSchedule
        season2026={seasonCalendar}
        season2027Opening={upcoming2027Calendar}
      />
    </div>
  );
}
