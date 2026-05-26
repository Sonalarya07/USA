"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Image from "next/image";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  ArrowLeft, ExternalLink, Star, Tag, Truck, ShieldCheck,
  ThumbsUp, ThumbsDown, AlertTriangle, ShoppingCart, Heart
} from "lucide-react";
import { getProduct } from "@/lib/api";
import { formatPrice, formatRating, STORE_LABELS, getStoreColor } from "@/lib/utils";
import type { ProductDetail } from "@/types";
import { useSearchStore } from "@/store/searchStore";
import toast from "react-hot-toast";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

export default function ProductDetailPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const { saveProduct, removeProduct, savedProducts } = useSearchStore();
  const [product, setProduct] = useState<ProductDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const isSaved = savedProducts.some((p) => p.id === id);

  useEffect(() => {
    getProduct(id)
      .then(setProduct)
      .catch(() => toast.error("Product not found"))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-muted-foreground animate-pulse">Loading product...</div>
      </div>
    );
  }

  if (!product) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center gap-4">
        <p className="text-muted-foreground">Product not found</p>
        <Link href="/" className="text-cyan-400 hover:underline">Back to search</Link>
      </div>
    );
  }

  const storeColor = getStoreColor(product.store);
  const priceChartData = product.price_history.slice(0, 30).reverse().map((h) => ({
    date: new Date(h.recorded_at).toLocaleDateString("en-US", { month: "short", day: "numeric" }),
    price: h.price,
  }));

  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-40 px-6 py-4 glass border-b border-white/5">
        <div className="max-w-7xl mx-auto flex items-center gap-4">
          <button onClick={() => router.back()} className="text-muted-foreground hover:text-foreground transition-colors">
            <ArrowLeft className="h-5 w-5" />
          </button>
          <Link href="/" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center">
              <ShoppingCart className="h-4 w-4 text-white" />
            </div>
            <span className="font-bold text-sm tracking-wide text-gradient">USA Universal Search Agent</span>
          </Link>
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 space-y-8">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {/* Left: Image */}
          <div className="rounded-2xl glass overflow-hidden aspect-square relative flex items-center justify-center p-8">
            {product.image_url ? (
              <Image src={product.image_url} alt={product.title} fill className="object-contain p-4" unoptimized />
            ) : (
              <div className="text-muted-foreground text-sm">No image</div>
            )}
          </div>

          {/* Right: Details */}
          <div className="space-y-4">
            <div
              className="inline-block text-xs font-semibold px-3 py-1 rounded-full"
              style={{ backgroundColor: `${storeColor}20`, color: storeColor }}
            >
              {STORE_LABELS[product.store]}
            </div>

            <h1 className="text-xl font-bold text-foreground leading-snug">{product.title}</h1>

            {product.brand && <p className="text-sm text-muted-foreground">Brand: <span className="text-foreground">{product.brand}</span></p>}

            {/* Rating */}
            {product.rating && (
              <div className="flex items-center gap-2">
                <div className="flex">
                  {[1,2,3,4,5].map((n) => (
                    <Star key={n} className={`h-4 w-4 ${n <= Math.round(product.rating!) ? "fill-yellow-400 text-yellow-400" : "text-muted-foreground/30"}`} />
                  ))}
                </div>
                <span className="text-sm text-foreground font-medium">{formatRating(product.rating)}</span>
                <span className="text-sm text-muted-foreground">({product.review_count?.toLocaleString()} reviews)</span>
              </div>
            )}

            {/* Price */}
            <div className="flex items-baseline gap-3">
              <span className="text-3xl font-bold text-foreground">{formatPrice(product.price, product.currency)}</span>
              {product.original_price && (
                <span className="text-lg text-muted-foreground line-through">{formatPrice(product.original_price, product.currency)}</span>
              )}
              {product.discount_percent && (
                <span className="text-sm text-green-400 font-medium">-{product.discount_percent.toFixed(0)}%</span>
              )}
            </div>

            {/* Badges */}
            <div className="flex flex-wrap gap-2">
              {product.free_shipping && (
                <span className="flex items-center gap-1 px-2.5 py-1 rounded-full bg-green-500/10 text-green-400 text-xs border border-green-500/20">
                  <Truck className="h-3.5 w-3.5" /> Free Shipping
                </span>
              )}
              {product.warranty && (
                <span className="flex items-center gap-1 px-2.5 py-1 rounded-full bg-blue-500/10 text-blue-400 text-xs border border-blue-500/20">
                  <ShieldCheck className="h-3.5 w-3.5" /> {product.warranty}
                </span>
              )}
            </div>

            {product.delivery_date && (
              <p className="text-sm text-muted-foreground flex items-center gap-1.5">
                <Truck className="h-4 w-4" /> {product.delivery_date}
              </p>
            )}

            {/* Actions */}
            <div className="flex gap-3 pt-2">
              <a
                href={product.url}
                target="_blank"
                rel="noopener noreferrer"
                className="flex-1 flex items-center justify-center gap-2 py-3 rounded-xl font-medium bg-gradient-to-r from-cyan-500 to-blue-600 text-white hover:from-cyan-400 hover:to-blue-500 transition-all"
              >
                View on {STORE_LABELS[product.store]} <ExternalLink className="h-4 w-4" />
              </a>
              <button
                onClick={() => { isSaved ? removeProduct(product.id) : saveProduct(product); }}
                className={`p-3 rounded-xl border transition-colors ${isSaved ? "border-red-500/30 bg-red-500/10 text-red-400" : "border-white/10 text-muted-foreground hover:text-foreground"}`}
              >
                <Heart className={`h-5 w-5 ${isSaved ? "fill-current" : ""}`} />
              </button>
            </div>
          </div>
        </div>

        {/* Price History Chart */}
        {priceChartData.length > 1 && (
          <div className="rounded-2xl glass p-6 space-y-4">
            <h2 className="font-semibold text-foreground flex items-center gap-2">
              <Tag className="h-4 w-4 text-cyan-400" /> Price History
            </h2>
            <ResponsiveContainer width="100%" height={180}>
              <LineChart data={priceChartData}>
                <XAxis dataKey="date" tick={{ fontSize: 11, fill: "#64748b" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: "#64748b" }} axisLine={false} tickLine={false} tickFormatter={(v) => formatPrice(v, product.store)} />
                <Tooltip
                  contentStyle={{ background: "rgba(15,20,35,0.95)", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 12, fontSize: 12 }}
                  formatter={(v: number) => [formatPrice(v, product.store), "Price"]}
                />
                <Line type="monotone" dataKey="price" stroke="#00d4ff" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}

        {/* Review Summary */}
        {product.review_summary && (
          <div className="rounded-2xl glass p-6 space-y-4">
            <h2 className="font-semibold text-foreground">AI Review Analysis</h2>
            {product.review_summary.fake_review_warning && (
              <div className="flex items-center gap-2 px-3 py-2 rounded-xl bg-orange-500/10 border border-orange-500/20 text-orange-400 text-sm">
                <AlertTriangle className="h-4 w-4 shrink-0" />
                Suspicious review patterns detected — verify reviews independently.
              </div>
            )}
            <p className="text-sm text-muted-foreground">{product.review_summary.summary}</p>
            <div className="grid grid-cols-2 gap-4">
              {product.review_summary.pros.length > 0 && (
                <div>
                  <h3 className="text-sm font-medium text-green-400 flex items-center gap-1.5 mb-2">
                    <ThumbsUp className="h-4 w-4" /> Pros
                  </h3>
                  <ul className="space-y-1">
                    {product.review_summary.pros.map((pro) => (
                      <li key={pro} className="text-sm text-foreground/80 flex items-start gap-1.5">
                        <span className="text-green-400 mt-0.5">·</span> {pro}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              {product.review_summary.cons.length > 0 && (
                <div>
                  <h3 className="text-sm font-medium text-red-400 flex items-center gap-1.5 mb-2">
                    <ThumbsDown className="h-4 w-4" /> Cons
                  </h3>
                  <ul className="space-y-1">
                    {product.review_summary.cons.map((con) => (
                      <li key={con} className="text-sm text-foreground/80 flex items-start gap-1.5">
                        <span className="text-red-400 mt-0.5">·</span> {con}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Specs */}
        {product.specifications && Object.keys(product.specifications).length > 0 && (
          <div className="rounded-2xl glass p-6 space-y-3">
            <h2 className="font-semibold text-foreground">Specifications</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              {Object.entries(product.specifications).map(([k, v]) => (
                <div key={k} className="flex justify-between text-sm py-2 border-b border-white/5">
                  <span className="text-muted-foreground">{k}</span>
                  <span className="text-foreground font-medium">{String(v)}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
