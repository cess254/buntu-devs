function normalizeSeries(values = []) {
  const max = Math.max(...values, 1);
  return values.map((value) => Math.round((value / max) * 100));
}

function toPath(values = []) {
  if (!values.length) {
    return "";
  }

  const points = normalizeSeries(values);
  const step = 100 / Math.max(values.length - 1, 1);
  return points
    .map((value, index) => {
      const x = Number((index * step).toFixed(2));
      const y = Number((100 - value).toFixed(2));
      return `${index === 0 ? "M" : "L"} ${x} ${y}`;
    })
    .join(" ");
}

export function LineChart({ labels = [], first = [], second = [], firstLabel = "Series A", secondLabel = "Series B" }) {
  return (
    <div className="ui-line-chart">
      <svg viewBox="0 0 100 100" role="img" aria-label={`${firstLabel} and ${secondLabel} trend`}>
        <path className="ui-line-chart__line ui-line-chart__line--a" d={toPath(first)} />
        <path className="ui-line-chart__line ui-line-chart__line--b" d={toPath(second)} />
      </svg>
      <div className="ui-line-chart__legend">
        <span><i className="dot dot-a" /> {firstLabel}</span>
        <span><i className="dot dot-b" /> {secondLabel}</span>
      </div>
      <div className="ui-line-chart__axis" style={{ gridTemplateColumns: `repeat(${labels.length || 1}, minmax(0, 1fr))` }}>
        {labels.map((label) => (
          <span key={label}>{label}</span>
        ))}
      </div>
    </div>
  );
}

export function BarChart({ data = [] }) {
  const max = Math.max(...data.map((item) => item.value), 1);

  return (
    <div className="ui-bar-chart">
      {data.map((item) => {
        const pct = (item.value / max) * 100;
        return (
          <div className="ui-bar-chart__row" key={item.label}>
            <span>{item.label}</span>
            <div className="ui-bar-chart__track">
              <div className="ui-bar-chart__fill" style={{ width: `${pct}%` }} />
            </div>
            <strong>{item.value}</strong>
          </div>
        );
      })}
    </div>
  );
}

export function PieChart({ data = [] }) {
  const total = data.reduce((sum, item) => sum + item.value, 0);
  let accumulated = 0;
  const segments = data
    .map((item) => {
      const start = accumulated;
      const slice = total ? (item.value / total) * 360 : 0;
      accumulated += slice;
      return `${item.color} ${start}deg ${accumulated}deg`;
    })
    .join(", ");

  return (
    <div className="ui-pie-chart-wrap">
      <div className="ui-pie-chart" style={{ background: `conic-gradient(${segments})` }} />
      <div className="ui-pie-chart__legend">
        {data.map((item) => (
          <span key={item.label}>
            <i style={{ background: item.color }} />
            {item.label} ({item.value}%)
          </span>
        ))}
      </div>
    </div>
  );
}
