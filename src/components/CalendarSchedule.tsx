"use client";

import { useState } from "react";
import type { NextRace } from "@/lib/types";

const TIMEZONES = [
  { id: "America/Guayaquil", label: "Ecuador / Colombia / Perú (UTC-5)" },
  { id: "America/Mexico_City", label: "México Centro (UTC-6)" },
  {
    id: "America/Argentina/Buenos_Aires",
    label: "Argentina / Chile (UTC-3)",
  },
  { id: "Europe/Madrid", label: "España (CET/CEST)" },
  { id: "UTC", label: "UTC" },
];

function formatRaceDate(iso: string, timeZone: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return new Intl.DateTimeFormat("es-ES", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone,
  }).format(date);
}

function formatRaceTime(iso: string, timeZone: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "";
  return new Intl.DateTimeFormat("es-ES", {
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
    timeZone,
  }).format(date);
}

export default function CalendarSchedule({
  season2026,
  season2027Opening,
}: {
  season2026: NextRace[];
  season2027Opening: NextRace[];
}) {
  const [seasonTab, setSeasonTab] = useState<"2026" | "2027">("2026");
  const [timeZone, setTimeZone] = useState<string>("America/Guayaquil");

  const races = seasonTab === "2026" ? season2026 : season2027Opening;
  const nowMs = Date.now();

  return (
    <div>
      <div className="mb-6 flex flex-col gap-4 rounded-xl border border-white/10 bg-zinc-950 p-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => setSeasonTab("2026")}
            className={`px-4 py-2 text-xs font-bold uppercase tracking-wider rounded transition ${
              seasonTab === "2026"
                ? "bg-[#E10600] text-white"
                : "border border-white/15 text-zinc-300 hover:border-white/40"
            }`}
          >
            Temporada 2026 ({season2026.length} GP)
          </button>
          <button
            type="button"
            onClick={() => setSeasonTab("2027")}
            className={`px-4 py-2 text-xs font-bold uppercase tracking-wider rounded transition ${
              seasonTab === "2027"
                ? "bg-[#E10600] text-white"
                : "border border-white/15 text-zinc-300 hover:border-white/40"
            }`}
          >
            Arranque 2027
          </button>
        </div>

        <label className="flex items-center gap-2 text-xs text-zinc-400">
          <span className="uppercase tracking-wider">Zona horaria:</span>
          <select
            value={timeZone}
            onChange={(e) => setTimeZone(e.target.value)}
            className="rounded border border-white/15 bg-black px-3 py-2 text-xs text-white focus:border-[#E10600] focus:outline-none"
          >
            {TIMEZONES.map((tz) => (
              <option key={tz.id} value={tz.id}>
                {tz.label}
              </option>
            ))}
          </select>
        </label>
      </div>

      <div className="overflow-hidden rounded-xl border border-white/10 bg-zinc-950">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-white/10 text-[11px] uppercase tracking-wider text-zinc-500">
                <th scope="col" className="px-4 py-3 w-16">
                  Ronda
                </th>
                <th scope="col" className="px-4 py-3">
                  Gran Premio
                </th>
                <th scope="col" className="px-4 py-3 hidden md:table-cell">
                  Circuito
                </th>
                <th scope="col" className="px-4 py-3">
                  Fecha
                </th>
                <th scope="col" className="px-4 py-3 text-right">
                  Largada
                </th>
                <th scope="col" className="px-4 py-3 text-right">
                  Estado
                </th>
              </tr>
            </thead>
            <tbody>
              {races.map((race) => {
                const startMs = Date.parse(race.date);
                const finished = !Number.isNaN(startMs) && startMs + 3 * 3600 * 1000 <= nowMs;
                return (
                  <tr
                    key={`${seasonTab}-${race.round}`}
                    className="border-t border-white/5 hover:bg-white/[0.02]"
                  >
                    <td className="px-4 py-3.5 font-mono text-xs text-zinc-400">
                      R{String(race.round).padStart(2, "0")}
                    </td>
                    <td className="px-4 py-3.5">
                      <p className="font-semibold text-white">{race.name}</p>
                      <p className="text-xs text-zinc-500 md:hidden">
                        {race.circuit} · {race.country}
                      </p>
                    </td>
                    <td className="px-4 py-3.5 text-zinc-400 hidden md:table-cell">
                      {race.circuit}
                    </td>
                    <td className="px-4 py-3.5 text-zinc-300 whitespace-nowrap">
                      {formatRaceDate(race.date, timeZone)}
                    </td>
                    <td className="px-4 py-3.5 text-right font-mono text-xs text-white whitespace-nowrap">
                      {formatRaceTime(race.date, timeZone)}
                    </td>
                    <td className="px-4 py-3.5 text-right whitespace-nowrap">
                      {finished ? (
                        <span className="inline-block rounded bg-white/5 px-2 py-0.5 text-[11px] font-medium text-zinc-400">
                          Finalizado
                        </span>
                      ) : (
                        <span className="inline-block rounded bg-[#E10600]/15 px-2 py-0.5 text-[11px] font-semibold text-[#E10600]">
                          Próximo
                        </span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
