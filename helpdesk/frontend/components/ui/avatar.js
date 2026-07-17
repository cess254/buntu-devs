import { cx } from "@/lib/utils";

function initials(name = "") {
  return name
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join("");
}

export function Avatar({ name, size = "md", className = "" }) {
  return <span className={cx("ui-avatar", `ui-avatar--${size}`, className)}>{initials(name) || "U"}</span>;
}
