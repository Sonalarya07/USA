import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";
import type { Store } from "@/types";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatPrice(price: number | null, currency?: string): string {
  if (price === null) return "N/A";
  const cur = (currency || "INR").toUpperCase();
  if (cur === "INR") {
    return new Intl.NumberFormat("en-IN", {
      style: "currency", currency: "INR", maximumFractionDigits: 0,
    }).format(price);
  }
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(price);
}

export function formatRating(rating: number | null): string {
  if (rating === null) return "N/A";
  return rating.toFixed(1);
}

export function formatReviewCount(count: number | null): string {
  if (count === null) return "0";
  if (count >= 1000) return `${(count / 1000).toFixed(1)}k`;
  return count.toString();
}

export const STORE_COLORS: Record<Store, string> = {
  // USA
  amazon: "#FF9900",
  walmart: "#0071CE",
  bestbuy: "#003087",
  target: "#CC0000",
  ebay: "#86B817",
  costco: "#005DAA",
  newegg: "#F37600",
  macys: "#E31837",
  // India
  flipkart: "#2874F0",
  croma: "#9D2553",
  reliance_digital: "#0066CC",
  cashify: "#00BCD4",
  vijay_sales: "#E31837",
  meesho: "#F43397",
  myntra: "#FF3F6C",
  snapdeal: "#E40046",
  tatacliq: "#5A0032",
  jiomart: "#0A6ED1",
  other: "#6B7280",
};

export const STORE_LABELS: Record<Store, string> = {
  // USA
  amazon: "Amazon",
  walmart: "Walmart",
  bestbuy: "Best Buy",
  target: "Target",
  ebay: "eBay",
  costco: "Costco",
  newegg: "Newegg",
  macys: "Macy's",
  // India
  flipkart: "Flipkart",
  croma: "Croma",
  reliance_digital: "Reliance Digital",
  cashify: "Cashify",
  vijay_sales: "Vijay Sales",
  meesho: "Meesho",
  myntra: "Myntra",
  snapdeal: "Snapdeal",
  tatacliq: "Tata CLiQ",
  jiomart: "JioMart",
  other: "Online Store",
};

export function getStoreColor(store: Store): string {
  return STORE_COLORS[store] || "#888";
}

export function getStoreName(store: Store, url: string): string {
  if (store !== "other") return STORE_LABELS[store];
  try {
    const hostname = new URL(url).hostname.replace(/^www\./, "");
    // "robu.in" → "Robu", "fabtolab.com" → "Fabtolab"
    const name = hostname.split(".")[0];
    return name.charAt(0).toUpperCase() + name.slice(1);
  } catch {
    return "Online Store";
  }
}

export function truncate(str: string, n: number): string {
  return str.length > n ? str.slice(0, n) + "…" : str;
}

export function getTrustLevelColor(level: string): string {
  switch (level) {
    case "High": return "#22c55e";
    case "Medium": return "#eab308";
    case "Low": return "#ef4444";
    default: return "#6b7280";
  }
}

export function getTrustLevelLabel(level: string): string {
  switch (level) {
    case "High": return "Trusted";
    case "Medium": return "Caution";
    case "Low": return "Unreliable";
    default: return "Unknown";
  }
}

export function getDomainFromUrl(url: string): string {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return "";
  }
}
