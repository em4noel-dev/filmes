import os
import re
import subprocess
import time
from playwright.sync_api import sync_playwright

WATCHLIST_URL = "https://www.imdb.com/pt/user/p.tfcfsaw36rmw32fvwwu4fvcipq/watchlist/"
EXPORTS_URL = "https://www.imdb.com/pt/exports/?ref_=wl"
OUTPUT_CSV = "filmes.csv"

AD_DOMAINS = (
    "doubleclick.net",
    "googlesyndication.com",
    "amazon-adsystem.com",
    "adservice.google.com",
    "imasdk.googleapis.com",
    "adnxs.com",
    "rubiconproject.com",
    "pubmatic.com",
)


def bloquear_anuncios(route):
    if any(dom in route.request.url for dom in AD_DOMAINS):
        route.abort()
    else:
        route.continue_()


def exportar_csv_anonimo():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            headless=False,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--window-position=-32000,-32000",
            ],
        )
        context = browser.new_context(
            locale="pt-BR",
            accept_downloads=True,
            viewport={"width": 1280, "height": 800},
        )
        context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
        page = context.new_page()
        page.route("**/*", bloquear_anuncios)

        page.goto(WATCHLIST_URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(3000)

        acoes_btn = page.locator(
            '[data-testid="hero-list-subnav-actions-menu-button"]'
        ).first
        acoes_btn.wait_for(state="visible", timeout=20000)

        export_btn = page.locator(
            '[role="menuitem"]:visible, li:visible, button:visible, a:visible'
        ).filter(has_text=re.compile(r"^Exportar$|^Export$", re.I)).first

        # Tenta abrir o menu "Ações" e clicar em "Exportar" (até 3 tentativas)
        clicou_exportar = False
        for _ in range(3):
            acoes_btn.scroll_into_view_if_needed()
            acoes_btn.evaluate("el => el.click()")
            try:
                export_btn.wait_for(state="visible", timeout=5000)
                export_btn.evaluate("el => el.click()")
                clicou_exportar = True
                break
            except Exception:
                page.wait_for_timeout(1500)

        if not clicou_exportar:
            raise TimeoutError("Não foi possível abrir o menu Ações e clicar em Exportar.")

        print("Exportação solicitada no IMDb...")
        page.wait_for_timeout(4000)

        # Aguarda ficar pronto e baixa
        max_tentativas = 24
        baixou = False

        for tentativa in range(1, max_tentativas + 1):
            page.goto(EXPORTS_URL, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(3000)

            download_btn = page.locator("button:visible, a:visible").filter(
                has_text=re.compile(r"Pronto|Ready", re.I)
            ).first

            if download_btn.count() > 0 and download_btn.is_visible() and download_btn.is_enabled():
                with page.expect_download(timeout=60000) as download_info:
                    download_btn.click()
                download = download_info.value
                download.save_as(OUTPUT_CSV)
                print(f"CSV atualizado: {os.path.abspath(OUTPUT_CSV)}")
                baixou = True
                break

            print(f"[{tentativa}/{max_tentativas}] Aguardando processamento...")
            time.sleep(5)

        browser.close()

        if not baixou:
            raise TimeoutError("A exportação não ficou pronta dentro do tempo limite.")


def publicar_no_github():
    subprocess.run(["git", "add", OUTPUT_CSV], check=True)

    diff = subprocess.run(["git", "diff", "--staged", "--quiet"])
    if diff.returncode == 0:
        print("Nenhuma alteração no filmes.csv.")
        return

    subprocess.run(["git", "commit", "-m", "Atualiza filmes.csv automaticamente"], check=True)
    subprocess.run(["git", "pull", "--rebase", "--autostash"], check=True)
    subprocess.run(["git", "push"], check=True)
    print("Alterações enviadas para o GitHub.")


if __name__ == "__main__":
    exportar_csv_anonimo()
    publicar_no_github()