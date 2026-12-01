import type { DesignSystem, Page, SlideMeta } from '@open-slide/core';
import { Link } from 'react-router-dom';
import { content, deckPage, jumps, type Slide } from './content';
import './deck.css';

export const design: DesignSystem = {
  palette: { bg: '#f8f7ef', text: '#142b2a', accent: '#176354' },
  fonts: { display: 'Arial, Helvetica, sans-serif', body: 'Arial, Helvetica, sans-serif' },
  typeScale: { hero: 111, body: 32 }, radius: 0,
};
export const meta: SlideMeta = { title: 'O Desafio do Classificador Mestre', theme: 'classificador-mestre' };

const headings = ['Objetivo', 'Fala sugerida', 'Leitura técnica', 'Fonte', 'Pergunta', 'Cuidado', 'Conexões'];
export const notes = content.map(slide => slide.notes.map((line,i)=>headings[i] + ' — ' + line).join('\n\n'));
const href = (id: string) => '/s/telco-churn?p=' + deckPage(id);

function SlidePage({ slide, index }: { slide: Slide; index: number }) {
  const cover = slide.id === 'capa';
  return <section data-slide={slide.id} className={'cm-page' + (slide.dark ? ' dark' : '') + (slide.long ? ' cm-title-long' : '')}>
    {cover ? <div className="cm-hero">
      <div className="cm-eyebrow">Fatec / Aprendizagem de Máquina / Grupo 01</div>
      <h1>{slide.title}</h1><p className="subtitle">{slide.intro}</p>
      <p className="credits">Apolo, Nicolas, Caio, Gabriel e Jonatas<br/><em>04 de dezembro de 2026</em></p>
    </div> : <>
      <header><p className="cm-eyebrow">{slide.section}</p><h1>{slide.title}</h1>
        {slide.intro && <p className="cm-intro">{slide.intro}</p>}
      </header>
      <main className="cm-body">{slide.id === 'indice' ?
        <div className="cm-jump-grid">{jumps.map(([id,label])=><Link key={id} to={href(id)}>{label}</Link>)}</div> : slide.body}
      </main>
    </>}
    <footer className="cm-foot"><span>Classificador Mestre / Telco Customer Churn</span>
      <nav aria-label="Navegação entre os tópicos">
        <Link to={href(slide.id === 'indice' ? 'capa' : 'indice')}>{slide.id === 'indice' ? 'Capa' : 'Índice da arguição'}</Link>
        {index > 0 && <span>{index+1} / {content.length}</span>}
      </nav>
    </footer>
  </section>;
}

export default content.map((slide, index) => function DisplaySlide() {
  return <SlidePage slide={slide} index={index} />;
}) satisfies Page[];
