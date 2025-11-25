from playwright.sync_api import sync_playwright

def imprimir_a_pdf(url, salida_pdf="pagina.pdf"):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print(f"📄 Cargando página: {url}")
        page.goto(url, wait_until="networkidle")

        # Emular click derecho -> Imprimir -> Guardar como PDF
        page.pdf(
            path=salida_pdf,
            format="A4",
            print_background=True,
            margin={"top": "10mm", "bottom": "10mm", "left": "10mm", "right": "10mm"}
        )

        browser.close()
        print(f"✅ PDF generado: {salida_pdf}")

if __name__ == "__main__":
    imprimir_a_pdf(
        "https://techdocs.broadcom.com/us/en/symantec-security-software/identity-security/privileged-access-manager/4-1/reference/messages-and-log-formats/syslog-message-formats/syslog-priority-facility-severity-grid.html",
        "PRI.pdf"
    )
