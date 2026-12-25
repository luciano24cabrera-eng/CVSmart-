import inspect
import os
os.environ.setdefault("GOOGLE_API_KEY", "test")
os.environ.setdefault("SECRET_PANEL", "testpass")
os.environ["GEMINI_MOCK"] = "1"

import pytest

@pytest.mark.parametrize("ruta", ["/api/aplicar", "/api/generar-cv"])
def test_rutas_con_ia_no_corren_en_el_event_loop(ruta):
    """Hacen trabajo que bloquea: con `async def` detendrían a todos los demás usuarios."""
    from main import app
    endpoint = next(r.endpoint for r in app.routes if getattr(r, "path", None) == ruta)
    assert not inspect.iscoroutinefunction(endpoint)
