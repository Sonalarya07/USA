"use client";

import { AlertTriangle, X, ChevronDown, ChevronUp } from "lucide-react";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import type { MismatchWarning as MismatchWarningType } from "@/types";

interface MismatchWarningProps {
  warnings: MismatchWarningType[];
}

const MISMATCH_ICONS: Record<string, string> = {
  storage: "💾",
  ram: "🧠",
  color: "🎨",
  condition: "📦",
  variant: "🔀",
  brand: "🏷️",
  model: "📱",
  general: "⚠️",
};

const MISMATCH_COLORS: Record<string, string> = {
  storage: "border-yellow-500/30 bg-yellow-500/5",
  ram: "border-orange-500/30 bg-orange-500/5",
  color: "border-purple-500/30 bg-purple-500/5",
  condition: "border-blue-500/30 bg-blue-500/5",
  variant: "border-cyan-500/30 bg-cyan-500/5",
  brand: "border-red-500/30 bg-red-500/5",
  model: "border-red-500/30 bg-red-500/5",
  general: "border-amber-500/30 bg-amber-500/5",
};

export function MismatchWarning({ warnings }: MismatchWarningProps) {
  const [expanded, setExpanded] = useState(false);

  if (!warnings || warnings.length === 0) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl border border-amber-500/20 bg-amber-500/5 overflow-hidden"
    >
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center gap-3 px-4 py-3 text-left"
      >
        <div className="w-8 h-8 rounded-xl bg-amber-500/15 flex items-center justify-center shrink-0">
          <AlertTriangle className="h-4 w-4 text-amber-400" />
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium text-amber-400">
            {warnings.length} product{warnings.length > 1 ? "s" : ""} may not match your search
          </p>
          <p className="text-xs text-muted-foreground mt-0.5">
            Results include different variants — prices may not be directly comparable
          </p>
        </div>
        {expanded ? (
          <ChevronUp className="h-4 w-4 text-muted-foreground shrink-0" />
        ) : (
          <ChevronDown className="h-4 w-4 text-muted-foreground shrink-0" />
        )}
      </button>

      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="px-4 pb-3 space-y-2"
          >
            {warnings.map((w, i) => (
              <div
                key={i}
                className={`flex items-start gap-2.5 p-2.5 rounded-xl text-sm border ${MISMATCH_COLORS[w.mismatch_type] || MISMATCH_COLORS.general}`}
              >
                <span className="text-base shrink-0 mt-0.5">
                  {MISMATCH_ICONS[w.mismatch_type] || MISMATCH_ICONS.general}
                </span>
                <div className="min-w-0">
                  <p className="text-foreground font-medium text-xs truncate">{w.result_title}</p>
                  <p className="text-muted-foreground text-xs mt-1">{w.reason}</p>
                  {w.user_value && w.result_value && (
                    <div className="flex gap-3 mt-1 text-xs">
                      <span className="text-amber-400">Searched: {w.user_value}</span>
                      <span className="text-muted-foreground">→</span>
                      <span className="text-orange-400">Got: {w.result_value}</span>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
