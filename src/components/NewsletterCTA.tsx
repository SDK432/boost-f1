import Link from "next/link";

const FACEBOOK_PAGE_URL = "https://www.facebook.com/601836076349255";

export default function NewsletterCTA() {
  return (
    <section className="rounded-xl border border-white/10 bg-zinc-950 p-6 md:p-8 relative overflow-hidden">
      <div className="absolute inset-0 carbon-texture opacity-30 pointer-events-none" />
      <div className="relative flex flex-col gap-5 md:flex-row md:items-center md:justify-between">
        <div className="max-w-2xl">
          <p className="text-[10px] uppercase tracking-[0.25em] text-[#E10600] font-bold mb-2">
            Comunidad Boost F1
          </p>
          <h2 className="text-xl md:text-2xl font-black text-white mb-2">
            Sigue el <span className="text-[#E10600]">pulso</span> de la parrilla rumbo a 2027
          </h2>
          <p className="text-sm text-zinc-400 leading-relaxed">
            Noticias contrastadas, análisis técnico, mercado de pilotos y crónicas de cada Gran
            Premio en español, publicadas todos los días.
          </p>
        </div>

        <div className="flex flex-wrap gap-3 shrink-0">
          <a
            href={FACEBOOK_PAGE_URL}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center justify-center rounded bg-[#E10600] px-5 py-3 text-sm font-bold uppercase tracking-wider text-white hover:bg-red-700 transition"
          >
            Seguir en Facebook
          </a>
          <Link
            href="/categorias"
            className="inline-flex items-center justify-center rounded border border-white/15 bg-black/60 px-5 py-3 text-sm font-bold uppercase tracking-wider text-white hover:border-[#E10600] transition"
          >
            Explorar secciones
          </Link>
          <Link
            href="/contacto"
            className="inline-flex items-center justify-center rounded border border-white/15 bg-black/60 px-5 py-3 text-sm font-bold uppercase tracking-wider text-zinc-300 hover:border-white/30 hover:text-white transition"
          >
            Contacto
          </Link>
        </div>
      </div>
    </section>
  );
}
