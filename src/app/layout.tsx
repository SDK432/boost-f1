import type { Metadata } from "next";
import { Barlow_Condensed, Geist, Geist_Mono } from "next/font/google";
import { GoogleAnalytics } from "@next/third-parties/google";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import { publicSiteUrl } from "@/lib/site";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

const brand = Barlow_Condensed({
  weight: "800",
  style: "italic",
  subsets: ["latin"],
  variable: "--font-barlow-condensed",
  display: "swap",
});

const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || publicSiteUrl;

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: {
    default: "Boost F1 — Noticias y análisis de Fórmula 1",
    template: "%s | Boost F1",
  },
  description:
    "Medio independiente de noticias, análisis, resultados y opinión sobre Fórmula 1, en español.",
  keywords: [
    "Fórmula 1",
    "F1",
    "noticias F1",
    "análisis F1",
    "Boost F1",
    "motorsport",
  ],
  authors: [{ name: "Boost F1" }],
  openGraph: {
    type: "website",
    locale: "es_ES",
    siteName: "Boost F1",
    title: "Boost F1 — Noticias y análisis de Fórmula 1",
    description:
      "Noticias y análisis de Fórmula 1 para aficionados de habla hispana.",
  },
  twitter: {
    card: "summary_large_image",
    title: "Boost F1",
    description: "Noticias y análisis de Fórmula 1 en español.",
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-image-preview": "large",
      "max-snippet": -1,
      "max-video-preview": -1,
    },
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="es"
      className={`${geistSans.variable} ${geistMono.variable} ${brand.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">
        <Header />
        <main className="flex-1">{children}</main>
        <Footer />
      </body>
      <GoogleAnalytics gaId="G-YGG1EE78ZT" />
    </html>
  );
}
