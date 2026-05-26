"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { GitCompare, ShoppingCart, X, Star, Tag, Truck, ShieldCheck } from "lucide-react";
import Link from "next/link";
import Image from "next/image";
import { useSearchStore } from "@/store/searchStore";
import { formatPrice, formatRating, getStoreName, getStoreColor } from "@/lib/utils";
import type { Product } from "@/types";
import { cn } from "@/lib/utils";

const COMPARE_ROWS: { key: keyof Product | string; label: string; icon?: React.ReactNode }[] = [
  { key: "store", label: "Store" },
  { key: "price", label: "Price", icon: <Tag className="h-3.5 w-3.5" /> },
  { key: "original_price", label: "Original Price" },
  { key: "discount_percent", label: "Discount" },
  { key: "rating", label: "Rating", icon: <Star className="h-3.5 w-3.5" /> },
  { key: "review_count", label: "Reviews" },
  { key: "delivery_date", label: "Delivery", icon: <Truck className="h-3.5 w-3.5" /> },
  { key: "free_shipping", label: "Free Shipping" },
  { key: "availability", label: "Availability" },
  { key: "warranty", label: "Warranty", icon: <ShieldCheck className="h-3.5 w-3.5" /> },
  { key: "return_policy", label: "Returns" },
  { key: "brand", label: "Brand" },
];

function formatValue(key: string, value: unknown, currency?: string): string {
  if (value === null || value === undefined) return "—";
  if (key === "price" || key === "original_price") return formatPrice(value as number, currency);
  if (key === "rating") return `${formatRating(value as number)} / 5`;
  if (key === "discount_percent") return `${(value as number).toFixed(0)}%`;
  if (key === "free_shipping") return (value as boolean) ? "✓ Free" : "Paid";
  if (key === "review_count") return (value as number).toLocaleString();
  return String(value);
}

export default function ComparePage() {
  const { savedProducts } = useSearchStore();
  const [selected, setSelected] = useState<Product[]>([]);

  const toggle = (product: Product) => {
    if (selected.find((p) => p.id === product.id)) {
      setSelected(selected.filter((p) => p.id !== product.id));
    } else if (selected.length < 4) {
      setSelected([...selected, product]);
    }
  };

  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-40 px-6 py-4 glass border-b border-white/5">
        <div className="max-w-7xl mx-auto flex items-center gap-4">
          <Link href="/" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center">
              <ShoppingCart className="h-4 w-4 text-white" />
            </div>
            <span className="font-bold text-sm tracking-wide text-gradient">USA Universal Search Agent</span>
          </Link>
          <span className="text-muted-foreground text-sm">/</span>
          <span className="text-sm font-medium">Compare</span>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-10 space-y-8">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <GitCompare className="h-6 w-6 text-cyan-400" /> Product Comparison
          </h1>
          <p className="text-sm text-muted-foreground mt-1">Select up to 4 saved products to compare side-by-side.</p>
        </div>

        {/* Saved Products Selector */}
        {savedProducts.length > 0 && (
          <div className="flex flex-wrap gap-3">
            {savedProducts.map((p) => {
              const isSelected = selected.find((s) => s.id === p.id);
              return (
                <button
                  key={p.id}
                  onClick={() => toggle(p)}
                  className={cn(
                    "flex items-center gap-2 px-3 py-2 rounded-xl border text-sm transition-all",
                    isSelected
                      ? "border-cyan-500/50 bg-cyan-500/10 text-cyan-400"
                      : "border-white/10 text-muted-foreground hover:text-foreground hover:border-white/20"
                  )}
                >
                  {p.title.slice(0, 30)}…
                  {isSelected && <X className="h-3.5 w-3.5" />}
                </button>
              );
            })}
          </div>
        )}

        {selected.length === 0 ? (
          <div className="text-center py-20 space-y-3">
            <GitCompare className="h-16 w-16 text-muted-foreground/30 mx-auto" />
            <p className="text-muted-foreground">Select products from your saved list to compare</p>
            <Link href="/saved" className="text-cyan-400 hover:underline text-sm">Go to Saved Products</Link>
          </div>
        ) : (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="overflow-x-auto">
            <table className="w-full border-collapse">
              <thead>
                <tr>
                  <th className="text-left p-4 text-sm font-medium text-muted-foreground w-36">Feature</th>
                  {selected.map((p) => (
                    <th key={p.id} className="p-4 min-w-[180px]">
                      <div className="text-center space-y-2">
                        {p.image_url && (
                          <div className="w-16 h-16 mx-auto rounded-xl bg-white/5 overflow-hidden relative">
                            <Image src={p.image_url} alt={p.title} fill className="object-contain p-1" unoptimized />
                          </div>
                        )}
                        <p className="text-xs font-medium text-foreground line-clamp-2">{p.title}</p>
                        <div
                          className="inline-block text-xs px-2 py-0.5 rounded-full font-medium"
                          style={{ backgroundColor: `${getStoreColor(p.store)}20`, color: getStoreColor(p.store) }}
                        >
                          {getStoreName(p.store, p.url)}
                        </div>
                      </div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {COMPARE_ROWS.map((row, i) => (
                  <tr key={row.key} className={cn("border-t border-white/5", i % 2 === 0 && "bg-white/5")}>
                    <td className="p-4 text-sm text-muted-foreground flex items-center gap-1.5">
                      {row.icon} {row.label}
                    </td>
                    {selected.map((p) => {
                      const val = (p as Record<string, unknown>)[row.key];
                      const isPrice = row.key === "price";
                      const isBest = isPrice && selected.every((other) =>
                        other.id === p.id || (other.price || 99999) >= (p.price || 99999)
                      );
                      return (
                        <td key={p.id} className={cn("p-4 text-center text-sm", isBest && "text-green-400 font-bold")}>
                          {formatValue(row.key, val, p.currency)}
                          {isBest && selected.length > 1 && (
                            <span className="ml-1 text-xs bg-green-500/10 text-green-400 px-1.5 py-0.5 rounded-full">Best</span>
                          )}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </motion.div>
        )}
      </main>
    </div>
  );
}
