import { cx } from "@/lib/utils";

export function Tabs({ tabs, activeKey, onChange }) {
  return (
    <div className="ui-tabs" role="tablist" aria-label="Workspace tabs">
      {tabs.map((tab) => (
        <button
          className={cx("ui-tabs__item", activeKey === tab.key && "is-active")}
          key={tab.key}
          onClick={() => onChange(tab.key)}
          role="tab"
          type="button"
        >
          {tab.label}
        </button>
      ))}
    </div>
  );
}
