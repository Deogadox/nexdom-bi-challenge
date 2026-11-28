# Fonte dos relatórios

Os PDFs em `reports/` são gerados a partir destes HTMLs (mesma folha de estilo `estilo.css`, paleta NEXDOM):

```bash
python -m src.reports.figuras_relatorio      # figuras rel_*.png a partir de data/processed/analises/*.csv
google-chrome --headless --no-pdf-header-footer --print-to-pdf=reports/relatorio_tecnico.pdf reports/src/relatorio_tecnico.html
google-chrome --headless --no-pdf-header-footer --print-to-pdf=reports/insights_executivos.pdf reports/src/insights_executivos.html
```

Todos os números vêm dos resultados versionados em `data/processed/analises/` e das evidências de `docs/evidencias/`.
