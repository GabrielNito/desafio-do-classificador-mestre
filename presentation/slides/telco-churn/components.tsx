import type { ReactNode } from 'react';

export const whole = (value: number) => value.toLocaleString('pt-BR');
export const decimal = (value: number, digits = 4) => value.toLocaleString('pt-BR', {
  minimumFractionDigits: digits, maximumFractionDigits: digits,
});
export const percent = (value: number) => decimal(100 * value, 2) + '%';
export const signed = (value: number, digits = 2) =>
  (value >= 0 ? '+' : '−') + decimal(Math.abs(value), digits);

export type Tone = 'stay' | 'churn' | 'fp';
export type Stat = [value: string, label: string, detail?: string, tone?: Tone];
export type Rate = { label: string; value: number };

export function Stats({ items }: { items: Stat[] }) {
  return <div className="cm-stats">{items.map(([value, label, detail, tone]) =>
    <article className="cm-stat" key={label}>
      <strong className={tone}>{value}</strong><h2>{label}</h2>
      {detail && <p>{detail}</p>}
    </article>)}</div>;
}

export function Columns({ items }: { items: [string, string][] }) {
  return <div className="cm-columns" style={{ gridTemplateColumns: 'repeat(' + items.length + ', minmax(0, 1fr))' }}>
    {items.map(([title, text]) => <article key={title}><h2>{title}</h2><p>{text}</p></article>)}
  </div>;
}

export function RatePairs({ groups }: { groups: { name: string; items: Rate[] }[] }) {
  return <div className="cm-rate-pairs">{groups.map(({ name, items }) =>
    <article key={name}><h2>{name}</h2>{items.map(({ label, value }) =>
      <div key={label} className="cm-rate">
        <div><span>{label}</span><strong>{percent(value)}</strong></div>
        <div className="cm-rate-track" aria-hidden="true"><span style={{ width: (value / .6 * 100) + '%' }} /></div>
      </div>)}</article>)}</div>;
}

export function DataTable({ label, header, rows, textual = false }: {
  label: string;
  header: string[];
  rows: { cells: ReactNode[]; highlight?: boolean; leaders?: number[] }[];
  textual?: boolean;
}) {
  return <table className={'cm-table' + (textual ? ' textual' : '')} aria-label={label}>
    <thead><tr>{header.map(item => <th scope="col" key={item}>{item}</th>)}</tr></thead>
    <tbody>{rows.map(({ cells, highlight, leaders }, row) => <tr key={row} className={highlight ? 'selected' : undefined}>
      {cells.map((item, index) => index === 0 ? <th key={index} scope="row">{item}</th>
        : <td key={index} className={leaders?.includes(index) ? 'leader' : undefined}>{item}</td>)}
    </tr>)}</tbody>
  </table>;
}

export type Counts = { tn: number; fp: number; fn: number; tp: number };

export function Matrix({ counts, name, small = false, scale = 1552 }: {
  counts: Counts; name: string; small?: boolean; scale?: number;
}) {
  const cell = (symbol: keyof Counts, label: string, tone: Tone) => {
    const value = counts[symbol];
    return <td className={tone} style={{ backgroundColor: 'rgb(var(--cell) / ' + (.13 + value / scale * .34) + ')' }}>
      <b>{whole(value)}</b><span>{label}</span>
    </td>;
  };
  return <table className={'cm-matrix' + (small ? ' small' : '')} aria-label={'Matriz de confusão de ' + name}>
    {small && <caption>{name}</caption>}
    <thead><tr><th scope="col"><span className="cm-axis">{small ? 'Real ↓' : 'Real ↓ / Predita →'}</span></th>
      <th scope="col">{small ? 'Fica' : 'Permanência'}</th><th scope="col">{small ? 'Cancela' : 'Cancelamento'}</th></tr></thead>
    <tbody><tr><th scope="row">{small ? 'Fica' : 'Permanência'}</th>{cell('tn', 'VN', 'stay')}{cell('fp', 'FP', 'fp')}</tr>
    <tr><th scope="row">{small ? 'Cancela' : 'Cancelamento'}</th>{cell('fn', 'FN', 'churn')}{cell('tp', 'VP', 'stay')}</tr></tbody>
  </table>;
}

export function Heatmap({ labels, values }: { labels: string[]; values: number[][] }) {
  return <table className="cm-heat" aria-label="Heatmap de correlações de Pearson no treino">
    <thead><tr><th scope="col">Pearson r</th>{labels.map(label => <th scope="col" key={label}>{label}</th>)}</tr></thead>
    <tbody>{values.map((row, i) => <tr key={labels[i]}><th scope="row">{labels[i]}</th>
      {row.map((value, j) => {
        const rgb = value < 0 ? '23 99 84' : '167 56 38';
        const opacity = .09 + .53 * Math.abs(value);
        return <td key={labels[j]} className={j === 0 ? 'target' : undefined}
          style={{backgroundColor: 'rgb(' + rgb + ' / ' + opacity + ')', color: Math.abs(value) > .76 ? '#102f28' : undefined}}>
          {decimal(value, 2)}
        </td>;
      })}
    </tr>)}</tbody>
  </table>;
}

export function StageChart({ forest, logistic }: { forest: number[]; logistic: number[] }) {
  const stages = ['Treino', 'CV', 'Teste'];
  const x = [170, 580, 990];
  const y = (v: number) => 42 + (.78 - v) / .22 * 346;
  const series = [
    { label: 'Random Forest', values: forest, tone: '#176354', adjust: -16 },
    { label: 'Regressão Logística', values: logistic, tone: '#a73826', adjust: 37 },
  ];
  return <svg className="cm-stage-chart" viewBox="0 0 1110 470" role="img"
      aria-label="F1 da floresta e da logística no treino, na validação cruzada e no teste">
    <text x="13" y="30" className="chart-axis">F1</text>
    {[.60, .65, .70, .75].map(v => <g key={v}>
      <line x1="86" x2="1080" y1={y(v)} y2={y(v)} className="chart-grid" />
      <text x="68" y={y(v) + 8} textAnchor="end" className="chart-axis">{decimal(v, 2)}</text>
    </g>)}
    {stages.map((stage, i) => <text key={stage} x={x[i]} y="440" textAnchor="middle" className="chart-axis">{stage}</text>)}
    {series.map(({ label, values, tone, adjust }) => <g key={label} fill={tone}>
      <polyline fill="none" stroke={tone} strokeWidth="5" points={values.map((v, i) => x[i] + ',' + y(v)).join(' ')} />
      {values.map((value, i) => <g key={stages[i]}>
        <circle cx={x[i]} cy={y(value)} r="8" stroke="#f8f7ef" strokeWidth="2" />
        <text x={x[i]} y={y(value) + adjust} textAnchor="middle" className="chart-value">{decimal(value)}</text>
      </g>)}
    </g>)}
  </svg>;
}
