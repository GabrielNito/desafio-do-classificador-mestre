"""Verifica o deck nativo e, opcionalmente, exporta o PDF navegável."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import re
from urllib.parse import urljoin

from playwright.sync_api import expect, sync_playwright
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, NameObject

SLIDES = Path(__file__).resolve().parents[1] / "slides/telco-churn"
DECK = "/s/telco-churn"
MAIN = ".absolute.inset-0 > .cm-page"
IDS = (
    "capa", "base", "perfis", "correlacoes", "dados", "protocolo", "algoritmos",
    "metricas", "matrizes", "alertas", "logistica", "sobreajuste", "erros", "demo", "veredito",
)
ACTS = {"Problema": 1, "Investigação": 3, "Experimento": 5, "Resultados": 8, "Decisão": 10}
HEADINGS = ("Fala inicial", "Aprofundamento", "Pergunta da banca", "Fonte", "Conexão")
TARGETS = [
    ("base", "7.043", "1.869", "26,54%", "73,45%", "0 cancelamentos identificados"),
    ("perfis", "42,86%", "3,02%", "52,23%", "10,14%", "41,93%", "15,37%"),
    ("correlacoes", "+0,41", "−0,34", "+0,34"),
    ("dados", "11 campos vazios", "tenure = 0", "IQR de 1,5"),
    ("protocolo", "4.930", "2.113", "semente 42", "GridSearchCV"),
    ("algoritmos", "0,6010", "0,6213", "31 vizinhos", "10⁻¹²"),
    ("alertas", "815", "1.171", "381", "127", "434", "434 de 561"),
    ("logistica", "0,0061", "42 falsos positivos", "13 falsos negativos", "42/13", "3,23"),
    ("sobreajuste", "0,7434", "0,6339", "0,6308", "0,6276", "0,6287", "0,6247"),
    ("erros", "50 de 53", "370 de 381", "370 de 675", "94,34%", "0,1100"),
    ("demo", "0,9307", "0,0207", "sem calibração"),
]


def integer(value):
    return f"{value:,}".replace(",", ".")


def decimal(value, digits=4):
    return f"{value:.{digits}f}".replace(".", ",")


def percent(value):
    return decimal(100 * value, 2) + "%"


def frame_for(page, slide):
    frame = page.locator(f'{MAIN}[data-slide="{slide}"]').first
    frame.wait_for()
    return frame


def verify_evidence(frames, evidence):
    names = lambda model: "SVM RBF" if model["model"] == "svm" else model["label"]
    fields = ("accuracy", "precision", "recall")
    rows = [
        [names(model), *(percent(model[key]) for key in fields),
         *(decimal(model[key]) for key in ("f1", "cv_f1_mean", "fit_seconds"))]
        for model in evidence["metrics"]
    ]
    metrics = frames["metricas"].locator("table tbody tr")
    actual = [row.locator("th, td").all_inner_texts() for row in metrics.all()]
    assert actual == rows, actual
    matrices = frames["matrizes"].locator("table")
    compared = [model for model in evidence["metrics"] if model["model"] != "dummy"]
    assert matrices.count() == len(compared) == 6
    for table, model in zip(matrices.all(), compared, strict=True):
        assert table.locator("caption").inner_text() == names(model)
        assert table.locator("td b").all_inner_texts() == [integer(model[key]) for key in ("tn", "fp", "fn", "tp")]
    heat = frames["correlacoes"].locator("table tbody td").all_inner_texts()
    assert heat == [decimal(value, 2) for row in evidence["pearson"]["values"] for value in row], heat
    assert frames["algoritmos"].locator("table tbody tr").count() == 6
    assert frames["veredito"].locator(".cm-references a").count() == 3


def check_geometry(frame):
    return frame.evaluate("""(frame) => {
      const bounds = frame.getBoundingClientRect();
      const footer = frame.querySelector('footer').getBoundingClientRect();
      const heading = frame.querySelector('h1');
      const issues = [];
      const query = 'h1, h2, p, th, td, .cm-stat, .cm-rate, .cm-body a, .cm-body svg';
      for (const el of frame.querySelectorAll(query)) {
        const r = el.getBoundingClientRect();
        if (r.left < bounds.left - 2 || r.right > bounds.right + 2 ||
            r.top < bounds.top - 2 || r.bottom > footer.top + 2 ||
            el.scrollWidth > el.clientWidth + 4) {
          issues.push(el.textContent?.slice(0, 65) || el.getAttribute('aria-label'));
        }
      }
      if (frame.dataset.slide !== 'capa' && heading.offsetHeight > 1.55 * parseFloat(getComputedStyle(heading).lineHeight))
        issues.push('Título em mais de uma linha');
      return issues;
    }""")


def test_navigation(page, base):
    page.goto(f"{base}{DECK}?p=2")
    frame_for(page, "base").get_by_role("link", name="Resultados", exact=True).click()
    frame_for(page, "metricas")
    assert page.reload().ok
    frame_for(page, "metricas")
    page.keyboard.press("ArrowRight")
    frame_for(page, "matrizes")
    with page.expect_popup() as popup:
        page.keyboard.press("p")
    presenter = popup.value
    expect(presenter.get_by_text("Fala inicial — Compare a mesma célula", exact=False)).to_be_visible(timeout=12000)
    stage = page.locator("div.fixed.inset-0")
    stage.get_by_role("link", name="Decisão", exact=True).click()
    expect(stage.locator('[data-slide="alertas"]').first).to_be_visible()
    expect(presenter.get_by_text("Fala inicial — Some a coluna", exact=False)).to_be_visible(timeout=12000)
    stage.get_by_role("link", name="Investigação", exact=True).click()
    expect(stage.locator('[data-slide="perfis"]').first).to_be_visible()
    presenter.close()


def test_public(browser, playwright, base, directory, errors):
    probe = browser.new_context()
    response = probe.request.get(base + "/", max_redirects=0)
    assert response.status in {301, 302, 307, 308} and urljoin(base, response.headers["location"]) == base + DECK
    probe.close()
    for device in ("iPhone 13", "Pixel 7"):
        phone = browser.new_context(**playwright.devices[device])
        page = phone.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        assert page.goto(base + DECK + "?p=4").ok
        frame_for(page, "correlacoes").get_by_role("link", name="Decisão", exact=True).tap()
        expect(frame_for(page, "alertas").get_by_text("1.171", exact=True)).to_be_visible()
        assert page.reload().ok
        frame_for(page, "alertas").get_by_role("link", name="Resultados", exact=True).tap()
        frame_for(page, "metricas")
        page.screenshot(path=directory / ("mobile-" + device.replace(" ", "-") + ".png"))
        phone.close()


def export_pdf(page, destination, titles, base):
    reader = PdfReader(BytesIO(page.pdf(print_background=True, prefer_css_page_size=True)))
    assert len(reader.pages) == len(IDS)
    writer = PdfWriter()
    writer.append(reader, import_outline=False)
    writer.add_metadata({"/Title": "Antes que o cliente vá embora.", "/Author": "Grupo 01, Fatec"})
    count = 0
    for index, title in enumerate(titles):
        writer.add_outline_item(f"{index + 1:02d} · {title}", index)
        for link in writer.pages[index].get("/Annots", []):
            item = link.get_object()
            action = item.get("/A")
            uri = str(action.get("/URI", "")) if action else ""
            if uri.startswith(f"{base}{DECK}?p="):
                target = int(uri.rsplit("=", 1)[-1])
                assert target in ACTS.values(), target
                del item["/A"]
                item[NameObject("/Dest")] = ArrayObject([writer.pages[target - 1].indirect_reference, NameObject("/Fit")])
                count += 1
    assert count == len(IDS) * len(ACTS), count
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("wb") as output:
        writer.write(output)


def verify(base, directory, export, browser_channel, public):
    content = (SLIDES / "content.tsx").read_text(encoding="utf-8")
    assert tuple(re.findall(r"^  s\('([^']+)'", content, re.MULTILINE)) == IDS
    css = (SLIDES / "deck.css").read_text(encoding="utf-8")
    evidence = json.loads((SLIDES / "evidence.json").read_text(encoding="utf-8"))
    observed, titles, markup, errors, geometry = {}, [], [], [], []
    directory.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, channel=browser_channel)
        page = browser.new_page(viewport={"width": 1600, "height": 1000})
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        for i, slide in enumerate(IDS, start=1):
            response = page.goto(f"{base}{DECK}?p={i}", wait_until="load")
            assert response.ok, (slide, response.status)
            frame = frame_for(page, slide)
            observed[slide] = frame.inner_text()
            titles.append(frame.locator("h1").inner_text())
            assert frame.locator("footer > span").inner_text() == f"{i} / 15"
            links = frame.locator("footer a").evaluate_all("(links) => links.map(a => [a.textContent, a.getAttribute('href')])")
            assert links == [[name, f"{DECK}?p={target}"] for name, target in ACTS.items()], links
            issues = check_geometry(frame)
            if issues:
                geometry.append([slide, issues])
            markup.append(frame.evaluate("(el) => el.outerHTML"))
        native_notes = page.evaluate(r"""async () => {
          const resource = performance.getEntriesByType('resource')
            .map(entry => entry.name).find(url => /\/assets\/telco-churn-[^/]+\.js$/.test(url));
          return resource ? (await import(resource)).notes : [];
        }""")
        assert len(native_notes) == len(IDS), len(native_notes)
        for slide, note in zip(IDS, native_notes, strict=True):
            assert 200 <= len(note) <= 1800, (slide, len(note))
            assert not re.search(r"\bslides? (1[6-9]|[2-9][0-9])\b", note, flags=re.I), slide
            paragraphs = note.split("\n\n")
            assert [line.partition(" — ")[0] for line in paragraphs] == list(HEADINGS), slide
            assert all(len(line.partition(" — ")[2]) > 8 for line in paragraphs), slide
        for slide, *expected in TARGETS:
            assert all(item in observed[slide] for item in expected), (slide, observed[slide])
        test_navigation(page, base)
        if public:
            test_public(browser, playwright, base, directory, errors)
        assert not errors, errors

        print_page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        print_css = """@page{size:1920px 1080px;margin:0}
         html,body{margin:0;padding:0;background:white;-webkit-print-color-adjust:exact;print-color-adjust:exact}
         .cm-page{width:1920px;height:1080px;break-after:page}
         .cm-page:last-child{break-after:auto}"""
        print_page.set_content(
            f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><base href="{base}/">'
            f'<style>{css}{print_css}</style></head><body>' + "".join(markup) + "</body></html>"
        )
        frames = {slide: print_page.locator(f'[data-slide="{slide}"]') for slide in IDS}
        verify_evidence(frames, evidence)
        for i, (slide, frame) in enumerate(frames.items(), start=1):
            frame.screenshot(path=directory / f"{i:02d}-{slide}.png")
        if export and not geometry:
            export_pdf(print_page, export, titles, base)
        browser.close()
    report = {"slides": len(IDS), "notes": len(native_notes), "navigation": True,
              "numerical_checks": len(TARGETS), "public": public, "geometry": geometry}
    (directory / "verificacao.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False), flush=True)
    if geometry:
        raise SystemExit("Ajuste a geometria das páginas listadas acima.")


if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--base", default="http://127.0.0.1:4173")
    options.add_argument("--render-dir", type=Path, required=True)
    options.add_argument("--export", type=Path)
    options.add_argument("--browser-channel", default=None)
    options.add_argument("--public", action="store_true")
    args = options.parse_args()
    verify(args.base.rstrip("/"), args.render_dir, args.export, args.browser_channel, args.public)
