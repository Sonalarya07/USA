"use client";

import { useState } from "react";
import { SlidersHorizontal, LayoutGrid, List, ArrowUpDown } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { ProductCard } from "./ProductCard";
import type { Product, AIRecommendation, SortOption } from "@/types";
import { cn } from "@/lib/utils";
import { STORE_LABELS } from "@/lib/utils";
import type { Store } from "@/types";

interface ProductGridProps {
  products: Product[];
  recommendation: AIRecommendation | null;
  total: number;
}

const SORT_OPTIONS: { value: SortOption; label: string }[] = [
  { value: "relevance", label: "Most Relevant" },
  { value: "price_asc", label: "Price: Low to High" },
  { value: "price_desc", label: "Price: High to Low" },
  { value: "rating", label: "Highest Rated" },
  { value: "reviews", label: "Most Reviews" },
  { value: "trust_score", label: "Website Trust" },
];

const STORES: Store[] = ["amazon", "walmart", "bestbuy"];

export function ProductGrid({ products, recommendation, total }: ProductGridProps) {
  const [sortBy, setSortBy] = useState<SortOption>("relevance");
  const [filterStore, setFilterStore] = useState<string | null>(null);
  const [view, setView] = useState<"grid" | "list">("grid");
  const [showFilters, setShowFilters] = useState(false);

  const sorted = [...products]
    .filter((p) => !filterStore || p.store === filterStore)
    .sort((a, b) => {
      switch (sortBy) {
        case "price_asc": return (a.price || 99999) - (b.price || 99999);
        case "price_desc": return (b.price || 0) - (a.price || 0);
        case "rating": return (b.rating || 0) - (a.rating || 0);
        case "reviews": return (b.review_count || 0) - (a.review_count || 0);
        case "trust_score": return (b.website_rating?.rating || 0) - (a.website_rating?.rating || 0);
        default: return 0;
      }
    });

  return (
    <div className="space-y-4">
      {/* Controls */}
      <div className="flex items-center justify-between gap-3 flex-wrap">
        <p className="text-sm text-muted-foreground">
          Showing <span className="text-foreground font-medium">{sorted.length}</span> of {total} results
        </p>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowFilters(!showFilters)}
            className={cn(
              "flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm transition-colors",
              showFilters ? "bg-white/10 text-foreground" : "text-muted-foreground hover:text-foreground hover:bg-white/5"
            )}
          >
            <SlidersHorizontal className="h-4 w-4" /> Filters
          </button>

          <div className="flex items-center gap-1 rounded-lg border border-white/10 p-0.5">
            <button
              onClick={() => setView("grid")}
              className={cn("p-1.5 rounded-md transition-colors", view === "grid" ? "bg-white/10 text-foreground" : "text-muted-foreground")}
            >
              <LayoutGrid className="h-3.5 w-3.5" />
            </button>
            <button
              onClick={() => setView("list")}
              className={cn("p-1.5 rounded-md transition-colors", view === "list" ? "bg-white/10 text-foreground" : "text-muted-foreground")}
            >
              <List className="h-3.5 w-3.5" />
            </button>
          </div>

          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value as SortOption)}
            className="text-sm bg-transparent border border-white/10 rounded-lg px-3 py-1.5 text-foreground outline-none cursor-pointer"
          >
            {SORT_OPTIONS.map((o) => (
              <option key={o.value} value={o.value} className="bg-gray-900">{o.label}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Store Filter */}
      <AnimatePresence>
        {showFilters && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="flex flex-wrap gap-2"
          >
            <button
              onClick={() => setFilterStore(null)}
              className={cn(
                "px-3 py-1.5 rounded-full text-sm transition-colors border",
                !filterStore ? "bg-cyan-500/20 text-cyan-400 border-cyan-500/30" : "border-white/10 text-muted-foreground hover:text-foreground"
              )}
            >
              All Stores
            </button>
            {STORES.map((store) => (
              <button
                key={store}
                onClick={() => setFilterStore(filterStore === store ? null : store)}
                className={cn(
                  "px-3 py-1.5 rounded-full text-sm transition-colors border",
                  filterStore === store ? "bg-cyan-500/20 text-cyan-400 border-cyan-500/30" : "border-white/10 text-muted-foreground hover:text-foreground"
                )}
              >
                {STORE_LABELS[store]}
              </button>
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Grid */}
      <div className={cn(
        "grid gap-4",
        view === "grid" ? "grid-cols-1 sm:grid-cols-2 lg:grid-cols-3" : "grid-cols-1"
      )}>
        {sorted.map((product, i) => (
          <ProductCard
            key={product.id || i}
            product={product}
            rank={i + 1}
            isBestPick={recommendation?.best_overall?.id === product.id}
            isCheapest={recommendation?.cheapest?.id === product.id}
            isBestValue={recommendation?.best_value?.id === product.id}
          />
        ))}
      </div>

      {sorted.length === 0 && (
        <div className="text-center py-16 text-muted-foreground">
          <p className="text-lg">No products match your filters.</p>
          <button onClick={() => setFilterStore(null)} className="mt-2 text-cyan-400 hover:underline text-sm">
            Clear filters
          </button>
        </div>
      )}
    </div>
  );
}
