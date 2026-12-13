import type { Metadata } from "next";
import Link from "next/link";
import { getChampionshipStandings } from "@/lib/standings";

export const metadata: Metadata = {
  title: "Clasificación F1 — Pilotos y Constructores",
  description:
    "Tabla completa del Campeonato Mundial de Pilotos y Constructores de Fórmula 1 con puntos actualizados, diferencias frente al líder y resumen por escudería.",
};

function posBadge(position: number) {
  if (position === 1) return "text-[#E10600] font-black";
  if (position <= 3) return "text-white font-bold";
  return "text-zinc-400";
}

export default async function StandingsPage() {
  const standings = await getChampionshipStandings();
  const leaderDriver = standings.drivers[0];
  const leaderConstructor = standings.constructors[0];
  const thirdConstructor = standings.constructors[2];
  const fourthConstructor = standings.constructors[3];

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 md:px-6 md:py-14">
      <div className="mb-8 flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
        <div>
          <p className="text-[10px] uppercase tracking-[0.25em] text-[#E10600] font-bold mb-2">
            Campeonato Mundial {standings.season}
          </p>
          <h1 className="text-3xl md:text-5xl font-black text-white">
            Clasificación F1
          </h1>
          <p className="mt-2 text-sm text-zinc-400">
            Tabla oficial de Pilotos y Constructores ({standings.asOf}).
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link
            href="/calendario"
            className="border border-white/15 px-4 py-2 text-xs font-bold uppercase tracking-wider text-zinc-200 hover:border-[#E10600] hover:text-white transition"
          >
            Ver calendario
          </Link>
          <Link
            href="/categorias/resultados"
            className="bg-[#E10600] px-4 py-2 text-xs font-bold uppercase tracking-wider text-white hover:bg-red-700 transition"
          >
            Crónicas y resultados
          </Link>
        </div>
      </div>

      {/* Summary highlights */}
      <div className="mb-10 grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-white/10 bg-zinc-950 p-5">
          <p className="text-[10px] uppercase tracking-[0.2em] text-[#E10600] font-bold">
            Líder de Pilotos
          </p>
          <p className="mt-2 text-xl font-black text-white">
            {leaderDriver?.driver}
          </p>
          <p className="mt-1 text-sm text-zinc-400">
            {leaderDriver?.team} ·{" "}
            <span className="font-mono text-white">
              {leaderDriver?.points} pts
            </span>
          </p>
        </div>
        <div className="rounded-xl border border-white/10 bg-zinc-950 p-5">
          <p className="text-[10px] uppercase tracking-[0.2em] text-[#E10600] font-bold">
            Líder de Constructores
          </p>
          <p className="mt-2 text-xl font-black text-white">
            {leaderConstructor?.team}
          </p>
          <p className="mt-1 text-sm text-zinc-400">
            <span className="font-mono text-white">
              {leaderConstructor?.points} pts
            </span>{" "}
            en {standings.round} rondas
          </p>
        </div>
        <div className="rounded-xl border border-white/10 bg-zinc-950 p-5">
          <p className="text-[10px] uppercase tracking-[0.2em] text-zinc-400 font-bold">
            Batalla por el P3
          </p>
          <p className="mt-2 text-xl font-black text-white">
            {thirdConstructor?.team} vs {fourthConstructor?.team}
          </p>
          <p className="mt-1 text-sm text-zinc-400">
            <span className="font-mono text-white">
              {thirdConstructor?.points}
            </span>{" "}
            a{" "}
            <span className="font-mono text-white">
              {fourthConstructor?.points}
            </span>{" "}
            pts
          </p>
        </div>
      </div>

      <div className="grid gap-8 lg:grid-cols-[1.35fr_1fr]">
        {/* Drivers table */}
        <section className="overflow-hidden rounded-xl border border-white/10 bg-zinc-950">
          <div className="flex items-center justify-between border-b border-white/10 px-5 py-4">
            <h2 className="text-sm font-bold uppercase tracking-[0.15em] text-white">
              Mundial de Pilotos
            </h2>
            <span className="text-xs text-zinc-500">
              {standings.drivers.length} pilotos
            </span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-white/10 text-[11px] uppercase tracking-wider text-zinc-500">
                  <th scope="col" className="px-4 py-3 text-right w-12">
                    Pos
                  </th>
                  <th scope="col" className="px-4 py-3">
                    Piloto
                  </th>
                  <th scope="col" className="px-4 py-3 hidden sm:table-cell">
                    Escudería
                  </th>
                  <th scope="col" className="px-4 py-3 text-right">
                    Pts
                  </th>
                  <th scope="col" className="px-4 py-3 text-right">
                    Dif.
                  </th>
                </tr>
              </thead>
              <tbody>
                {standings.drivers.map((row) => {
                  const gap = leaderDriver
                    ? leaderDriver.points - row.points
                    : 0;
                  return (
                    <tr
                      key={row.position}
                      className="border-t border-white/5 hover:bg-white/[0.02]"
                    >
                      <td
                        className={`px-4 py-3 text-right font-mono ${posBadge(row.position)}`}
                      >
                        {row.position}
                      </td>
                      <td className="px-4 py-3">
                        <p className="font-semibold text-white">{row.driver}</p>
                        <p className="text-xs text-zinc-500 sm:hidden">
                          {row.team}
                        </p>
                      </td>
                      <td className="px-4 py-3 text-zinc-400 hidden sm:table-cell">
                        {row.team}
                      </td>
                      <td className="px-4 py-3 text-right font-mono font-semibold text-white tabular-nums">
                        {row.points}
                      </td>
                      <td className="px-4 py-3 text-right font-mono text-xs text-zinc-500 tabular-nums">
                        {row.position === 1 ? "—" : `-${gap}`}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </section>

        {/* Constructors table */}
        <section className="overflow-hidden rounded-xl border border-white/10 bg-zinc-950 self-start">
          <div className="flex items-center justify-between border-b border-white/10 px-5 py-4">
            <h2 className="text-sm font-bold uppercase tracking-[0.15em] text-white">
              Mundial de Constructores
            </h2>
            <span className="text-xs text-zinc-500">
              {standings.constructors.length} equipos
            </span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-white/10 text-[11px] uppercase tracking-wider text-zinc-500">
                  <th scope="col" className="px-4 py-3 text-right w-12">
                    Pos
                  </th>
                  <th scope="col" className="px-4 py-3">
                    Escudería
                  </th>
                  <th scope="col" className="px-4 py-3 text-right">
                    Pts
                  </th>
                  <th scope="col" className="px-4 py-3 text-right">
                    Dif.
                  </th>
                </tr>
              </thead>
              <tbody>
                {standings.constructors.map((row) => {
                  const gap = leaderConstructor
                    ? leaderConstructor.points - row.points
                    : 0;
                  return (
                    <tr
                      key={row.position}
                      className="border-t border-white/5 hover:bg-white/[0.02]"
                    >
                      <td
                        className={`px-4 py-3 text-right font-mono ${posBadge(row.position)}`}
                      >
                        {row.position}
                      </td>
                      <td className="px-4 py-3 font-semibold text-white">
                        {row.team}
                      </td>
                      <td className="px-4 py-3 text-right font-mono font-semibold text-white tabular-nums">
                        {row.points}
                      </td>
                      <td className="px-4 py-3 text-right font-mono text-xs text-zinc-500 tabular-nums">
                        {row.position === 1 ? "—" : `-${gap}`}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </div>
  );
}
