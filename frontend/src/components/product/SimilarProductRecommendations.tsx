"use client";

import { motion } from "framer-motion";
import { Sparkles, TrendingUp } from "lucide-react";
import type { SimilarProductRecommendation } from "@/types";
import { formatPrice, getStoreName, cn } from "@/lib/utils";

interface SimilarProductRecommendationsProps {
  recommendations: SimilarProductRecommendation[];
}

export function SimilarProductRecommendations({ recommendations }: SimilarProductRecommendationsProps) {
  if (!recommendations || recommendations.length === 0) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl overflow-hidden border border-purple-500/20 bg-gradient-to-r from-purple-500/5 to-pink-500/5"
    >
      <div className="px-5 py-4 border-b border-white/5 flex items-center gap-3">
        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-purple-500/20 to-pink-500/20 flex items-center justify-center">
          <Sparkles className="h-5 w-5 text-purple-400" />
        </div>
        <div>
          <h3 className="font-semibold text-foreground text-sm">You might also like</h3>
          <p className="text-xs text-muted-foreground">Similar products worth considering</p>
        </div>
      </div>

      <div className="p-4 space-y-2">
        {recommendations.map((rec, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.08 }}
            className="flex items-center gap-3 p-3 rounded-xl bg-white/5 hover:bg-white/10 transition-colors"
          >
            {/* Score circle */}
            <div className={cn(
              "w-10 h-10 rounded-full flex items-center justify-center text-sm font-bold shrink-0",
              rec.similarity_score >= 70 ? "bg-purple-500/20 text-purple-400" :
              rec.similarity_score >= 50 ? "bg-blue-500/20 text-blue-400" :
              "bg-amber-500/20 text-amber-400"
            )}>
              {Math.round(rec.similarity_score)}
            </div>

            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-foreground truncate">
                {rec.product?.title || "Unknown"}
              </p>
              <div className="flex items-center gap-2 mt-0.5">
                <span className="text-xs text-muted-foreground">
                  {rec.product?.store ? getStoreName(rec.product.store as any, rec.product.url) : ""}
                </span>
                {rec.product?.price && (
                  <span className="text-xs font-medium text-green-400">
                    {formatPrice(rec.product.price, rec.product.currency)}
                  </span>
                )}
                <span className="text-xs text-muted-foreground">{rec.match_reason}</span>
              </div>
            </div>

            <div className="flex items-center gap-1 text-xs text-purple-400 shrink-0">
              <TrendingUp className="h-3 w-3" />
              {Math.round(rec.similarity_score)}%
            </div>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
}
