import os, json, re, requests
from pathlib import Path

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY no definido (.env)")

def _shorten(text: str, max_chars: int = 6000) -> str:
    """Recorta el texto si es muy largo"""
    if len(text) <= max_chars:
        return text
    half = max_chars // 2
    return text[:half] + "\n\n...<omisión>...\n\n" + text[-half:]


def _candidate_sections(text: str) -> str:
    """Extrae partes relevantes del texto judicial (fallo, fundamentos, etc.)"""
    pats = [
        r"(FALLO[:\-\s].{1,2000})",
        r"(PARTE\s+DISPOSITIVA[:\-\s].{1,2000})",
        r"(FUNDAMENTOS[\s\S]{1,2000})",
        r"(FUNDAMENTOS\s+JURIDICOS[\s\S]{1,2000})",
        r"(FUNDAMENTO[S]*\s+[0-9]+[\s\S]{1,2000})",
    ]
    parts = []
    for pat in pats:
        m = re.search(pat, text, flags=re.I)
        if m:
            parts.append(m.group(1))
    if parts:
        return "\n\n".join(parts)[:7000]
    return text[-4000:]


def _make_prompt(short_text: str) -> str:
    """Genera el prompt para el modelo"""
    return f"""
Analiza el siguiente texto de una sentencia judicial española y devuelve un JSON con los siguientes campos EXACTOS:
- Fecha (YYYY-MM-DD si aparece o puede inferirse)
- Tribunal (Tribunal Supremo, Audiencia Provincial, Juzgado de Primera Instancia o similar)
- Ciudad (si se menciona)
- Articulo (el artículo legal en el que se basa la decisión principal, por ejemplo: "art. 93 CC")
- Fallo (indica si la sentencia es a favor o en contra del demandante, o si estima/desestima la demanda)
- Cita_TS (si hay una o más citas a sentencias del Tribunal Supremo, escríbelas; si no, deja vacío)
- Resumen (2-3 frases en lenguaje claro explicando el caso y la decisión)


Texto a analizar:
\"\"\"
{short_text}
\"\"\"
"""


def _call_openai(prompt: str, model: str = "gpt-4o-mini", max_tokens: int = 250) -> str:
    """Realiza la llamada al modelo de OpenAI"""
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.0,
        "max_tokens": max_tokens
    }
    r = requests.post(url, headers=headers, json=payload, timeout=60)
    if r.status_code != 200:
        raise RuntimeError(f"OpenAI error {r.status_code}: {r.text}")
    data = r.json()
    return data["choices"][0]["message"]["content"].strip()

def extract_with_llm(text: str, source_url: str = None):  # type: ignore
    """Extrae la información de una sentencia judicial usando LLM (sin caché)"""
    candidate = _candidate_sections(text)
    short = _shorten(candidate)
    prompt = _make_prompt(short)

    try:
        content = _call_openai(prompt)

        # Limpieza del texto
        content = content.strip()
        content = re.sub(r"^```[a-zA-Z]*", "", content)
        content = re.sub(r"```$", "", content)
        match = re.search(r"\{[\s\S]*\}", content)
        if match:
            clean = match.group(0)
        else:
            clean = re.sub(r"(?i)(basado en|json|```)", "", content).strip()

        try:
            data = json.loads(clean)
        except Exception:
            m = re.search(r"\{[\s\S]*\}", clean)
            if m:
                data = json.loads(m.group(0))
            else:
                data = {
                    "Fecha": "",
                    "Tribunal": "",
                    "Ciudad": "",
                    "Articulo": "",
                    "Fallo": "",
                    "Cita_TS": "",
                    "Resumen": clean[:800]
                }
        data = {
            "Fecha": data.get("Fecha", ""),
            "Tribunal": data.get("Tribunal", ""),
            "Ciudad": data.get("Ciudad", ""),
            "Articulo": data.get("Articulo", data.get("Artículo", "")),
            "Fallo": data.get("Fallo", ""),
            "Cita_TS": data.get("Cita_TS", ""),
            "Resumen": data.get("Resumen", "")
        }

        return data

    except Exception as e:
        print("[LLM ERROR]", e)
        return {
            "Fecha": "",
            "Tribunal": "",
            "Ciudad": "",
            "Articulo": "",
            "Fallo": "",
            "Cita_TS": "",
            "Resumen": "Resumen no disponible (error LLM)."
        }