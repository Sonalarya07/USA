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

// ---- Product Intelligence Types ----

export interface ProductSpecifications {
  brand: string | null;
  model: string | null;
  storage: string | null;
  ram: string | null;
  processor: string | null;
  color: string | null;
  condition: string;
  variant: string | null;
  category: string;
  size: string | null;
  gender: string | null;
  material: string | null;
  capacity: string | null;
  power: string | null;
  raw_title: string;
  confidence: number;
}

export interface MatchResult {
  same_product: boolean;
  confidence: number;
  reason: string | null;
  matching_fields: string[];
  differing_fields: string[];
}

export type GroupType = "exact_match" | "similar_product" | "different_variant";

export interface ProductGroup {
  group_id: string;
  group_type: GroupType;
  label: string;
  products: Product[];
  count: number;
  min_price: number | null;
  max_price: number | null;
}

export interface GroupedSearchResult {
  query: string;
  exact_matches: ProductGroup[];
  different_variants: ProductGroup[];
  similar_products: ProductGroup[];
  ungrouped: Product[];
}

export interface ComparisonEntry {
  website: string;
  price: number | null;
  original_price: number | null;
  discount_percent: number | null;
  rating: number | null;
  website_rating: number | null;
  trust_level: string;
  availability: string | null;
  delivery_date: string | null;
  free_shipping: boolean;
  url: string;
  product_id: string;
}

export interface SmartComparison {
  product_title: string;
  specifications: ProductSpecifications;
  entries: ComparisonEntry[];
  best_price_website: string | null;
  best_price: number | null;
  savings: number | null;
  price_range: string | null;
}

export interface MismatchWarning {
  has_mismatch: boolean;
  user_query: string;
  result_title: string;
  reason: string;
  mismatch_type: string;
  user_value: string | null;
  result_value: string | null;
}

export interface SimilarProductRecommendation {
  product: Product;
  similarity_score: number;
  match_reason: string;
}

export interface IntelligenceAnalysis {
  query: string;
  grouped_results?: GroupedSearchResult;
  smart_comparison?: SmartComparison | null;
  mismatch_warnings: MismatchWarning[];
  recommendations: SimilarProductRecommendation[];
  total_products_analyzed: number;
}

export interface ExtractionRequest {
  title: string;
  description?: string;
  category?: string;
}

export interface NormalizationRequest {
  title: string;
  brand?: string;
  model?: string;
  category?: string;
}

export interface IntelligenceAnalysisRequest {
  query: string;
  products: Product[];
}

// Extend SearchResponse to include intelligence
export interface SearchResponseWithIntelligence extends SearchResponse {
  intelligence_analysis?: IntelligenceAnalysis | null;
}
