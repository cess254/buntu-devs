import { cx } from "@/lib/utils";

export function Tag({ children, className = "" }) {
  return <span className={cx("ui-tag", className)}>{children}</span>;
}
