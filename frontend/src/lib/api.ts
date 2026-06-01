import axios from "axios";
import type { SearchRequest, SearchResponse, Product, ProductDetail, SearchSuggestion } from "@/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

const api = axios.create({
  baseURL: API_URL,
  timeout: 180000, // 3 min — scraping multiple sites takes time
  headers: { "Content-Type": "application/json" },
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const msg = err.response?.data?.detail || err.message || "Request failed";
    return Promise.reject(new Error(msg));
  }
);

export const searchProducts = async (req: SearchRequest): Promise<SearchResponse> => {
  const { data } = await api.post<SearchResponse>("/search", req);
  return data;
};

export const getSearchSuggestions = async (q: string): Promise<SearchSuggestion[]> => {
  if (q.length < 2) return [];
  const { data } = await api.get<SearchSuggestion[]>(`/search/suggestions?q=${encodeURIComponent(q)}`);
  return data;
};

export const getProduct = async (id: string): Promise<ProductDetail> => {
  const { data } = await api.get<ProductDetail>(`/products/${id}`);
  return data;
};

export const createPriceAlert = async (productId: string, email: string, targetPrice: number) => {
  const { data } = await api.post(`/products/${productId}/alerts`, {
    product_id: productId,
    user_email: email,
    target_price: targetPrice,
  });
  return data;
};

export const streamSearchInsights = (query: string, onToken: (token: string) => void, onDone: () => void) => {
  const url = `${API_URL}/search/stream?query=${encodeURIComponent(query)}`;
  const es = new EventSource(url);
  es.onmessage = (e) => {
    const data = JSON.parse(e.data);
    if (data.done) {
      onDone();
      es.close();
    } else if (data.token) {
      onToken(data.token);
    }
  };
  es.onerror = () => {
    onDone();
    es.close();
  };
  return () => es.close();
};

// ---- Product Intelligence API ----

export interface IntelligenceAnalysisResponse {
  query: string;
  grouped_results: {
    query: string;
    exact_matches: ProductGroup[];
    different_variants: ProductGroup[];
    similar_products: ProductGroup[];
    ungrouped: Product[];
  };
  smart_comparison: SmartComparison | null;
  mismatch_warnings: MismatchWarning[];
  recommendations: { product: Product; similarity_score: number; match_reason: string }[];
  total_products_analyzed: number;
}

import type {
  ProductGroup, SmartComparison, MismatchWarning, ProductSpecifications,
  MatchResult
} from "@/types";

export const extractProductSpecs = async (title: string, description?: string, category?: string): Promise<ProductSpecifications> => {
  const { data } = await api.post<ProductSpecifications>("/product-intelligence/extract", {
    title, description, category,
  });
  return data;
};

export const normalizeProduct = async (title: string, brand?: string, model?: string, category?: string) => {
  const { data } = await api.post("/product-intelligence/normalize", {
    title, brand, model, category,
  });
  return data;
};

export const matchProducts = async (
  titleA: string, specsA: ProductSpecifications,
  titleB: string, specsB: ProductSpecifications
): Promise<MatchResult> => {
  const { data } = await api.post<MatchResult>("/product-intelligence/match", {
    title_a: titleA, specs_a: specsA,
    title_b: titleB, specs_b: specsB,
  });
  return data;
};

export const analyzeProducts = async (query: string, products: Product[]): Promise<IntelligenceAnalysisResponse> => {
  const { data } = await api.post<IntelligenceAnalysisResponse>("/product-intelligence/analyze", {
    query,
    products,
  });
  return data;
};

export const getSimilarProducts = async (
  productTitle: string,
  specifications: ProductSpecifications,
  allProducts: Product[]
) => {
  const { data } = await api.post("/product-intelligence/similar", {
    product_title: productTitle,
    specifications,
    all_products: allProducts,
  });
  return data.recommendations as { product: Product; similarity_score: number; match_reason: string }[];
};

export const compareProducts = async (products: Product[]): Promise<SmartComparison> => {
  const { data } = await api.post<SmartComparison>("/product-intelligence/compare", products);
  return data;
};

export default api;
