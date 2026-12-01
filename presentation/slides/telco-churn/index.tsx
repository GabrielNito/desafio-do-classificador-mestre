import type { DesignSystem, Page, SlideMeta } from '@open-slide/core';
import { Link } from 'react-router-dom';
import { actLinks, content, deckPage, type Slide } from './content';
import './deck.css';

export const design: DesignSystem = {
  palette: { bg: '#f8f7ef', text: '#142b2a', accent: '#176354' },
  fonts: { display: 'Arial, Helvetica, sans-serif', body: 'Arial, Helvetica, sans-serif' },
  typeScale: { hero: 111, body: 32 }, radius: 0,
};
export const meta: SlideMeta = { title: 'Antes que o cliente vá embora.', theme: 'classificador-mestre' };

const headings = ['Fala inicial', 'Aprofundamento', 'Pergunta da banca', 'Fonte', 'Conexão'];
export const notes = content.map(slide => slide.notes.map((line, i) => headings[i] + ' — ' + line).join('\n\n'));
const href = (id: string) => '/s/telco-churn?p=' + deckPage(id);

function SlidePage({ slide, index }: { slide: Slide; index: number }) {
  const cover = slide.id === 'capa';
  return <section data-slide={slide.id} className={'cm-page' + (slide.dark ? ' dark' : '') + (cover ? ' cover' : '')}>
    {cover ? <div className="cm-hero">
      <p className="cm-eyebrow">Fatec / Aprendizagem de Máquina / Grupo 01</p>
      <p className="cm-academic">O Desafio do Classificador Mestre</p>
      <h1>{slide.title}</h1>
      <p className="cm-question">{slide.intro}</p>
      <p className="cm-credits">Apolo, Nicolas, Caio, Gabriel e Jonatas<br/><em>04 de dezembro de 2026</em></p>
    </div> : <>
      <header><p className="cm-eyebrow">{actLinks[slide.act - 1].section}</p><h1>{slide.title}</h1>
        <p className="cm-intro">{slide.intro}</p>
      </header>
      <div className="cm-body">{slide.body}</div>
    </>}
    <footer className="cm-foot">
      <nav aria-label="Atos da apresentação">
        {actLinks.map(({ id, label, act }) => <Link key={id} to={href(id)}
          data-active={slide.act === act ? 'true' : undefined}>{label}</Link>)}
      </nav>
      <span>{index + 1} / {content.length}</span>
    </footer>
  </section>;
}

export default content.map((slide, index) => function DisplaySlide() {
  return <SlidePage slide={slide} index={index} />;
}) satisfies Page[];
