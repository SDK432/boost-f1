"use client";

import { useState } from "react";
import type { Article } from "@/lib/types";
import ArticleCard from "./ArticleCard";

interface ArticleGridProps {
  articles: Article[];
  pageSize?: number;
}

export default function ArticleGrid({
  articles,
  pageSize = 12,
}: ArticleGridProps) {
  const [visibleCount, setVisibleCount] = useState(pageSize);

  const visible = articles.slice(0, visibleCount);
  const remaining = articles.length - visible.length;

  return (
    <div>
      <div className="grid gap-6 sm:grid-cols-2">
        {visible.map((article) => (
          <ArticleCard key={article.slug} article={article} />
        ))}
      </div>

      {remaining > 0 && (
        <div className="mt-8 flex justify-center">
          <button
            type="button"
            onClick={() => setVisibleCount((count) => count + pageSize)}
            className="inline-flex items-center gap-3 rounded-lg border border-white/15 bg-zinc-950 px-6 py-3 text-xs font-bold uppercase tracking-[0.18em] text-white transition hover:border-[#E10600] hover:bg-[#E10600]"
          >
            <span>Cargar más artículos</span>
            <span className="font-mono text-[11px] text-zinc-400">
              +{Math.min(pageSize, remaining)} de {remaining}
            </span>
          </button>
        </div>
      )}
    </div>
  );
}
