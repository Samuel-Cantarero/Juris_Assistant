import pandas as pd
from pathlib import Path

# Writes rows to CSV at the given path.
def write_csv(rows, out_path:Path):
    df = pd.DataFrame(rows, columns=[
        "Fecha","Tribunal","Ciudad","Artículo","Fallo","Cita_TS","Enlace","Resumen"
    ])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False, encoding="utf-8")
    return out_path