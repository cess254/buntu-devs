import { cx } from "@/lib/utils";

export function Table({ className = "", children }) {
  return (
    <div className={cx("ui-table-wrap", className)}>
      <table className="ui-table">{children}</table>
    </div>
  );
}
