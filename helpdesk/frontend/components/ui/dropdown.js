import { cx } from "@/lib/utils";

export function Dropdown({ label, className = "", options, value, onChange, ...props }) {
  return (
    <label className={cx("ui-field", className)}>
      {label ? <span className="ui-field__label">{label}</span> : null}
      <select className="ui-select" value={value} onChange={onChange} {...props}>
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  );
}
