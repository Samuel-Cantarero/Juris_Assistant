from django.shortcuts import render
from django.http import FileResponse
from pathlib import Path
import os

from .forms import SearchForm
from .utils.cendoj_scraper import search_cendoj
from .utils.csv_writer import write_csv
from .utils.pdf_writer import write_pdf
from .utils.llm_summary import extract_with_llm

CSV_PATH = Path(__file__).resolve().parent / "media" / "sentencias.csv"

# Handles search form, runs scraping and LLM, and renders results.
def index(request):
    ctx = {"form": SearchForm(), "csv_ready": False}

    if request.method == "POST":
        form = SearchForm(request.POST)
        if form.is_valid():
            query = form.cleaned_data.get("palabras_clave") or ""
            max_items = int(os.getenv("MAX_ITEMS", "5"))
            records = search_cendoj(query, max_items=max_items)  # type: ignore

            rows = []
            for sentencia in records:
                try:
                    datos = extract_with_llm(
                        sentencia.get("Texto", ""),
                        source_url=sentencia.get("enlace")  # type: ignore
                    )
                except Exception as e:
                    print(f" Error procesando sentencia: {e}")
                    datos = {
                        "Fecha": "",
                        "Tribunal": "",
                        "Ciudad": "",
                        "Artículo": "",
                        "Fallo": "",
                        "Cita_TS": "",
                        "Resumen": "Resumen no disponible (error LLM)."
                    }

                
                resumen_legible = (
                    f"{datos.get('Tribunal','')} "
                    f"({datos.get('Ciudad','')}, {datos.get('Fecha','')}) — "
                    f"{datos.get('Fallo','')} "
                    f"basado en {datos.get('Artículo','')}. "
                    f"{datos.get('Resumen','')}"
                ).strip()

                
                rows.append({
                    "Fecha": datos.get("Fecha", ""),
                    "Tribunal": datos.get("Tribunal", ""),
                    "Ciudad": datos.get("Ciudad", ""),
                    "Artículo": datos.get("Artículo", ""),
                    "Fallo": datos.get("Fallo", ""),
                    "Cita_TS": datos.get("Cita_TS", ""),
                    "Enlace": sentencia.get("enlace", ""),
                    "Resumen": resumen_legible,  # <– ahora el resumen legible
                })

            
            write_csv(rows, CSV_PATH)

            
            write_pdf(rows, CSV_PATH.with_suffix('.pdf'), query=query)

            ctx.update({
                "form": form,
                "csv_ready": True,
                "rows": rows[:10],
                "query": query
            })
        else:
            ctx["form"] = form

    return render(request, "jurisearch/index.html", ctx)


# Serves the generated CSV file for download.
def download_csv(request):
    if CSV_PATH.exists():
        return FileResponse(open(CSV_PATH, "rb"), as_attachment=True, filename="sentencias.csv")
    return render(request, "jurisearch/done.html", {"error": "No se encontró el CSV."})


# Serves the generated PDF file for download.
def download_pdf(request):
    pdf_path = CSV_PATH.with_suffix(".pdf")
    if pdf_path.exists():
        return FileResponse(open(pdf_path, "rb"), as_attachment=True, filename="sentencias.pdf")
    return render(request, "jurisearch/done.html", {"error": "No se encontró el PDF."})