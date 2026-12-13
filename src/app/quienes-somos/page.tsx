import type { Metadata } from "next";
import Link from "next/link";
import { contactEmail } from "@/lib/site";

export const metadata: Metadata = {
  title: "Quiénes somos",
  description:
    "Conoce al equipo editorial detrás de Boost F1, nuestra línea independiente, estándares de verificación y cobertura de la Fórmula 1 en español.",
};

export default function AboutPage() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-10 md:px-6 md:py-14">
      <p className="text-[10px] uppercase tracking-[0.25em] text-[#E10600] font-bold mb-2">
        El medio
      </p>
      <h1 className="text-3xl md:text-5xl font-black text-white mb-6">
        Quiénes somos
      </h1>

      <div className="prose-f1 space-y-4">
        <p>
          <strong className="text-white">Boost F1</strong> es un medio digital
          independiente especializado en noticias, análisis técnico, resultados y
          opinión sobre el Campeonato Mundial de Fórmula 1 para la audiencia de
          habla hispana en Latinoamérica y España.
        </p>
        <p>
          Nacimos con un objetivo editorial claro: explicar qué ocurre dentro y
          fuera de la pista con contexto real —estrategia de neumáticos,
          reglamento técnico y deportivo de la FIA, evolución de las unidades de
          potencia y mercado de pilotos— sin limitarnos a reproducir
          comunicados de prensa.
        </p>
      </div>

      <section className="mt-10 rounded-xl border border-white/10 bg-zinc-950 p-6">
        <p className="text-[10px] uppercase tracking-[0.2em] text-[#E10600] font-bold mb-2">
          Equipo editorial
        </p>
        <h2 className="text-xl font-bold text-white mb-4">
          Quién escribe y edita Boost F1
        </h2>
        <div className="space-y-4 text-sm text-zinc-300 leading-relaxed">
          <div className="border-b border-white/10 pb-4">
            <p className="font-bold text-white">Rick Aules — Director Editorial</p>
            <p className="mt-1 text-zinc-400">
              Responsable de la línea editorial, columnas de análisis y revisión
              final de datos históricos, reglamento FIA y cobertura estratégica
              de Grandes Premios.
            </p>
          </div>
          <div>
            <p className="font-bold text-white">Redacción Boost F1</p>
            <p className="mt-1 text-zinc-400">
              Mesa de actualidad encargada de la cobertura diaria de noticias,
              clasificaciones, crónicas de carrera y contraste de declaraciones
              oficiales en español.
            </p>
          </div>
        </div>
      </section>

      <section className="mt-10 prose-f1 space-y-4">
        <h2 className="text-xl font-bold text-white">
          Criterios editoriales e independencia
        </h2>
        <p>
          Separamos de forma explícita las noticias contrastadas y las tablas de
          resultados de nuestras piezas de análisis técnico y columnas de
          opinión. Toda cifra, tiempo por vuelta o sanción publicada se verifica
          en documentos oficiales de la FIA, comunicados de escuderías y al
          menos dos fuentes periodísticas reconocidas del paddock.
        </p>
        <p>
          <strong className="text-white">No estamos afiliados</strong> a
          Formula 1®, Formula One Management (FOM), la FIA ni a ningún equipo o
          piloto. Las marcas y los nombres de la categoría pertenecen a sus
          respectivos titulares. Boost F1 informa y analiza de manera
          independiente.
        </p>
        <p>
          ¿Detectaste un error en un dato o quieres proponer un tema? Escríbenos
          directamente a{" "}
          <a
            href={`mailto:${contactEmail}`}
            className="text-[#E10600] hover:underline"
          >
            {contactEmail}
          </a>{" "}
          o revisa nuestra{" "}
          <Link
            href="/politica-editorial"
            className="text-[#E10600] hover:underline"
          >
            política editorial y de correcciones
          </Link>
          .
        </p>
      </section>

      <div className="mt-10 flex flex-wrap gap-3">
        <Link
          href="/clasificacion"
          className="inline-flex bg-[#E10600] px-5 py-2.5 text-sm font-bold uppercase tracking-wider text-white hover:bg-red-700 transition"
        >
          Ver clasificación
        </Link>
        <Link
          href="/calendario"
          className="inline-flex border border-white/20 px-5 py-2.5 text-sm font-bold uppercase tracking-wider text-white hover:border-[#E10600] transition"
        >
          Calendario F1
        </Link>
        <Link
          href="/politica-editorial"
          className="inline-flex border border-white/20 px-5 py-2.5 text-sm font-bold uppercase tracking-wider text-white hover:border-[#E10600] transition"
        >
          Política editorial
        </Link>
      </div>
    </div>
  );
}
