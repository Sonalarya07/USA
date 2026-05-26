"use client";

import { motion } from "framer-motion";
import { Heart, ShoppingCart, Trash2 } from "lucide-react";
import Link from "next/link";
import { useSearchStore } from "@/store/searchStore";
import { ProductCard } from "@/components/product/ProductCard";

export default function SavedPage() {
  const { savedProducts, removeProduct } = useSearchStore();

  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-40 px-6 py-4 glass border-b border-white/5">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center">
              <ShoppingCart className="h-4 w-4 text-white" />
            </div>
            <span className="font-bold text-sm tracking-wide text-gradient">USA Universal Search Agent</span>
          </Link>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-10 space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold flex items-center gap-2">
              <Heart className="h-6 w-6 text-red-400 fill-current" />
              Saved Products
            </h1>
            <p className="text-sm text-muted-foreground mt-1">{savedProducts.length} items saved</p>
          </div>
          {savedProducts.length > 0 && (
            <button
              onClick={() => savedProducts.forEach((p) => removeProduct(p.id))}
              className="flex items-center gap-1.5 text-sm text-muted-foreground hover:text-red-400 transition-colors"
            >
              <Trash2 className="h-4 w-4" /> Clear all
            </button>
          )}
        </div>

        {savedProducts.length === 0 ? (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-center py-24 space-y-3">
            <Heart className="h-16 w-16 text-muted-foreground/30 mx-auto" />
            <p className="text-lg font-medium text-muted-foreground">No saved products yet</p>
            <Link href="/" className="text-cyan-400 hover:underline text-sm">Start searching</Link>
          </motion.div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {savedProducts.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
