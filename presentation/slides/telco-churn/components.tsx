import type { ReactNode } from 'react';

export type Tone = 'stay' | 'churn' | 'fp';
export type Stat = [string, string, string?, Tone?];

export function Stats({ items }: { items: Stat[] }) {
  return <div className="cm-stats">{items.map(([value, label, detail, tone], i) =>
    <div className="cm-stat" key={label + i}>
      <strong className={tone}>{value}</strong>
      <span>{label}</span>
      {detail && <small>{detail}</small>}
    </div>)}</div>;
}

export function Columns({ items }: { items: [string, string][] }) {
  return <div className="cm-columns" style={{ gridTemplateColumns: 'repeat(' + items.length + ', minmax(0, 1fr))' }}>
    {items.map(([title, text]) => <article key={title}><h2>{title}</h2><p>{text}</p></article>)}
  </div>;
}

export function Bars({ items, max = 0.6 }: { items: { label: string; value: number; detail: string; tone?: Tone }[]; max?: number }) {
  return <div className="cm-bars">{items.map(({ label, value, detail, tone = 'churn' }) =>
    <div className="cm-bar" key={label}><span>{label}</span>
      <div className="cm-bar-track"><div className={tone} style={{ width: (value / max * 100) + '%' }} /></div>
      <strong>{detail}</strong>
    </div>)}</div>;
}

export function Table({ header, rows, compact = false }: {
  header: string[]; rows: { cells: ReactNode[]; highlight?: boolean }[]; compact?: boolean;
}) {
  return <table className={compact ? 'cm-table compact' : 'cm-table'}>
    <thead><tr>{header.map(item => <th scope="col" key={item}>{item}</th>)}</tr></thead>
    <tbody>{rows.map(({ cells, highlight }, row) => <tr key={row} className={highlight ? 'selected' : undefined}>
      {cells.map((item, cell) => cell === 0 ? <th key={cell} scope="row">{item}</th> : <td key={cell}>{item}</td>)}
    </tr>)}</tbody>
  </table>;
}

const figures = import.meta.glob<string>('./figures/*.svg', { eager: true, query: '?url', import: 'default' });

export function Figure({ name, alt, wide = false }: { name: string; alt: string; wide?: boolean }) {
  return <img className={wide ? 'cm-figure wide' : 'cm-figure'} src={figures['./figures/' + name + '.svg']} alt={alt} />;
}

export function Matrix({ tn, fp, fn, tp }: { tn: string; fp: string; fn: string; tp: string }) {
  return <table className="cm-matrix">
    <thead><tr><th scope="col">Real ↓ / Predito →</th><th scope="col">Permanência</th><th scope="col">Cancelamento</th></tr></thead>
    <tbody><tr><th scope="row">Permanência</th><td className="stay"><b>{tn}</b>VN</td><td className="fp"><b>{fp}</b>FP</td></tr>
    <tr><th scope="row">Cancelamento</th><td className="churn"><b>{fn}</b>FN</td><td className="stay"><b>{tp}</b>VP</td></tr></tbody>
  </table>;
}
