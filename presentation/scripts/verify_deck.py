"""Valida a apresentação construída, renderiza todos os slides e exporta o PDF."""

import argparse
import json
from pathlib import Path
import re

from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

HERE = Path(__file__).resolve().parent
SLIDES = HERE.parent / "slides/telco-churn"
DECK = "/s/telco-churn"
MAIN = ".absolute.inset-0 > .cm-page"


def verify(base, render_dir, export, browser_channel):
    content = (SLIDES / "content.tsx").read_text(encoding="utf-8")
    ids = re.findall(r"^  s\('([^']+)'", content, re.MULTILINE)
    assert len(ids) == len(set(ids)) and len(ids) >= 35
    css = (SLIDES / "deck.css").read_text(encoding="utf-8")
    targets = [("base", "1.869", "26,54%"), ("contrato", "42,86%", "3,02%"),
               ("tenure", "52,23%", "10,14%"), ("servicos", "41,93%", "15,37%"),
               ("baseline", "73,45%", "561"), ("alertas", "1.171", "381", "127", "434"),
               ("logistica", "423", "114", "447"), ("erros", "50/53", "370/381"),
               ("custos", "42/13", "3,23"), ("demo", "0,9307", "0,0207")]
    observed, titles, frames, errors, geometry = {}, [], [], [], []
    render_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, channel=browser_channel)
        page = browser.new_page(viewport={"width": 1600, "height": 1000})
        page.on("pageerror", lambda error: errors.append(str(error)))
        for i, slide in enumerate(ids, start=1):
            response = page.goto(f"{base}{DECK}?p={i}", wait_until="load")
            assert response.ok, (slide, response.status)
            frame = page.locator(f'{MAIN}[data-slide="{slide}"]').first
            frame.wait_for()
            observed[slide] = frame.inner_text()
            titles.append(frame.locator("h1").inner_text())
            frame.locator("img").evaluate_all("(els) => Promise.all(els.map(image => image.decode()))")
            issues = frame.evaluate(
                """(frame) => {
                  const bounds = frame.getBoundingClientRect();
                  const footer = frame.querySelector('footer').getBoundingClientRect();
                  const heading = frame.querySelector('h1');
                  const issues = [];
                  for (const el of frame.querySelectorAll('h1, h2, p, th, td, .cm-stat, .cm-bar, img, :scope > .cm-body a')) {
                    const r = el.getBoundingClientRect();
                    if (r.left < bounds.left - 2 || r.right > bounds.right + 2 ||
                        r.top < bounds.top - 2 || r.bottom > footer.top + 2 ||
                        el.scrollWidth > el.clientWidth + 4) issues.push(el.textContent?.slice(0, 48) || el.alt);
                  }
                  if (frame.dataset.slide !== 'capa' && heading.offsetHeight > 1.55 * parseFloat(getComputedStyle(heading).lineHeight))
                    issues.push('Título em mais de uma linha');
                  return issues;
                }"""
            )
            if issues:
                geometry.append([slide, issues])
            frames.append(frame.evaluate("(el) => el.outerHTML"))
        index = ids.index("indice") + 1
        page.goto(f"{base}{DECK}?p={index}")
        active_index = page.locator(f'{MAIN}[data-slide="indice"]').first
        active_index.get_by_role("link", name="V · Decisão", exact=True).click()
        active_alert = page.locator(f'{MAIN}[data-slide="alertas"]').first
        active_alert.wait_for()
        active_alert.get_by_role("link", name="Índice da arguição", exact=True).click()
        active_index.wait_for()
        page.keyboard.press("ArrowRight")
        page.locator(f'{MAIN}[data-slide="dicionario"]').first.wait_for()
        native_notes = page.evaluate(r"""async () => {
          const resource = performance.getEntriesByType('resource')
            .map(entry => entry.name).find(url => /\/assets\/telco-churn-[^/]+\.js$/.test(url));
          if (!resource) return [];
          return (await import(resource)).notes;
        }""")
        expected_headings = ["Objetivo", "Fala sugerida", "Leitura técnica", "Fonte", "Pergunta", "Cuidado", "Conexões"]
        assert len(native_notes) == len(ids), (len(native_notes), len(ids))
        for note, slide in zip(native_notes, ids, strict=True):
            assert len(note.split("\n\n")) == len(expected_headings), slide
            assert all(fragment.startswith(heading + " — ") for fragment, heading in
                       zip(note.split("\n\n"), expected_headings, strict=True)), slide
        assert not errors, errors
        for slide, *expected in targets:
            assert all(item in observed[slide] for item in expected), (slide, observed[slide])
        report = {"slides": len(ids), "notes": len(native_notes), "navigation": True,
                  "numerical_checks": len(targets), "geometry": geometry}
        (render_dir / "verificacao.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False), flush=True)

        print_page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        print_css = """@page{size:1920px 1080px;margin:0}
         html,body{margin:0;padding:0;background:white;-webkit-print-color-adjust:exact;print-color-adjust:exact}
         .cm-page{width:1920px;height:1080px;break-after:page}
         .cm-page:last-child{break-after:auto}"""
        print_page.set_content(f'<meta charset="utf-8"><base href="{base}/"><style>{css}{print_css}</style>' + "".join(frames))
        print_page.locator("img").evaluate_all("(images) => Promise.all(images.map(i => i.decode()))")
        for i, slide in enumerate(ids, start=1):
            print_page.locator(f'[data-slide="{slide}"]').screenshot(path=render_dir / f"{i:02d}-{slide}.png")
        if export and not geometry:
            raw = print_page.pdf(print_background=True, prefer_css_page_size=True)
            from io import BytesIO
            reader = PdfReader(BytesIO(raw))
            assert len(reader.pages) == len(ids), (len(reader.pages), len(ids))
            writer = PdfWriter()
            writer.append(reader, import_outline=False)
            writer.add_metadata({"/Title": "O Desafio do Classificador Mestre", "/Author": "Grupo 01, Fatec"})
            for i, title in enumerate(titles):
                writer.add_outline_item(title, i)
                for link in writer.pages[i].get("/Annots", []):
                    item = link.get_object()
                    action = item.get("/A")
                    uri = str(action.get("/URI", "")) if action else ""
                    if uri.startswith(f"{base}{DECK}?p="):
                        from pypdf.generic import ArrayObject, NameObject
                        destination = int(uri.rsplit("=", 1)[-1]) - 1
                        del item["/A"]
                        item[NameObject("/Dest")] = ArrayObject([writer.pages[destination].indirect_reference, NameObject("/Fit")])
            export.parent.mkdir(parents=True, exist_ok=True)
            with export.open("wb") as out:
                writer.write(out)
        browser.close()
    if geometry:
        raise SystemExit("Ajuste a geometria das páginas listadas acima.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://127.0.0.1:4173")
    parser.add_argument("--render-dir", type=Path, required=True)
    parser.add_argument("--export", type=Path)
    parser.add_argument("--browser-channel", default=None)
    args = parser.parse_args()
    verify(args.base.rstrip("/"), args.render_dir, args.export, args.browser_channel)
