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

export default api;
