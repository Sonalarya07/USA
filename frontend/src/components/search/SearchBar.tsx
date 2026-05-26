"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { Search, Mic, Sparkles, X, Clock, TrendingUp } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useSearchStore } from "@/store/searchStore";
import { getSearchSuggestions } from "@/lib/api";
import type { SearchSuggestion } from "@/types";
import { cn } from "@/lib/utils";

const EXAMPLE_QUERIES = [
  "iPhone 15 Pro 256GB",
  "Best gaming laptop under $1200",
  "Nike Air Max running shoes",
  "4K OLED TV 65 inch",
  "Protein powder chocolate flavor",
  "Sony WH-1000XM5 headphones",
];

interface SearchBarProps {
  onSearch: (query: string) => void;
  disabled?: boolean;
}

export function SearchBar({ onSearch, disabled }: SearchBarProps) {
  const { query, setQuery, searchHistory } = useSearchStore();
  const [focused, setFocused] = useState(false);
  const [suggestions, setSuggestions] = useState<SearchSuggestion[]>([]);
  const [placeholder, setPlaceholder] = useState(EXAMPLE_QUERIES[0]);
  const inputRef = useRef<HTMLInputElement>(null);
  const debounceRef = useRef<ReturnType<typeof setTimeout>>();

  useEffect(() => {
    const interval = setInterval(() => {
      setPlaceholder((p) => {
        const idx = EXAMPLE_QUERIES.indexOf(p);
        return EXAMPLE_QUERIES[(idx + 1) % EXAMPLE_QUERIES.length];
      });
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  const fetchSuggestions = useCallback(async (q: string) => {
    if (q.length < 2) { setSuggestions([]); return; }
    try {
      const data = await getSearchSuggestions(q);
      setSuggestions(data.slice(0, 6));
    } catch {
      setSuggestions([]);
    }
  }, []);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const val = e.target.value;
    setQuery(val);
    clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => fetchSuggestions(val), 300);
  };

  const handleSubmit = (q?: string) => {
    const finalQuery = q || query;
    if (!finalQuery.trim()) return;
    setQuery(finalQuery);
    setFocused(false);
    setSuggestions([]);
    onSearch(finalQuery.trim());
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") handleSubmit();
    if (e.key === "Escape") { setFocused(false); setSuggestions([]); }
  };

  const showDropdown = focused && (suggestions.length > 0 || searchHistory.length > 0) && !disabled;

  return (
    <div className="relative w-full max-w-3xl mx-auto">
      <motion.div
        className={cn(
          "relative flex items-center gap-3 px-5 py-4 rounded-2xl glass transition-all duration-300",
          focused ? "neon-border-blue shadow-lg shadow-cyan-500/10" : "border border-white/10"
        )}
        animate={{ scale: focused ? 1.01 : 1 }}
      >
        <Search className={cn("h-5 w-5 shrink-0 transition-colors", focused ? "text-cyan-400" : "text-muted-foreground")} />

        <input
          ref={inputRef}
          value={query}
          onChange={handleChange}
          onFocus={() => setFocused(true)}
          onBlur={() => setTimeout(() => setFocused(false), 200)}
          onKeyDown={handleKeyDown}
          disabled={disabled}
          placeholder={`Try: "${placeholder}"`}
          className="flex-1 bg-transparent text-foreground placeholder:text-muted-foreground/60 outline-none text-base"
        />

        <div className="flex items-center gap-2">
          {query && (
            <button onClick={() => setQuery("")} className="text-muted-foreground hover:text-foreground transition-colors">
              <X className="h-4 w-4" />
            </button>
          )}
          <button
            onClick={() => handleSubmit()}
            disabled={disabled || !query.trim()}
            className={cn(
              "flex items-center gap-2 px-4 py-2 rounded-xl font-medium text-sm transition-all",
              "bg-gradient-to-r from-cyan-500 to-blue-600 text-white",
              "hover:from-cyan-400 hover:to-blue-500 hover:shadow-lg hover:shadow-cyan-500/25",
              "disabled:opacity-50 disabled:cursor-not-allowed"
            )}
          >
            <Sparkles className="h-4 w-4" />
            Search
          </button>
        </div>
      </motion.div>

      <AnimatePresence>
        {showDropdown && (
          <motion.div
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            className="absolute top-full left-0 right-0 mt-2 rounded-xl glass-strong shadow-2xl shadow-black/50 z-50 overflow-hidden"
          >
            {suggestions.length > 0 && (
              <div className="p-2">
                <p className="px-3 py-1.5 text-xs text-muted-foreground font-medium uppercase tracking-wider flex items-center gap-1.5">
                  <TrendingUp className="h-3 w-3" /> Suggestions
                </p>
                {suggestions.map((s) => (
                  <button
                    key={s.query}
                    onMouseDown={() => handleSubmit(s.query)}
                    className="w-full text-left px-3 py-2.5 rounded-lg hover:bg-white/5 text-sm text-foreground transition-colors flex items-center justify-between"
                  >
                    <span>{s.query}</span>
                    <span className="text-xs text-muted-foreground">{s.count} searches</span>
                  </button>
                ))}
              </div>
            )}
            {searchHistory.length > 0 && (
              <div className="p-2 border-t border-white/5">
                <p className="px-3 py-1.5 text-xs text-muted-foreground font-medium uppercase tracking-wider flex items-center gap-1.5">
                  <Clock className="h-3 w-3" /> Recent
                </p>
                {searchHistory.slice(0, 4).map((h) => (
                  <button
                    key={h}
                    onMouseDown={() => handleSubmit(h)}
                    className="w-full text-left px-3 py-2.5 rounded-lg hover:bg-white/5 text-sm text-muted-foreground hover:text-foreground transition-colors"
                  >
                    {h}
                  </button>
                ))}
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
