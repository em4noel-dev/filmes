# 🎬 Dashboard IMDb — Filmes Assistidos

Dashboard interativo e automatizado para acompanhar estatísticas, gráficos, diretores, gêneros e capas da minha lista do IMDb, hospedado no **GitHub Pages**.

🔗 **Site:** https://em4noel-dev.github.io/filmes/

## ⚙️ Como funciona

1. **Coleta local sob demanda:** Ao executar o `atualizar_lista.bat`, o Playwright baixa o `filmes.csv` atualizado direto do IMDb e envia ao GitHub.
2. **Capas automáticas:** Ao receber um novo `filmes.csv`, o GitHub Actions executa `gerar_posters.py` e atualiza o cache `posters.json` via API do TMDB (consultando apenas filmes novos).
3. **Publicação:** O GitHub Pages republica o `index.html` automaticamente com os dados atualizados.

> **Nota:** A coleta do IMDb roda localmente (com Chrome fora da tela) porque o anti-bot do IMDb bloqueia IPs de servidores em nuvem e o modo headless padrão.

## 📁 Arquivos

* `index.html` — Dashboard completo (KPIs, tabela, modal de pôsteres e gráficos).
* `filmes.csv` — Lista exportada do IMDb.
* `posters.json` — Cache de capas do TMDB.
* `gerar_posters.py` — Busca capas novas no TMDB (roda no GitHub Actions).
* `.github/workflows/atualizar_posters.yml` — Automação das capas no GitHub.
* `atualizar_imdb.py` — Script local (Playwright + Git) que baixa o CSV e faz push.
* `atualizar_lista.bat` — Executável com duplo clique para atualizar a lista quando quiser.

## 🚀 Configuração rápida

### GitHub

* Ativar o **GitHub Pages** na branch `main` (raiz `/`).
* Criar o secret `TMDB_API_KEY` em **Settings → Secrets and variables → Actions**.

### Windows (local)

```powershell
git clone https://github.com/em4noel-dev/filmes.git
cd filmes
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install playwright
playwright install chromium
```

Depois disso, basta dar duplo clique em `atualizar_lista.bat` sempre que quiser atualizar o site.