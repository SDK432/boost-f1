import type { Metadata } from "next";
import Link from "next/link";
import { getChampionshipStandings } from "@/lib/standings";
import { teamProfiles } from "@/lib/teams";

export const metadata: Metadata = {
  title: "Escuderías F1 — Parrilla, motores y pilotos",
  description:
    "Directorio completo de las 11 escuderías de Fórmula 1: sede técnica, unidad de potencia, pilotos y posición en el campeonato.",
};

export default async function TeamsPage() {
  const standings = await getChampionshipStandings();

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 md:px-6 md:py-14">
      <div className="mb-8 flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
        <div>
          <p className="text-[10px] uppercase tracking-[0.25em] text-[#E10600] font-bold mb-2">
            Parrilla oficial {standings.season}
          </p>
          <h1 className="text-3xl md:text-5xl font-black text-white">
            Escuderías de Fórmula 1
          </h1>
          <p className="mt-2 max-w-2xl text-sm text-zinc-400">
            Fichas de los {standings.constructors.length} equipos del campeonato:
            sede operativa, unidad de potencia, alineación de pilotos y puntos
            acumulados ({standings.asOf}).
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link
            href="/glosario"
            className="border border-white/15 px-4 py-2 text-xs font-bold uppercase tracking-wider text-zinc-200 hover:border-[#E10600] hover:text-white transition"
          >
            Glosario técnico
          </Link>
          <Link
            href="/clasificacion"
            className="bg-[#E10600] px-4 py-2 text-xs font-bold uppercase tracking-wider text-white hover:bg-red-700 transition"
          >
            Ver clasificación
          </Link>
        </div>
      </div>

      <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
        {standings.constructors.map((c) => {
          const profile = teamProfiles[c.team];
          const teamDrivers = standings.drivers.filter(
            (d) => d.team === c.team,
          );
          const accent = profile?.accentHex || "#E10600";

          return (
            <article
              key={c.team}
              className="rounded-xl border border-white/10 bg-zinc-950 p-6 flex flex-col justify-between"
            >
              <div>
                <div className="mb-4 flex items-center justify-between gap-3">
                  <div className="flex items-center gap-2.5">
                    <span
                      className="inline-block h-4 w-1.5 rounded-full"
                      style={{ backgroundColor: accent }}
                    />
                    <h2 className="text-xl font-black text-white">{c.team}</h2>
                  </div>
                  <span className="rounded bg-white/5 px-2.5 py-1 font-mono text-xs font-bold text-zinc-200">
                    P{c.position} · {c.points} pts
                  </span>
                </div>

                {profile && (
                  <p className="text-sm text-zinc-300 leading-relaxed mb-4">
                    {profile.summary}
                  </p>
                )}

                <dl className="space-y-2 border-t border-white/10 pt-4 text-xs">
                  {profile && (
                    <>
                      <div className="flex justify-between gap-3">
                        <dt className="text-zinc-500 uppercase tracking-wider">
                          Sede
                        </dt>
                        <dd className="text-zinc-200 text-right">
                          {profile.base}
                        </dd>
                      </div>
                      <div className="flex justify-between gap-3">
                        <dt className="text-zinc-500 uppercase tracking-wider">
                          Motor
                        </dt>
                        <dd className="text-zinc-200 text-right">
                          {profile.powerUnit}
                        </dd>
                      </div>
                    </>
                  )}
                </dl>
              </div>

              {teamDrivers.length > 0 && (
                <div className="mt-4 border-t border-white/10 pt-4">
                  <p className="mb-2 text-[10px] font-bold uppercase tracking-[0.2em] text-zinc-500">
                    Pilotos {standings.season}
                  </p>
                  <ul className="space-y-1 text-xs">
                    {teamDrivers.map((d) => (
                      <li
                        key={d.driver}
                        className="flex items-center justify-between text-zinc-300"
                      >
                        <span>{d.driver}</span>
                        <span className="font-mono text-zinc-400">
                          {d.points} pts
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </article>
          );
        })}
      </div>
    </div>
  );
}
