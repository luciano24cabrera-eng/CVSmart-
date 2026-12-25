import json, pytest
from analyzer import score_label, _parse_analysis

def test_score_label_excelente():
    assert score_label(10) == "Excelente"
    assert score_label(8) == "Excelente"

def test_score_label_bueno():
    assert score_label(7) == "Bueno"
    assert score_label(5) == "Bueno"

def test_score_label_en_desarrollo():
    assert score_label(4) == "En desarrollo"
    assert score_label(1) == "En desarrollo"

def test_parse_valid_json():
    raw = json.dumps({
        "nombre": "Juan Pérez", "años_experiencia": 5,
        "nivel_estudios": "Licenciatura", "habilidades_coincidentes": ["Python"],
        "puntaje": 8, "resumen": "Buen perfil",
        "fortaleza": "Técnico fuerte", "debilidades": ["Área 1", "Área 2"]
    })
    result = _parse_analysis(raw)
    assert result["nombre"] == "Juan Pérez"
    assert result["score_label"] == "Excelente"

def test_parse_json_embedded_in_text():
    raw = 'Texto antes {"nombre": "Ana", "años_experiencia": 2, "nivel_estudios": "Maestría", "habilidades_coincidentes": [], "puntaje": 6, "resumen": "ok", "fortaleza": "comunicación", "debilidades": ["d1", "d2"]} texto después'
    result = _parse_analysis(raw)
    assert result["nombre"] == "Ana"
    assert result["score_label"] == "Bueno"

def test_parse_fallback_on_bad_json():
    result = _parse_analysis("esto no es json")
    assert result["nombre"] == "No identificado"
    assert result["puntaje"] == 5

def _pdf(pages, lines=50):
    import io
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    for p in range(pages):
        for i in range(lines):
            c.drawString(40, 800 - i * 15, f"p{p} l{i} experiencia en desarrollo de software con Python y SQL")
        c.showPage()
    c.save()
    return buf.getvalue()

def _full_text(pdf_bytes):
    import io, pdfplumber
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        return "\n".join(page.extract_text() or "" for page in pdf.pages)

def test_extract_text_deja_de_leer_al_cubrir_el_limite(monkeypatch):
    import analyzer
    from pdfplumber.page import Page
    data = _pdf(12)
    esperado = _full_text(data)[:analyzer.MAX_CV_CHARS]
    leidas = []
    original = Page.extract_text
    monkeypatch.setattr(Page, "extract_text", lambda self, **kw: (leidas.append(1), original(self, **kw))[1])
    texto = analyzer.extract_text(data)
    assert texto[:analyzer.MAX_CV_CHARS] == esperado
    assert len(leidas) < 12

def test_extract_text_cv_corto_se_lee_completo():
    import analyzer
    data = _pdf(2, lines=5)
    assert analyzer.extract_text(data) == _full_text(data)
