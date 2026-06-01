"use client";

import { motion } from "framer-motion";
import { ExternalLink, Star, Truck, Shield, TrendingDown, Crown, Zap } from "lucide-react";
import type { SmartComparison, ComparisonEntry } from "@/types";
import { formatPrice, getStoreName, getStoreColor, formatRating, cn } from "@/lib/utils";

interface SmartComparisonTableProps {
  comparison: SmartComparison;
}

export function SmartComparisonTable({ comparison }: SmartComparisonTableProps) {
  if (!comparison || comparison.entries.length === 0) return null;

  const maxPrice = Math.max(...comparison.entries.map(e => e.price || 0));
  const minPrice = Math.min(...comparison.entries.map(e => e.price || Infinity));

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl overflow-hidden border border-white/10"
    >
      {/* Header */}
      <div className="px-5 py-4 border-b border-white/5 bg-gradient-to-r from-cyan-500/5 to-blue-500/5">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-cyan-500/20 to-blue-500/20 flex items-center justify-center">
            <Crown className="h-5 w-5 text-cyan-400" />
          </div>
          <div>
            <h3 className="font-semibold text-foreground text-sm">Price Comparison</h3>
            <p className="text-xs text-muted-foreground mt-0.5">
              {comparison.price_range && `${comparison.price_range} · `}
              {comparison.entries.length} store{comparison.entries.length > 1 ? "s" : ""}
            </p>
          </div>
          {comparison.savings !== null && comparison.savings !== undefined && comparison.savings > 0 && (
            <div className="ml-auto flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-green-500/10 border border-green-500/20">
              <TrendingDown className="h-3.5 w-3.5 text-green-400" />
              <span className="text-xs font-medium text-green-400">
                Save {formatPrice(comparison.savings, "INR")}
              </span>
            </div>
          )}
        </div>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-white/5">
              <th className="text-left px-4 py-3 text-xs font-medium text-muted-foreground">Store</th>
              <th className="text-right px-4 py-3 text-xs font-medium text-muted-foreground">Price</th>
              <th className="text-right px-4 py-3 text-xs font-medium text-muted-foreground">Rating</th>
              <th className="text-right px-4 py-3 text-xs font-medium text-muted-foreground">Trust</th>
              <th className="text-right px-4 py-3 text-xs font-medium text-muted-foreground hidden sm:table-cell">Delivery</th>
              <th className="text-right px-4 py-3 text-xs font-medium text-muted-foreground hidden md:table-cell">Discount</th>
              <th className="text-center px-4 py-3 text-xs font-medium text-muted-foreground">Link</th>
            </tr>
          </thead>
          <tbody>
            {comparison.entries.map((entry, i) => {
              const isBestPrice = entry.price === comparison.best_price && entry.price !== null;
              const priceRatio = entry.price ? (entry.price / maxPrice) * 100 : 0;

              return (
                <motion.tr
                  key={entry.product_id || i}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.05 }}
                  className={cn(
                    "border-b border-white/5 transition-colors hover:bg-white/5",
                    isBestPrice && "bg-gradient-to-r from-green-500/5 to-transparent"
                  )}
                >
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      <div
                        className="w-2 h-2 rounded-full shrink-0"
                        style={{ backgroundColor: getStoreColor(entry.website as any) || "#888" }}
                      />
                      <span className="font-medium text-foreground text-xs">
                        {getStoreName(entry.website as any, entry.url)}
                      </span>
                      {isBestPrice && (
                        <span className="flex items-center gap-0.5 px-1.5 py-0.5 rounded-full bg-green-500/15 text-green-400 text-[10px] font-semibold">
                          <Zap className="h-2.5 w-2.5" /> Best
                        </span>
                      )}
                    </div>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <div className="relative">
                      <div className="text-sm font-bold text-foreground">
                        {formatPrice(entry.price, "INR")}
                      </div>
                      {entry.original_price && entry.original_price > (entry.price || 0) && (
                        <div className="text-xs text-muted-foreground line-through">
                          {formatPrice(entry.original_price, "INR")}
                        </div>
                      )}
                      {/* Price bar */}
                      {entry.price && (
                        <div className="mt-1 h-1 w-full rounded-full bg-white/5 overflow-hidden">
                          <div
                            className={cn(
                              "h-full rounded-full transition-all",
                              isBestPrice ? "bg-green-500" : "bg-white/10"
                            )}
                            style={{ width: `${100 - priceRatio}%` }}
                          />
                        </div>
                      )}
                    </div>
                  </td>
                  <td className="px-4 py-3 text-right">
                    {entry.rating && (
                      <div className="flex items-center justify-end gap-1">
                        <Star className="h-3 w-3 fill-yellow-400 text-yellow-400" />
                        <span className="text-xs font-medium text-foreground">
                          {formatRating(entry.rating)}
                        </span>
                      </div>
                    )}
                  </td>
                  <td className="px-4 py-3 text-right">
                    {entry.website_rating && (
                      <div className="flex items-center justify-end gap-1">
                        <Shield className={cn(
                          "h-3 w-3",
                          entry.trust_level === "High" ? "text-green-400" :
                          entry.trust_level === "Medium" ? "text-yellow-400" :
                          entry.trust_level === "Low" ? "text-red-400" : "text-gray-400"
                        )} />
                        <span className="text-xs text-muted-foreground">{entry.website_rating.toFixed(1)}</span>
                      </div>
                    )}
                  </td>
                  <td className="px-4 py-3 text-right hidden sm:table-cell">
                    <div className="flex items-center justify-end gap-1">
                      {entry.free_shipping && <Truck className="h-3 w-3 text-green-400" />}
                      <span className={cn(
                        "text-xs",
                        entry.delivery_date?.toLowerCase().includes("today") ? "text-green-400" :
                        entry.delivery_date?.toLowerCase().includes("tomorrow") ? "text-cyan-400" :
                        "text-muted-foreground"
                      )}>
                        {entry.delivery_date || "—"}
                      </span>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-right hidden md:table-cell">
                    <span className={cn(
                      "text-xs font-medium",
                      entry.discount_percent && entry.discount_percent > 0 ? "text-green-400" : "text-muted-foreground"
                    )}>
                      {entry.discount_percent && entry.discount_percent > 0
                        ? `${entry.discount_percent.toFixed(0)}% off`
                        : "—"}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-center">
                    <a
                      href={entry.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center justify-center w-8 h-8 rounded-lg bg-white/5 hover:bg-white/10 text-muted-foreground hover:text-foreground transition-colors"
                    >
                      <ExternalLink className="h-3.5 w-3.5" />
                    </a>
                  </td>
                </motion.tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Footer - summary */}
      {comparison.best_price_website && (
        <div className="px-5 py-3 border-t border-white/5 flex items-center gap-2 text-xs text-muted-foreground">
          <Zap className="h-3.5 w-3.5 text-cyan-400" />
          Best price at <span className="font-medium text-foreground">{getStoreName(comparison.best_price_website as any, "")}</span>
          {comparison.savings !== null && comparison.savings > 0 && (
            <> — save <span className="font-medium text-green-400">{formatPrice(comparison.savings, "INR")}</span></>
          )}
        </div>
      )}
    </motion.div>
  );
}
