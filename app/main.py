from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError
from io import BytesIO
from app.config import ROOT_DIR, settings
from app.models import TextAnalysisRequest, ParseDemoRequest
from app.services.ai_service import ai_service, AIConfigurationError
from app.services.history_service import add_history, list_history, clear_history
from app.services.parsing_service import parse_page, PageParseError

app = FastAPI(title="Конкурентоскоп", description="Мультимодальный анализатор конкурентов для дизайна и анимации", version="1.0.0")
STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def _service_error(exc: Exception) -> HTTPException:
    if isinstance(exc, AIConfigurationError):
        return HTTPException(status_code=503, detail=str(exc))
    return HTTPException(status_code=502, detail=str(exc))


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok", "provider_configured": bool(settings.active_api_key), "provider": settings.ai_provider}


@app.get("/competitors")
def competitors():
    import json
    path = ROOT_DIR / "data" / "competitors.json"
    return json.loads(path.read_text(encoding="utf-8"))


@app.post("/analyze_text")
@app.post("/analyzetext", include_in_schema=False)
def analyze_text(payload: TextAnalysisRequest):
    try:
        result = ai_service.analyze_text(payload.text, payload.competitor_name)
        result_dict = result.model_dump(mode="json")
        add_history("text", payload.text, result_dict, payload.competitor_name)
        return result_dict
    except Exception as exc:
        raise _service_error(exc) from exc


@app.post("/analyze_image")
@app.post("/analyzeimage", include_in_schema=False)
async def analyze_image(file: UploadFile = File(...), competitor_name: str | None = Form(default=None)):
    mime = (file.content_type or "").lower()
    if not mime.startswith("image/"):
        raise HTTPException(status_code=415, detail="Загрузите файл изображения (PNG, JPEG, WEBP или GIF).")
    max_bytes = settings.max_image_mb * 1024 * 1024
    data = await file.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise HTTPException(status_code=413, detail=f"Максимальный размер изображения — {settings.max_image_mb} МБ.")
    try:
        with Image.open(BytesIO(data)) as image:
            image.verify()
            verified_mime = Image.MIME.get(image.format or "")
        if verified_mime not in {"image/jpeg", "image/png", "image/webp", "image/gif"}:
            raise HTTPException(status_code=415, detail="Поддерживаются JPEG, PNG, WEBP и GIF.")
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(status_code=415, detail="Файл не распознан как изображение.") from exc
    try:
        result = ai_service.analyze_image(data, verified_mime, competitor_name)
        result_dict = result.model_dump(mode="json")
        add_history("image", file.filename or "Изображение", result_dict, competitor_name)
        return result_dict
    except Exception as exc:
        raise _service_error(exc) from exc


@app.post("/parse_demo")
@app.post("/parsedemo", include_in_schema=False)
def parse_demo(payload: ParseDemoRequest):
    try:
        parsed = parse_page(str(payload.url))
        result = ai_service.analyze_page(parsed, payload.competitor_name)
        result_dict = result.model_dump(mode="json")
        result_dict["source"] = {k: parsed[k] for k in ("url", "title", "h1", "first_paragraph")}
        add_history("url", str(payload.url), result_dict, payload.competitor_name)
        return result_dict
    except PageParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise _service_error(exc) from exc


@app.get("/history")
def get_history():
    return {"items": list_history()}


@app.delete("/history")
def delete_history():
    clear_history()
    return {"status": "ok", "message": "История очищена."}
