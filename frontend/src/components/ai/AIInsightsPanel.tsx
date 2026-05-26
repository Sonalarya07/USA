"use client";

import { useEffect, useRef } from "react";
import { Bot, Sparkles, Loader2, Star, Tag, Zap, Truck } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useSearchStore } from "@/store/searchStore";
import { streamSearchInsights } from "@/lib/api";
import { formatPrice, getStoreName } from "@/lib/utils";
import type { AIRecommendation } from "@/types";

interface AIInsightsPanelProps {
  recommendation: AIRecommendation | null;
  query: string;
  autoStream?: boolean;
}

export function AIInsightsPanel({ recommendation, query, autoStream = false }: AIInsightsPanelProps) {
  const { streamingInsight, isStreaming, appendStreamToken, resetStream, setStreaming } = useSearchStore();
  const hasStreamed = useRef(false);

  useEffect(() => {
    if (!autoStream || hasStreamed.current || !query) return;
    hasStreamed.current = true;
    resetStream();
    setStreaming(true);
    const cleanup = streamSearchInsights(
      query,
      (token) => appendStreamToken(token),
      () => setStreaming(false),
    );
    return cleanup;
  }, [query, autoStream]);

  const displayText = streamingInsight || recommendation?.explanation || "";

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl overflow-hidden"
      style={{
        background: "linear-gradient(135deg, rgba(0,212,255,0.05) 0%, rgba(191,90,242,0.05) 100%)",
        border: "1px solid rgba(0,212,255,0.15)",
      }}
    >
      {/* Header */}
      <div className="px-5 py-4 border-b border-white/5 flex items-center gap-3">
        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-cyan-500/20 to-purple-500/20 flex items-center justify-center">
          <Bot className="h-5 w-5 text-cyan-400" />
        </div>
        <div>
          <h3 className="font-semibold text-foreground text-sm flex items-center gap-2">
            AI Shopping Advisor
            <span className="px-2 py-0.5 rounded-full bg-cyan-500/10 text-cyan-400 text-xs">Live</span>
          </h3>
          <p className="text-xs text-muted-foreground">Analyzing products across all stores</p>
        </div>
        {isStreaming && <Loader2 className="h-4 w-4 text-cyan-400 animate-spin ml-auto" />}
      </div>

      {/* AI Text */}
      <div className="px-5 py-4">
        {displayText ? (
          <p className="text-sm text-foreground/90 leading-relaxed">
            {displayText}
            {isStreaming && (
              <span className="inline-block w-1.5 h-4 ml-0.5 bg-cyan-400 animate-pulse rounded-sm" />
            )}
          </p>
        ) : (
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <Loader2 className="h-4 w-4 animate-spin" />
            <span>Generating recommendation...</span>
          </div>
        )}
      </div>

      {/* Quick Picks */}
      {recommendation && (
        <div className="px-5 pb-5 grid grid-cols-2 gap-3 sm:grid-cols-4">
          {recommendation.best_overall && (
            <QuickPickCard
              label="Best Overall"
              icon={<Zap className="h-3.5 w-3.5" />}
              color="cyan"
              store={getStoreName(recommendation.best_overall.store, recommendation.best_overall.url)}
              price={formatPrice(recommendation.best_overall.price, recommendation.best_overall.currency)}
            />
          )}
          {recommendation.cheapest && (
            <QuickPickCard
              label="Cheapest"
              icon={<Tag className="h-3.5 w-3.5" />}
              color="green"
              store={getStoreName(recommendation.cheapest.store, recommendation.cheapest.url)}
              price={formatPrice(recommendation.cheapest.price, recommendation.cheapest.currency)}
            />
          )}
          {recommendation.best_value && (
            <QuickPickCard
              label="Best Value"
              icon={<Star className="h-3.5 w-3.5" />}
              color="purple"
              store={getStoreName(recommendation.best_value.store, recommendation.best_value.url)}
              price={formatPrice(recommendation.best_value.price, recommendation.best_value.currency)}
            />
          )}
          {recommendation.fastest_delivery && (
            <QuickPickCard
              label="Fastest Ship"
              icon={<Truck className="h-3.5 w-3.5" />}
              color="orange"
              store={getStoreName(recommendation.fastest_delivery.store, recommendation.fastest_delivery.url)}
              price={formatPrice(recommendation.fastest_delivery.price, recommendation.fastest_delivery.currency)}
            />
          )}
        </div>
      )}
    </motion.div>
  );
}

function QuickPickCard({
  label, icon, color, store, price
}: {
  label: string; icon: React.ReactNode; color: string; store: string; price: string;
}) {
  const colorMap: Record<string, string> = {
    cyan: "text-cyan-400 bg-cyan-500/10 border-cyan-500/20",
    green: "text-green-400 bg-green-500/10 border-green-500/20",
    purple: "text-purple-400 bg-purple-500/10 border-purple-500/20",
    orange: "text-orange-400 bg-orange-500/10 border-orange-500/20",
  };

  return (
    <div className={`rounded-xl p-3 border ${colorMap[color] || colorMap.cyan}`}>
      <div className={`flex items-center gap-1.5 text-xs font-medium mb-1.5 ${colorMap[color]?.split(" ")[0]}`}>
        {icon} {label}
      </div>
      <p className="text-sm font-bold text-foreground">{store}</p>
      <p className="text-xs text-muted-foreground mt-0.5">{price}</p>
    </div>
  );
}
