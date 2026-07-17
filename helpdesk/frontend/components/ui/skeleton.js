import { cx } from "@/lib/utils";

export function Skeleton({ className = "", ...props }) {
  return <span className={cx("ui-skeleton", className)} {...props} />;
}
