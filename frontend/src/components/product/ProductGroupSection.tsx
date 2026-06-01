"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Package, Layers, Shuffle, ChevronDown, ChevronUp, Zap } from "lucide-react";
import { ProductCard } from "./ProductCard";
import { SpecBadges } from "./SpecBadges";
import type { ProductGroup, IntelligenceAnalysis, ProductSpecifications } from "@/types";
import { cn, formatPrice } from "@/lib/utils";

interface ProductGroupSectionProps {
  analysis: IntelligenceAnalysis;
}

const GROUP_CONFIG = {
  exact_match: {
    icon: Package,
    label: "Exact Match",
    color: "text-green-400",
    bg: "bg-green-500/5",
    border: "border-green-500/20",
    accent: "from-green-500/10 to-transparent",
  },
  different_variant: {
    icon: Layers,
    label: "Different Variant",
    color: "text-amber-400",
    bg: "bg-amber-500/5",
    border: "border-amber-500/20",
    accent: "from-amber-500/10 to-transparent",
  },
  similar_product: {
    icon: Shuffle,
    label: "Similar Product",
    color: "text-blue-400",
    bg: "bg-blue-500/5",
    border: "border-blue-500/20",
    accent: "from-blue-500/10 to-transparent",
  },
};

export function ProductGroupSection({ analysis }: ProductGroupSectionProps) {
  if (!analysis?.grouped_results) return null;

  const { exact_matches, different_variants, similar_products } = analysis.grouped_results;

  // Show exact matches with their comparison
  return (
    <div className="space-y-6">
      {/* Exact Matches */}
      {exact_matches.length > 0 && (
        <GroupCluster
          groups={exact_matches}
          groupType="exact_match"
          analysis={analysis}
          defaultExpanded={true}
        />
      )}

      {/* Different Variants */}
      {different_variants.length > 0 && (
        <GroupCluster
          groups={different_variants}
          groupType="different_variant"
          analysis={analysis}
        />
      )}

      {/* Similar Products */}
      {similar_products.length > 0 && (
        <GroupCluster
          groups={similar_products}
          groupType="similar_product"
          analysis={analysis}
        />
      )}
    </div>
  );
}

function GroupCluster({
  groups,
  groupType,
  analysis,
  defaultExpanded = false,
}: {
  groups: ProductGroup[];
  groupType: "exact_match" | "different_variant" | "similar_product";
  analysis: IntelligenceAnalysis;
  defaultExpanded?: boolean;
}) {
  const [expanded, setExpanded] = useState(defaultExpanded || groups.length <= 2);
  const config = GROUP_CONFIG[groupType];
  const Icon = config.icon;

  // For exact matches, show the comparison table
  const showComparison = groupType === "exact_match" && analysis.smart_comparison;

  return (
    <div className={cn("rounded-2xl overflow-hidden border", config.border)}>
      {/* Header */}
      <button
        onClick={() => setExpanded(!expanded)}
        className={cn(
          "w-full flex items-center gap-3 px-5 py-3.5 text-left transition-colors",
          config.bg
        )}
      >
        <div className={cn(
          "w-9 h-9 rounded-xl flex items-center justify-center",
          `${config.bg} border ${config.border}`
        )}>
          <Icon className={cn("h-4 w-4", config.color)} />
        </div>
        <div className="flex-1 min-w-0">
          <p className={cn("text-sm font-semibold", config.color)}>
            {config.label} ({groups.length} group{groups.length > 1 ? "s" : ""})
          </p>
          <p className="text-xs text-muted-foreground mt-0.5">
            {groups.reduce((sum, g) => sum + g.count, 0)} products across stores
          </p>
        </div>
        {expanded ? (
          <ChevronUp className="h-4 w-4 text-muted-foreground shrink-0" />
        ) : (
          <ChevronDown className="h-4 w-4 text-muted-foreground shrink-0" />
        )}
      </button>

      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
          >
            {/* Smart comparison for exact matches */}
            {showComparison && (
              <div className="px-4 pt-4">
                <div className={cn(
                  "rounded-xl border p-4",
                  "border-cyan-500/20 bg-gradient-to-r from-cyan-500/5 to-blue-500/5"
                )}>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                    {groups[0]?.products[0] && (
                      <div>
                        <p className="text-xs text-muted-foreground">Product</p>
                        <p className="text-sm font-medium text-foreground mt-0.5 truncate" title={groups[0].label}>
                          {groups[0].label}
                        </p>
                      </div>
                    )}
                    {analysis.smart_comparison?.best_price_website && (
                      <div>
                        <p className="text-xs text-muted-foreground">Best Store</p>
                        <p className="text-sm font-medium text-cyan-400 mt-0.5">
                          {analysis.smart_comparison.best_price_website}
                        </p>
                      </div>
                    )}
                    {analysis.smart_comparison?.best_price && (
                      <div>
                        <p className="text-xs text-muted-foreground">Best Price</p>
                        <p className="text-sm font-bold text-green-400 mt-0.5">
                          {formatPrice(analysis.smart_comparison.best_price, "INR")}
                        </p>
                      </div>
                    )}
                    {analysis.smart_comparison?.savings !== null && analysis.smart_comparison?.savings !== undefined && analysis.smart_comparison.savings > 0 && (
                      <div>
                        <p className="text-xs text-muted-foreground">Savings</p>
                        <div className="flex items-center gap-1 mt-0.5">
                          <Zap className="h-3 w-3 text-green-400" />
                          <p className="text-sm font-bold text-green-400">
                            {formatPrice(analysis.smart_comparison.savings, "INR")}
                          </p>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            )}

            {/* Groups */}
            <div className="p-4 space-y-4">
              {groups.map((group) => (
                <div key={group.group_id} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <h4 className="text-sm font-medium text-foreground">{group.label}</h4>
                    {group.min_price && group.max_price && group.min_price !== group.max_price && (
                      <span className="text-xs text-muted-foreground">
                        {formatPrice(group.min_price, "INR")} – {formatPrice(group.max_price, "INR")}
                      </span>
                    )}
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                    {group.products.map((product: any, i: number) => (
                      <ProductCard key={product.id || i} product={product} />
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
