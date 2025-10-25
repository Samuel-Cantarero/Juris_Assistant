import time
import requests
import fitz  
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


# Downloads PDF and extracts text using PyMuPDF.
def extract_text_from_pdf_url(pdf_url):
    try:
        response = requests.get(pdf_url, timeout=20)
        if response.status_code != 200:
            print(f" Error al descargar PDF: {pdf_url}")
            return ""

        with open("temp.pdf", "wb") as f:
            f.write(response.content)

        text = ""
        with fitz.open("temp.pdf") as doc:
            for page in doc:
                text += page.get_text()  # type: ignore
        return text.strip()

    except Exception as e:
        print(f" Error extrayendo texto del PDF: {e}")
        return ""


# Searches CENDOJ, collects judgment links, and extracts PDF text.
def search_cendoj(query="pensión de alimentos", max_items=10):
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    wait = WebDriverWait(driver, 20)

    results = []

    try:
        print(" Opening search page...")
        driver.get("https://www.poderjudicial.es/search/indexAN.jsp")
        try:
            wait.until(EC.presence_of_element_located((By.ID, "modalAvisoLegal")))
            modal = driver.find_element(By.ID, "modalAvisoLegal")
            if modal.is_displayed():
                cerrar_modal = modal.find_element(By.TAG_NAME, "button")
                driver.execute_script("arguments[0].click();", cerrar_modal)
                print(" Legal modal closed con JavaScript")
                WebDriverWait(driver, 5).until_not(
                    EC.visibility_of_element_located((By.ID, "modalAvisoLegal"))
                )
        except Exception:
            print(" Legal modal did not appear o ya estaba cerrado.")
        print(f" Escribiendo término de búsqueda: {query}")
        try:
            search_box = wait.until(EC.presence_of_element_located((By.ID, "frmBusquedajurisprudencia_TEXT")))
            driver.execute_script("arguments[0].value = arguments[1];", search_box, query)
        except Exception:
            print(" No se encontró campo visible frmBusquedajurisprudencia_TEXT.")
        try:
            hidden_box = driver.find_element(By.NAME, "TEXT")
            driver.execute_script("arguments[0].value = arguments[1];", hidden_box, query)
            print(" Hidden field 'TEXT' updated.")
        except Exception:
            print(" No se encontró campo oculto 'TEXT'.")
        try:
            driver.execute_script("document.getElementById('frmBusquedajurisprudencia').submit();")
            print(f" Buscando en CENDOJ con término: {query}")
        except Exception as e:
            print(f" Error al enviar el formulario: {e}")

        time.sleep(8)
        anchors = driver.find_elements(By.TAG_NAME, "a")
        sentencia_links = []
        for a in anchors:
            href = a.get_attribute("href")
            if href and "/search/AN/openDocument" in href:
                sentencia_links.append(href)
                if len(sentencia_links) >= max_items:
                    break

        print(f" Enlaces a sentencias encontrados: {len(sentencia_links)}")
        for idx, sentencia_url in enumerate(sentencia_links, 1):
            print(f"\n Abriendo sentencia {idx}: {sentencia_url}")
            driver.get(sentencia_url)
            time.sleep(5)

            try:
                object_element = driver.find_element(By.ID, "objtcontentpdf_cont")
                pdf_object = object_element.find_element(By.TAG_NAME, "object")
                pdf_url = pdf_object.get_attribute("data")

                if pdf_url:
                    if not pdf_url.startswith("https://"):
                        pdf_url = "https://www.poderjudicial.es" + pdf_url
                    print(f" PDF encontrado: {pdf_url}")
                    text = extract_text_from_pdf_url(pdf_url)
                    results.append({
                        "fecha": "",
                        "tribunal": "",
                        "ciudad": "",
                        "articulo": "",
                        "fallo": "",
                        "cita_ts": "",
                        "enlace": sentencia_url,
                        "Texto": text if text else "Sin texto extraído"
                    })
                else:
                    print(" No PDF found en la sentencia.")

            except Exception as e:
                print(f" Error buscando PDF en sentencia {idx}: {e}")

    finally:
        driver.quit()

    print(f"\n Total sentencias procesadas: {len(results)}")
    return results






