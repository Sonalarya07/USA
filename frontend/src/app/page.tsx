"use client";

import { useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ShoppingCart, Zap, Shield, Globe, ChevronRight } from "lucide-react";
import { SearchBar } from "@/components/search/SearchBar";
import { ProductGrid } from "@/components/product/ProductGrid";
import { AIInsightsPanel } from "@/components/ai/AIInsightsPanel";
import { SearchResultsSkeleton } from "@/components/ui/LoadingSkeleton";
import { useSearchStore } from "@/store/searchStore";
import { searchProducts } from "@/lib/api";
import type { SearchResponseWithIntelligence } from "@/types";
import toast from "react-hot-toast";

// Product Intelligence Components
import { ProductGroupSection } from "@/components/product/ProductGroupSection";
import { MismatchWarning } from "@/components/product/MismatchWarning";
import { SimilarProductRecommendations } from "@/components/product/SimilarProductRecommendations";

const FEATURE_PILLS = [
  { icon: Globe, label: "Amazon · Flipkart · Croma · Reliance Digital" },
  { icon: Zap, label: "AI Recommendations" },
  { icon: Shield, label: "Review Analysis" },
];

export default function HomePage() {
  const { addToHistory } = useSearchStore();
  const [results, setResults] = useState<SearchResponseWithIntelligence | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [currentQuery, setCurrentQuery] = useState("");
  const [hasSearched, setHasSearched] = useState(false);

  const handleSearch = useCallback(async (query: string) => {
    setIsLoading(true);
    setCurrentQuery(query);
    setHasSearched(true);
    addToHistory(query);

    try {
      const data = await searchProducts({ query, limit: 18 }) as SearchResponseWithIntelligence;
      setResults(data);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Search failed. Please try again.";
      toast.error(msg);
      setResults(null);
    } finally {
      setIsLoading(false);
    }
  }, [addToHistory]);

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="sticky top-0 z-40 px-6 py-4 glass border-b border-white/5">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center">
              <ShoppingCart className="h-4 w-4 text-white" />
            </div>
            <span className="font-bold text-sm tracking-wide text-gradient">USA Universal Search Agent</span>
          </div>
          <nav className="hidden md:flex items-center gap-6 text-sm text-muted-foreground">
            <a href="/saved" className="hover:text-foreground transition-colors">Saved</a>
            <a href="/alerts" className="hover:text-foreground transition-colors">Alerts</a>
            <a href="/compare" className="hover:text-foreground transition-colors">Compare</a>
          </nav>
        </div>
      </header>

      <main className="flex-1 px-4 sm:px-6">
        <div className="max-w-7xl mx-auto py-8 sm:py-12 space-y-8">

          {/* Hero — shown before first search */}
          <AnimatePresence>
            {!hasSearched && (
              <motion.section
                initial={{ opacity: 1 }}
                exit={{ opacity: 0, y: -20 }}
                className="text-center space-y-6 py-12 sm:py-20"
              >
                <motion.div
                  initial={{ opacity: 0, y: 30 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.1 }}
                >
                  <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full glass text-xs text-cyan-400 border border-cyan-500/20 mb-6">
                    <Zap className="h-3.5 w-3.5" />
                    Powered by AI · Searches Multiple Stores Simultaneously
                  </div>

                  <h1 className="text-4xl sm:text-6xl font-bold tracking-tight">
                    <span className="text-gradient">Find Anything.</span>
                    <br />
                    <span className="text-foreground">Buy Smarter.</span>
                  </h1>

                  <p className="mt-4 text-base sm:text-lg text-muted-foreground max-w-xl mx-auto">
                    Your AI shopping advisor searches Amazon, Flipkart, Croma, Reliance Digital and more — then tells you exactly where to buy and why.
                  </p>
                </motion.div>

                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.2 }}
                >
                  <SearchBar onSearch={handleSearch} disabled={isLoading} />
                </motion.div>

                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: 0.35 }}
                  className="flex flex-wrap items-center justify-center gap-3"
                >
                  {FEATURE_PILLS.map(({ icon: Icon, label }) => (
                    <div key={label} className="flex items-center gap-1.5 px-3 py-1.5 rounded-full glass text-xs text-muted-foreground">
                      <Icon className="h-3.5 w-3.5 text-cyan-400" />
                      {label}
                    </div>
                  ))}
                </motion.div>

                {/* Example queries */}
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: 0.45 }}
                  className="flex flex-wrap items-center justify-center gap-2 pt-4"
                >
                  <span className="text-xs text-muted-foreground">Try:</span>
                  {["iPhone 15 Pro", "Gaming laptop under 80000", "Samsung Galaxy S24"].map((q) => (
                    <button
                      key={q}
                      onClick={() => handleSearch(q)}
                      className="flex items-center gap-1 px-3 py-1.5 rounded-full glass text-xs text-muted-foreground hover:text-foreground hover:bg-white/5 transition-colors border border-white/5 hover:border-white/15"
                    >
                      {q} <ChevronRight className="h-3 w-3" />
                    </button>
                  ))}
                </motion.div>
              </motion.section>
            )}
          </AnimatePresence>

          {/* Compact Search Bar after first search */}
          {hasSearched && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
              <SearchBar onSearch={handleSearch} disabled={isLoading} />
            </motion.div>
          )}

          {/* Results */}
          <AnimatePresence mode="wait">
            {isLoading && (
              <motion.div key="skeleton" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
                <SearchResultsSkeleton count={6} />
              </motion.div>
            )}

            {!isLoading && results && (
              <motion.div
                key="results"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="space-y-6"
              >
                {/* AI Insights — only show if recommendation present */}
                {results.ai_recommendation && (
                  <AIInsightsPanel
                    recommendation={results.ai_recommendation}
                    query={currentQuery}
                    autoStream={false}
                  />
                )}

                {/* Mismatch Warnings */}
                {results.intelligence_analysis?.mismatch_warnings &&
                  results.intelligence_analysis.mismatch_warnings.length > 0 && (
                  <MismatchWarning warnings={results.intelligence_analysis.mismatch_warnings} />
                )}

                {/* Product Intelligence: Grouped Results */}
                {results.intelligence_analysis?.grouped_results && (
                  <ProductGroupSection analysis={results.intelligence_analysis} />
                )}

                {/* Results header */}
                <div>
                  <h2 className="text-lg font-semibold text-foreground">
                    Results for <span className="text-gradient">"{currentQuery}"</span>
                  </h2>
                  <p className="text-sm text-muted-foreground mt-0.5">
                    Found {results.total} products across{" "}
                    {new Set(results.products.map((p) => p.store)).size} stores
                  </p>
                </div>

                <ProductGrid
                  products={results.products}
                  recommendation={results.ai_recommendation}
                  total={results.total}
                />

                {/* Similar Product Recommendations */}
                {results.intelligence_analysis?.recommendations &&
                  results.intelligence_analysis.recommendations.length > 0 && (
                  <SimilarProductRecommendations
                    recommendations={results.intelligence_analysis.recommendations}
                  />
                )}
              </motion.div>
            )}

            {!isLoading && hasSearched && !results && (
              <motion.div
                key="empty"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="text-center py-24 space-y-3"
              >
                <p className="text-2xl font-semibold text-muted-foreground">No results found</p>
                <p className="text-sm text-muted-foreground">Try a different query or check your connection.</p>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </main>

      <footer className="py-6 px-6 border-t border-white/5 text-center text-xs text-muted-foreground">
        USA Universal Search Agent · AI-powered shopping intelligence
      </footer>
    </div>
  );
}
