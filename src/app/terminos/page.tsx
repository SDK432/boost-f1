import type { Metadata } from "next";
import Link from "next/link";
import { contactEmail, publicSiteUrl } from "@/lib/site";

export const metadata: Metadata = {
  title: "Términos de uso",
  description:
    "Condiciones de uso, propiedad intelectual, aviso legal de independencia y limitación de responsabilidad de Boost F1.",
};

export default function TermsPage() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-10 md:px-6 md:py-14">
      <p className="text-[10px] uppercase tracking-[0.25em] text-[#E10600] font-bold mb-2">
        Legal
      </p>
      <h1 className="text-3xl md:text-5xl font-black text-white mb-4">
        Términos de uso
      </h1>
      <p className="text-sm text-zinc-500 mb-8">
        Última actualización: 13 de diciembre de 2026.
      </p>

      <div className="prose-f1 space-y-6">
        <section>
          <h2 className="text-xl font-bold text-white mb-2">
            1. Aceptación y objeto
          </h2>
          <p>
            El acceso y uso de{" "}
            <a href={publicSiteUrl} className="text-[#E10600] hover:underline">
              {publicSiteUrl}
            </a>{" "}
            (<strong className="text-white">Boost F1</strong>) implica la
            aceptación de estos términos. El sitio ofrece contenido informativo,
            análisis, calendario y tablas de clasificación sobre Fórmula 1 con
            fines exclusivamente divulgativos.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-bold text-white mb-2">
            2. Independencia y marcas registradas
          </h2>
          <p>
            Boost F1 es un medio independiente. No está afiliado, patrocinado ni
            vinculado a Formula 1®, Formula One Management (FOM), la Fédération
            Internationale de l&apos;Automobile (FIA) ni a ninguna escudería o
            piloto. Todas las marcas comerciales citadas pertenecen a sus
            respectivos propietarios y se mencionan únicamente con carácter
            informativo y periodístico.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-bold text-white mb-2">
            3. Propiedad intelectual
          </h2>
          <p>
            Los textos, análisis, diseños gráficos propios y estructura de Boost
            F1 están protegidos por la normativa de propiedad intelectual. Se
            permite compartir enlaces directos y citas breves con atribución y
            enlace al artículo original; no se autoriza la reproducción íntegra
            y automatizada del contenido sin consentimiento previo.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-bold text-white mb-2">
            4. Exactitud de horarios y datos
          </h2>
          <p>
            Aunque contrastamos calendarios, horarios y clasificaciones con
            fuentes oficiales, la FIA y los promotores pueden modificar sesiones
            por motivos deportivos o meteorológicos. Boost F1 no se hace
            responsable de decisiones tomadas en base a cambios de última hora
            ajenos al sitio.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-bold text-white mb-2">5. Contacto</h2>
          <p>
            Para consultas legales, derechos de autor o avisos sobre contenido,
            escríbenos a{" "}
            <a
              href={`mailto:${contactEmail}`}
              className="text-[#E10600] hover:underline"
            >
              {contactEmail}
            </a>{" "}
            o consulta nuestra{" "}
            <Link href="/privacidad" className="text-[#E10600] hover:underline">
              política de privacidad
            </Link>
            .
          </p>
        </section>
      </div>
    </div>
  );
}
