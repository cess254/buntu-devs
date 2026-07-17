import { cx, toTitleCase } from "@/lib/utils";

export function Badge({ tone = "neutral", children, className = "" }) {
  return <span className={cx("ui-badge", `ui-badge--${tone}`, className)}>{children}</span>;
}

export function PriorityBadge({ value }) {
  const tone = value === "urgent" ? "danger" : value === "high" ? "warning" : value === "medium" ? "info" : "neutral";
  return <Badge tone={tone}>{toTitleCase(value)}</Badge>;
}

export function StatusBadge({ value }) {
  const tone = value === "resolved" ? "success" : value === "pending" ? "warning" : value === "open" ? "info" : "neutral";
  return <Badge tone={tone}>{toTitleCase(value)}</Badge>;
}
