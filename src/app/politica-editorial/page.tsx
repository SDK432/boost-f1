import type { Metadata } from "next";
import Link from "next/link";
import { contactEmail } from "@/lib/site";

export const metadata: Metadata = {
  title: "Política editorial",
  description:
    "Estándares de verificación, fuentes, separación entre noticias y opinión, y política de correcciones en Boost F1.",
};

export default function EditorialPolicyPage() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-10 md:px-6 md:py-14">
      <p className="text-[10px] uppercase tracking-[0.25em] text-[#E10600] font-bold mb-2">
        Transparencia
      </p>
      <h1 className="text-3xl md:text-5xl font-black text-white mb-4">
        Política editorial
      </h1>
      <p className="text-sm text-zinc-500 mb-8">
        Última actualización: 13 de diciembre de 2026.
      </p>

      <div className="prose-f1 space-y-6">
        <section>
          <h2 className="text-xl font-bold text-white mb-2">
            1. Verificación y contraste de fuentes
          </h2>
          <p>
            Cada noticia publicada en Boost F1 se contrasta con al menos dos
            fuentes periodísticas reconocidas del automovilismo internacional o
            documentos primarios oficiales (resoluciones de comisarios de la FIA,
            clasificaciones oficiales y comunicados de escuderías). No
            publicamos citas inventadas ni tiempos no verificados.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-bold text-white mb-2">
            2. Secciones y formato editorial
          </h2>
          <ul className="list-disc space-y-2 pl-5 text-zinc-300">
            <li>
              <strong className="text-white">Noticias:</strong> hechos
              confirmados, fichajes, sanciones, calendario y novedades del
              paddock, con atribución explícita al cierre de cada nota.
            </li>
            <li>
              <strong className="text-white">Análisis:</strong> lectura técnica,
              estratégica y comparativa sobre rendimiento de monoplazas,
              reglamento y evolución del campeonato.
            </li>
            <li>
              <strong className="text-white">Resultados:</strong> crónicas y
              balances de clasificación, Sprint y carrera basados en datos
              oficiales.
            </li>
            <li>
              <strong className="text-white">Opinión:</strong> columnas con
              postura editorial argumentada, claramente etiquetadas como opinión.
            </li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-bold text-white mb-2">
            3. Política de correcciones
          </h2>
          <p>
            Cuando una resolución posterior de la FIA modifica un resultado o se
            detecta cualquier imprecisión en un artículo, actualizamos la pieza
            con los datos corregidos. Si encuentras un error, puedes reportarlo
            a{" "}
            <a
              href={`mailto:${contactEmail}`}
              className="text-[#E10600] hover:underline"
            >
              {contactEmail}
            </a>{" "}
            indicando el enlace de la nota y la fuente de verificación.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-bold text-white mb-2">
            4. Independencia comercial y gráfica
          </h2>
          <p>
            Las decisiones editoriales de Boost F1 son independientes de equipos,
            pilotos, promotores y patrocinadores. Las ilustraciones y portadas
            editoriales son originales y no utilizan logotipos comerciales ni
            marcas oficiales de terceros.
          </p>
        </section>
      </div>

      <div className="mt-10 flex flex-wrap gap-3">
        <Link
          href="/quienes-somos"
          className="inline-flex border border-white/20 px-5 py-2.5 text-sm font-bold uppercase tracking-wider text-white hover:border-[#E10600] transition"
        >
          Quiénes somos
        </Link>
        <Link
          href="/contacto"
          className="inline-flex bg-[#E10600] px-5 py-2.5 text-sm font-bold uppercase tracking-wider text-white hover:bg-red-700 transition"
        >
          Contactar redacción
        </Link>
      </div>
    </div>
  );
}
