"use client";

import { Cpu, HardDrive, Palette, MemoryStick as Memory, Smartphone, Package, Tag } from "lucide-react";
import type { ProductSpecifications } from "@/types";

interface SpecBadgesProps {
  specs: ProductSpecifications | null;
  title?: string;
}

const SPEC_ICONS: Record<string, React.ReactNode> = {
  brand: <Smartphone className="h-3 w-3" />,
  model: <Tag className="h-3 w-3" />,
  storage: <HardDrive className="h-3 w-3" />,
  ram: <Memory className="h-3 w-3" />,
  processor: <Cpu className="h-3 w-3" />,
  color: <Palette className="h-3 w-3" />,
  condition: <Package className="h-3 w-3" />,
};

export function SpecBadges({ specs, title }: SpecBadgesProps) {
  if (!specs) return null;

  const badges: { label: string; value: string; key: string }[] = [];

  if (specs.brand) badges.push({ label: "Brand", value: specs.brand, key: "brand" });
  if (specs.model) badges.push({ label: "Model", value: specs.model, key: "model" });
  if (specs.storage) badges.push({ label: "Storage", value: specs.storage, key: "storage" });
  if (specs.ram) badges.push({ label: "RAM", value: specs.ram, key: "ram" });
  if (specs.processor) badges.push({ label: "CPU", value: specs.processor, key: "processor" });
  if (specs.color) badges.push({ label: "Color", value: specs.color, key: "color" });

  const conditionBadge = specs.condition && specs.condition !== "New"
    ? { label: "Condition", value: specs.condition, key: "condition" }
    : null;
  if (conditionBadge) badges.push(conditionBadge);

  if (specs.variant && specs.variant !== "Standard" && !badges.find(b => b.key === "variant")) {
    badges.push({ label: "Variant", value: specs.variant, key: "variant" });
  }

  if (badges.length === 0 && title) {
    return <span className="text-xs text-muted-foreground italic">Processing specs...</span>;
  }

  if (badges.length === 0) return null;

  return (
    <div className="flex flex-wrap gap-1.5">
      {badges.map((badge) => (
        <span
          key={badge.key}
          className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-white/5 text-xs text-muted-foreground border border-white/5"
          title={`${badge.label}: ${badge.value}`}
        >
          {SPEC_ICONS[badge.key] || null}
          {badge.value}
        </span>
      ))}
    </div>
  );
}
