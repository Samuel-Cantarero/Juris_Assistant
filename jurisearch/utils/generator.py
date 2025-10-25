def simulate_results(query:str, court:str='', city:str='', start=None, end=None):
    base = [
        {"Fecha":"2023-05-14","Tribunal":"AP","Ciudad":"Granada","Artículo":"Art. 93 CC",
         "Fallo":"A favor del demandado","Cita_TS":"Sí","Enlace":"https://www.poderjudicial.es/s1","Texto":"...fundamentos..."},
        {"Fecha":"2022-11-09","Tribunal":"JPI","Ciudad":"Madrid","Artículo":"Art. 145 CC",
         "Fallo":"En contra del demandado","Cita_TS":"No","Enlace":"https://www.poderjudicial.es/s2","Texto":"...fundamentos..."},
        {"Fecha":"2021-03-23","Tribunal":"TS","Ciudad":"Madrid","Artículo":"Art. 93 CC",
         "Fallo":"A favor del demandado","Cita_TS":"Sí","Enlace":"https://www.poderjudicial.es/s3","Texto":"...fundamentos..."},
        {"Fecha":"2020-10-05","Tribunal":"AP","Ciudad":"Sevilla","Artículo":"Art. 142 CC",
         "Fallo":"En contra del demandado","Cita_TS":"Sí","Enlace":"https://www.poderjudicial.es/s4","Texto":"...fundamentos..."},
        {"Fecha":"2019-06-18","Tribunal":"JPI","Ciudad":"Valencia","Artículo":"Art. 93 CC",
         "Fallo":"A favor del demandado","Cita_TS":"No","Enlace":"https://www.poderjudicial.es/s5","Texto":"...fundamentos..."},
    ]
    out = []
    for r in base:
        if court and r["Tribunal"] != court: continue
        if city and r["Ciudad"].lower()!=city.lower(): continue
        out.append(r)
    return out if out else base

def to_csv_rows(records, summarize_fn):
    rows = []
    for r in records:
        resumen = summarize_fn(r.get("Texto",""))
        rows.append({
            "Fecha": r["Fecha"],
            "Tribunal": ("Tribunal Supremo" if r["Tribunal"]=="TS" else
                         "Audiencia Provincial" if r["Tribunal"]=="AP" else
                         "Juzgado de Primera Instancia"),
            "Ciudad": r["Ciudad"],
            "Artículo": r["Artículo"],
            "Fallo": r["Fallo"],
            "Cita_TS": r["Cita_TS"],
            "Enlace": r["Enlace"],
            "Resumen": resumen
        })
    return rows