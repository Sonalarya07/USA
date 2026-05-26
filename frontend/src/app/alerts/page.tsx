"use client";

import { useState } from "react";
import { Bell, ShoppingCart, Plus } from "lucide-react";
import Link from "next/link";
import { motion } from "framer-motion";
import toast from "react-hot-toast";
import { createPriceAlert } from "@/lib/api";
import { formatPrice } from "@/lib/utils";

export default function AlertsPage() {
  const [email, setEmail] = useState("");
  const [productId, setProductId] = useState("");
  const [targetPrice, setTargetPrice] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email || !productId || !targetPrice) return;
    setSubmitting(true);
    try {
      await createPriceAlert(productId, email, parseFloat(targetPrice));
      toast.success("Price alert created! We'll notify you when the price drops.");
      setProductId(""); setTargetPrice("");
    } catch (err: unknown) {
      toast.error(err instanceof Error ? err.message : "Failed to create alert");
    } finally {
      setSubmitting(false);
    }
  };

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

      <main className="max-w-2xl mx-auto px-4 sm:px-6 py-10 space-y-8">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <Bell className="h-6 w-6 text-cyan-400" /> Price Alerts
          </h1>
          <p className="text-sm text-muted-foreground mt-1">Get notified when a product drops below your target price.</p>
        </div>

        <motion.form
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          onSubmit={handleCreate}
          className="rounded-2xl glass p-6 space-y-4"
        >
          <h2 className="font-semibold text-foreground flex items-center gap-2">
            <Plus className="h-4 w-4 text-cyan-400" /> Create Alert
          </h2>

          <div className="space-y-3">
            <div>
              <label className="text-xs text-muted-foreground font-medium uppercase tracking-wide">Email</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                className="mt-1.5 w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 text-sm text-foreground placeholder:text-muted-foreground/50 outline-none focus:border-cyan-500/50 transition-colors"
              />
            </div>
            <div>
              <label className="text-xs text-muted-foreground font-medium uppercase tracking-wide">Product ID</label>
              <input
                type="text"
                required
                value={productId}
                onChange={(e) => setProductId(e.target.value)}
                placeholder="Paste product ID from search results"
                className="mt-1.5 w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 text-sm text-foreground placeholder:text-muted-foreground/50 outline-none focus:border-cyan-500/50 transition-colors"
              />
            </div>
            <div>
              <label className="text-xs text-muted-foreground font-medium uppercase tracking-wide">Target Price (USD)</label>
              <input
                type="number"
                required
                min="0"
                step="0.01"
                value={targetPrice}
                onChange={(e) => setTargetPrice(e.target.value)}
                placeholder="999.99"
                className="mt-1.5 w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 text-sm text-foreground placeholder:text-muted-foreground/50 outline-none focus:border-cyan-500/50 transition-colors"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full py-3 rounded-xl font-medium text-sm bg-gradient-to-r from-cyan-500 to-blue-600 text-white hover:from-cyan-400 hover:to-blue-500 transition-all disabled:opacity-50"
          >
            {submitting ? "Creating..." : "Create Price Alert"}
          </button>
        </motion.form>

        <div className="rounded-2xl glass p-6 text-center text-sm text-muted-foreground">
          <Bell className="h-12 w-12 mx-auto mb-3 text-muted-foreground/30" />
          <p>Alerts are checked hourly. You'll receive an email when the price drops.</p>
        </div>
      </main>
    </div>
  );
}
