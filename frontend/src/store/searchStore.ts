import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { Product, SearchResponse, SortOption } from "@/types";

interface SearchState {
  query: string;
  results: SearchResponse | null;
  isLoading: boolean;
  error: string | null;
  sortBy: SortOption;
  selectedStores: string[];
  savedProducts: Product[];
  searchHistory: string[];
  streamingInsight: string;
  isStreaming: boolean;

  setQuery: (q: string) => void;
  setResults: (r: SearchResponse | null) => void;
  setLoading: (v: boolean) => void;
  setError: (e: string | null) => void;
  setSortBy: (s: SortOption) => void;
  toggleStore: (s: string) => void;
  saveProduct: (p: Product) => void;
  removeProduct: (id: string) => void;
  addToHistory: (q: string) => void;
  clearHistory: () => void;
  appendStreamToken: (t: string) => void;
  resetStream: () => void;
  setStreaming: (v: boolean) => void;
}

export const useSearchStore = create<SearchState>()(
  persist(
    (set, get) => ({
      query: "",
      results: null,
      isLoading: false,
      error: null,
      sortBy: "relevance",
      selectedStores: [],
      savedProducts: [],
      searchHistory: [],
      streamingInsight: "",
      isStreaming: false,

      setQuery: (q) => set({ query: q }),
      setResults: (r) => set({ results: r }),
      setLoading: (v) => set({ isLoading: v }),
      setError: (e) => set({ error: e }),
      setSortBy: (s) => set({ sortBy: s }),
      toggleStore: (s) => {
        const cur = get().selectedStores;
        set({ selectedStores: cur.includes(s) ? cur.filter((x) => x !== s) : [...cur, s] });
      },
      saveProduct: (p) => {
        const existing = get().savedProducts;
        if (!existing.find((x) => x.id === p.id)) {
          set({ savedProducts: [...existing, p] });
        }
      },
      removeProduct: (id) => set({ savedProducts: get().savedProducts.filter((p) => p.id !== id) }),
      addToHistory: (q) => {
        const h = get().searchHistory;
        const updated = [q, ...h.filter((x) => x !== q)].slice(0, 20);
        set({ searchHistory: updated });
      },
      clearHistory: () => set({ searchHistory: [] }),
      appendStreamToken: (t) => set({ streamingInsight: get().streamingInsight + t }),
      resetStream: () => set({ streamingInsight: "" }),
      setStreaming: (v) => set({ isStreaming: v }),
    }),
    {
      name: "usa-search-storage",
      partialize: (s) => ({
        savedProducts: s.savedProducts,
        searchHistory: s.searchHistory,
      }),
    }
  )
);
