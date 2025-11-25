from playwright.sync_api import sync_playwright, TimeoutError

def imprimir_a_pdf(url, salida_pdf="pagina.pdf"):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print(f"📄 Cargando página: {url}")
        page.goto(url, wait_until="networkidle")

        # --- Banner de cookies ---
        try:
            if page.is_visible('text="Allow All"'):
                page.click('text="Allow All"')
            elif page.is_visible('text="Required Only"'):
                page.click('text="Required Only"')
            print("🍪 Banner de cookies aceptado automáticamente.")
        except TimeoutError:
            print("✅ No apareció ningún banner de cookies.")

        page.wait_for_timeout(2000)

        # --- Limpieza y ajuste visual ---
        page.evaluate("""
            const selectors = [
                '#onetrust-banner-sdk', '.cookie-banner', '.cookies', '.overlay',
                '.modal-backdrop', '.bx--modal', '.bx--layer', 'div[role="dialog"]',
                'div[aria-modal="true"]', '.ot-sdk-row', '.bx--search',
                '#header-search-control', '.product-landing-search-form',
                '#product-landing-search', '#mobileMenuToggle', '.breadcrumb_navigation_links',
                'header.bc-ang-header', 'footer', '.product-landing-left-nav'
            ];
            selectors.forEach(sel =>
                document.querySelectorAll(sel).forEach(el => el.remove())
            );

            // Quitar foco y outlines
            if (document.activeElement) document.activeElement.blur();
            document.querySelectorAll('*').forEach(el => {
                el.blur?.();
                el.style.outline = 'none';
                el.style.boxShadow = 'none';
                el.style.caretColor = 'transparent';
            });

            // ⚙️ Ajuste equilibrado
            const body = document.body;
            body.style.transform = 'scale(0.95)';    // casi tamaño natural
            body.style.transformOrigin = 'top center';
            body.style.margin = '0';
            body.style.padding = '0';
            body.style.width = '100%';
            body.style.zoom = '100%';

            // Compactar levemente sin achicar texto
            document.querySelectorAll('table').forEach(t => {
                t.style.fontSize = '11px';
                t.style.lineHeight = '1.15';
                t.style.borderCollapse = 'collapse';
                t.style.width = '100%';
            });

            document.querySelectorAll('td, th').forEach(cell => {
                cell.style.padding = '3px 5px';
                cell.style.textAlign = 'center';
            });

            // Centrar el contenido principal
            const main = document.querySelector('main, .topic, body');
            if (main) {
                main.style.display = 'flex';
                main.style.flexDirection = 'column';
                main.style.alignItems = 'center';
            }

            window.scrollTo(0, 0);
        """)

        page.wait_for_timeout(800)

        # --- Generar PDF ---
        page.pdf(
            path=salida_pdf,
            format="A4",
            print_background=True,
            scale=1.0,  # tamaño normal (sin reducción extra)
            margin={"top": "5mm", "bottom": "5mm", "left": "5mm", "right": "5mm"}
        )

        browser.close()
        print(f"✅ PDF generado correctamente y legible: {salida_pdf}")


if __name__ == "__main__":
    imprimir_a_pdf(
        "https://techdocs.broadcom.com/us/en/symantec-security-software/identity-security/privileged-access-manager/4-1/reference/messages-and-log-formats/syslog-message-formats/syslog-priority-facility-severity-grid.html",
        "PRI_legible.pdf"
    )
