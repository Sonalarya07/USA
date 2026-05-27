"use client";

import Image from "next/image";
import Link from "next/link";
import { Star, ExternalLink, Heart, Truck, ShieldCheck, Tag, Zap, Shield } from "lucide-react";
import { motion } from "framer-motion";
import { cn, formatPrice, formatRating, formatReviewCount, getStoreName, getStoreColor, getTrustLevelColor, getTrustLevelLabel } from "@/lib/utils";
import type { Product } from "@/types";
import { useSearchStore } from "@/store/searchStore";
import toast from "react-hot-toast";

interface ProductCardProps {
  product: Product;
  rank?: number;
  isBestPick?: boolean;
  isCheapest?: boolean;
  isBestValue?: boolean;
}

export function ProductCard({ product, rank, isBestPick, isCheapest, isBestValue }: ProductCardProps) {
  const { saveProduct, removeProduct, savedProducts } = useSearchStore();
  const isSaved = savedProducts.some((p) => p.id === product.id);
  const storeColor = getStoreColor(product.store);

  const handleSave = (e: React.MouseEvent) => {
    e.preventDefault();
    if (isSaved) {
      removeProduct(product.id);
      toast.success("Removed from saved");
    } else {
      saveProduct(product);
      toast.success("Saved!");
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -3 }}
      transition={{ duration: 0.2 }}
      className={cn(
        "relative rounded-2xl glass overflow-hidden group cursor-pointer transition-all duration-300",
        "hover:shadow-xl hover:shadow-black/40",
        isBestPick && "ring-1 ring-cyan-500/50 shadow-lg shadow-cyan-500/10",
      )}
    >
      {(isBestPick || isCheapest || isBestValue) && (
        <div className="absolute top-0 left-0 right-0 h-0.5 bg-gradient-to-r from-transparent via-cyan-500 to-transparent" />
      )}

      <div className="p-4">
        <div className="flex gap-3">
          {/* Product Image */}
          <div className="shrink-0 w-20 h-20 rounded-xl bg-white/5 overflow-hidden relative">
            {product.image_url ? (
              <Image
                src={product.image_url}
                alt={product.title}
                fill
                className="object-contain p-1"
                unoptimized
              />
            ) : (
              <div className="w-full h-full flex items-center justify-center text-muted-foreground text-xs">
                No image
              </div>
            )}
          </div>

          {/* Info */}
          <div className="flex-1 min-w-0">
            <div className="flex items-start justify-between gap-2">
              <div className="flex items-center gap-1.5 flex-wrap">
                <div
                  className="text-xs font-semibold px-2 py-0.5 rounded-full"
                  style={{ backgroundColor: `${storeColor}20`, color: storeColor }}
                >
                  {getStoreName(product.store, product.url)}
                </div>
                {product.website_rating && (
                  <div
                    className="flex items-center gap-1 px-1.5 py-0.5 rounded-full text-xs font-medium"
                    style={{
                      backgroundColor: `${getTrustLevelColor(product.website_rating.trust_level)}15`,
                      color: getTrustLevelColor(product.website_rating.trust_level),
                    }}
                    title={`${product.website_rating.website_name} — ${product.website_rating.rating.toFixed(1)} ⭐`}
                  >
                    <Shield className="h-3 w-3" />
                    <span>{getTrustLevelLabel(product.website_rating.trust_level)}</span>
                    <span className="opacity-70">{product.website_rating.rating.toFixed(1)}</span>
                  </div>
                )}
              </div>
              <button
                onClick={handleSave}
                className={cn("transition-colors p-1 rounded-lg hover:bg-white/5", isSaved ? "text-red-400" : "text-muted-foreground")}
              >
                <Heart className={cn("h-4 w-4", isSaved && "fill-current")} />
              </button>
            </div>

            <h3 className="mt-1.5 text-sm font-medium text-foreground line-clamp-2 leading-snug">
              {product.title}
            </h3>

            <div className="mt-1.5 flex items-center gap-2">
              {product.rating && (
                <div className="flex items-center gap-1">
                  <Star className="h-3.5 w-3.5 fill-yellow-400 text-yellow-400" />
                  <span className="text-xs text-yellow-400 font-medium">{formatRating(product.rating)}</span>
                  <span className="text-xs text-muted-foreground">({formatReviewCount(product.review_count)})</span>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Price Row */}
        <div className="mt-3 flex items-end justify-between">
          <div>
            <div className="flex items-baseline gap-2">
              <span className="text-xl font-bold text-foreground">{formatPrice(product.price, product.currency)}</span>
              {product.original_price && product.original_price > (product.price || 0) && (
                <span className="text-sm text-muted-foreground line-through">{formatPrice(product.original_price, product.currency)}</span>
              )}
            </div>
            {product.discount_percent && product.discount_percent > 0 && (
              <div className="flex items-center gap-1 mt-0.5">
                <Tag className="h-3 w-3 text-green-400" />
                <span className="text-xs text-green-400 font-medium">{product.discount_percent.toFixed(0)}% off</span>
              </div>
            )}
          </div>

          <a
            href={product.url}
            target="_blank"
            rel="noopener noreferrer"
            onClick={(e) => e.stopPropagation()}
            className={cn(
              "flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium transition-all",
              "bg-gradient-to-r from-cyan-500/20 to-blue-500/20 text-cyan-400",
              "hover:from-cyan-500/30 hover:to-blue-500/30 border border-cyan-500/20 hover:border-cyan-500/40"
            )}
          >
            View Deal <ExternalLink className="h-3 w-3" />
          </a>
        </div>

        {/* Badges */}
        <div className="mt-2.5 flex flex-wrap gap-1.5">
          {product.free_shipping && (
            <span className="flex items-center gap-1 px-2 py-0.5 rounded-full bg-green-500/10 text-green-400 text-xs">
              <Truck className="h-3 w-3" /> Free Shipping
            </span>
          )}
          {product.delivery_date && (
            <span className="text-xs text-muted-foreground">{product.delivery_date}</span>
          )}
          {isBestPick && (
            <span className="flex items-center gap-1 px-2 py-0.5 rounded-full bg-cyan-500/10 text-cyan-400 text-xs font-medium">
              <Zap className="h-3 w-3" /> Best Pick
            </span>
          )}
          {isCheapest && (
            <span className="flex items-center gap-1 px-2 py-0.5 rounded-full bg-green-500/10 text-green-400 text-xs font-medium">
              <Tag className="h-3 w-3" /> Cheapest
            </span>
          )}
          {isBestValue && (
            <span className="flex items-center gap-1 px-2 py-0.5 rounded-full bg-purple-500/10 text-purple-400 text-xs font-medium">
              <ShieldCheck className="h-3 w-3" /> Best Value
            </span>
          )}
        </div>
      </div>
    </motion.div>
  );
}
