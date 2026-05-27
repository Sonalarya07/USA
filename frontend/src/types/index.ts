export type Store = "amazon" | "walmart" | "bestbuy" | "target" | "ebay" | "costco" | "newegg" | "macys"
  | "flipkart" | "croma" | "reliance_digital" | "cashify" | "vijay_sales"
  | "meesho" | "myntra" | "snapdeal" | "tatacliq" | "jiomart" | "other";

export interface Product {
  id: string;
  title: string;
  store: Store;
  url: string;
  price: number | null;
  original_price: number | null;
  discount_percent: number | null;
  image_url: string | null;
  image_urls: string[];
  rating: number | null;
  review_count: number | null;
  seller_name: string | null;
  seller_rating: number | null;
  availability: string | null;
  delivery_date: string | null;
  free_shipping: boolean;
  warranty: string | null;
  return_policy: string | null;
  specifications: Record<string, string>;
  brand: string | null;
  model: string | null;
  scraped_at: string | null;
  normalized_group_id: string | null;
  currency: string;
  website_rating?: WebsiteRating | null;
}

export interface AIRecommendation {
  best_overall: Product | null;
  cheapest: Product | null;
  best_value: Product | null;
  fastest_delivery: Product | null;
  explanation: string;
  confidence: number;
}

export interface SearchResponse {
  query: string;
  total: number;
  products: Product[];
  ai_recommendation: AIRecommendation | null;
  search_id: string | null;
}

export interface SearchRequest {
  query: string;
  stores?: Store[];
  max_price?: number;
  min_rating?: number;
  page?: number;
  limit?: number;
}

export interface ReviewSummary {
  product_id: string;
  pros: string[];
  cons: string[];
  summary: string;
  sentiment_score: number;
  fake_review_warning: boolean;
  total_analyzed: number;
}

export interface PriceHistoryPoint {
  price: number;
  recorded_at: string;
}

export interface ProductDetail extends Product {
  price_history: PriceHistoryPoint[];
  review_summary: ReviewSummary | null;
  similar_products: Product[];
}

export interface SearchSuggestion {
  query: string;
  count: number;
}

export type SortOption = "relevance" | "price_asc" | "price_desc" | "rating" | "reviews" | "trust_score";

export interface WebsiteRating {
  domain: string;
  website_name: string;
  rating: number;
  trust_level: string;
  logo_url: string | null;
  category: string | null;
}
