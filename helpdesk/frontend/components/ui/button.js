import { cx } from "@/lib/utils";

export function Button({ as: Comp = "button", className = "", variant = "primary", size = "md", icon = null, children, ...props }) {
  return (
    <Comp className={cx("ui-btn", `ui-btn--${variant}`, `ui-btn--${size}`, className)} {...props}>
      {icon ? <span className="ui-btn__icon">{icon}</span> : null}
      <span>{children}</span>
    </Comp>
  );
}
