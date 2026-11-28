# Layout do dashboard — Radar da Saúde Suplementar (versão entregue)

Arquivo: [`radar_saude_suplementar.pbix`](radar_saude_suplementar.pbix) · prints de todas as páginas: [`docs/img/dashboard/`](../docs/img/dashboard/).

## Padrões visuais
- Tela 16:9. Tema [`tema_nexdom.json`](tema_nexdom.json) (Exibir → Temas → Procurar temas); fundo e navegação lateral
  desenhados no [Figma](https://www.figma.com/design/p82Z4uZ2fIKy7rx2heBovC/NEXDOM?node-id=0-1).
- Cores da identidade NEXDOM: **verde Excelência `#045F51`** = série principal ou "melhor"; **laranja Impulso `#FF7F40`** =
  alerta ou "pior"; cinza `#8A8590` = referência (mercado, medianas); texto `#06262D`; fundo `#E5E1E6`.
  O par verde × laranja foi validado para daltonismo (ΔE 21,9); barras laranja levam rótulo de dados (contraste 2,5:1).
- Nenhum gráfico com dois eixos y. Taxas sempre soma ÷ soma (medidas DAX), nunca média de taxas.
- Nas páginas do recorte atual, as segmentações ficam num **painel de filtros recolhível**, aberto pelo ícone ⚙ no
  cabeçalho (botão + indicador), para liberar espaço aos visuais.
- Segmentação de **Cobertura** em seleção única (IGR médico e odontológico têm escalas ~50× diferentes).
- Segmentação de **Data** só nas páginas do recorte atual. As páginas com janelas fixas (IGR × Resolutividade, Porte e
  Outliers) não a exibem, porque seus visuais não respondem a ela.

## Páginas

| Página | Pergunta | Recorte | Cobre |
|---|---|---|---|
| Capa | — | — | navegação |
| 1 · Visão Executiva | Como está o mercado e onde se concentram as reclamações? | nov/2025–out/2026 | P1, resumo de A3, A4 e A5 |
| 2 · Impacto das Operadoras | Quem gera mais reclamações além do esperado para o porte? | nov/2025–out/2026 | P1, A5 |
| 3 · IGR × Resolutividade | Quem reclama mais resolve menos? | mai/2018–abr/2019 | P2, A1 |
| 4 · Porte e Outliers | O porte explica? Quem foge do padrão? | atual (+ correlações R1) | P3, A2, A3 |
| 5 · Glossário | — | — | definições |

A evolução temporal completa (A4: série 2015–2026, jan–out por ano, segmentos por ano, TR 2015–2019) está no
[relatório técnico](../reports/relatorio_tecnico.pdf).

### 1 · Visão Executiva
| Visual | Campos | Configuração |
|---|---|---|
| 5 cartões | `[Operadoras com IGR]` · `[IGR]` (IGR do mercado) · `[Var % IGR a.a.]` · `[Outliers Críticos (atual)]` · `[% Outliers Críticos]` | 679 · 53,86 · 7,41% · 20 · 3,91% |
| Pareto por segmento (visual importado) | Categoria `D_Segmento[Segmento]`, valor `[Reclamações]` | 3 segmentos = 91%. Sem Top N (o acumulado seria recalculado só sobre o que aparece) |
| Barras: IGR por segmento | `Segmento` × `[IGR]`, cor por `[Cor IGR vs Mercado]` | Linha constante `[IGR Mercado]` em cinza tracejado |
| Tabela Top 10 | `NomeExibicao`, `Segmento`, `[Beneficiários Médios]`, `[IGR]`, `[Ranking IGR (1 = pior)]` | Filtro: ranking ≤ 10 (não Top N). AMPLA 1.188,6 em 1º |
| Linha: evolução mensal | `D_Tempo[DataMes]` × `[IGR]`, série vigente | Interpolação linear com marcadores |

### 2 · Impacto das Operadoras
| Visual | Campos | Configuração |
|---|---|---|
| 5 cartões | `[Beneficiários Médios]` · `[Reclamações]` · `[Operadoras Elegíveis]` · `[IGR Mediano (operadoras elegíveis)]` · `[IGR]` | 52,9 mi · 341.831 · 511 · 18,21 · 53,86 |
| Barras: acima do esperado | `NomeExibicao` × `[Excesso de Reclamações (atual)]` | N superior 15. SulAmérica +10.400 |
| Barras: abaixo do esperado | idem | N inferior 15, ordem crescente. Hapvida −3.972 |
| Tabela: destaques por segmento | `Segmento`, `[Operadoras Elegíveis]`, `[IGR]`, `[IGR Mediano…]`, `[Pior Operadora (IGR)]`, `[Melhor Operadora (IGR)]` | 5 linhas, sem hierarquia |

Esperado = reclamações que a operadora teria com o IGR do mercado (elegíveis). 15 operadoras respondem por 71% do excesso.

### 3 · IGR × Resolutividade (filtro de página `D_Tempo[SkTempo]` 201805–201904)
| Visual | Campos | Configuração |
|---|---|---|
| 4 cartões | contagem de `Anl_R1Operadora[SkOperadora]` (Elegivel) · `[TR]` · `[Operadoras Críticas (IGR alto e TR baixa)]` · `[% Operadoras Críticas]` | 211 · 90,22% · 49 · 23,22% |
| Dispersão IGR × TR | X `Anl_R1Operadora[IGR]` (log), Y `[TRGeral]`, legenda `Quadrante`, valores `NomeExibicao`, tamanho `BenefMedio` | Linhas medianas X (13,8) e Y (91,1). Spearman ρ = −0,12 (p = 0,07) |
| Barras empilhadas: quadrante por segmento | `Segmento` × contagem, legenda `Quadrante` | Seguradora 44% críticas; Filantropia 0% |
| Tabela por quadrante | `NomeExibicao`, `Segmento`, `Quadrante`, `BenefMedio`, `IGR`, `TRGeral`, `Demandas`, `[Índice Combinado]` | Ordenada pelo índice; clique na dispersão ou nas barras filtra a tabela |

O índice combinado usa peso fixo 50/50 (o parâmetro `Peso IGR` existe no modelo, mas não é exibido); a robustez
(Spearman ≥ 0,92 entre 30/70 e 70/30) está no relatório técnico.

### 4 · Porte e Outliers
| Visual | Campos | Configuração |
|---|---|---|
| Tabela de correlações (mapa de calor) | `Anl_Correlacao`: `Par`, `Recorte`, `N`, `SpearmanRho`, `Forca`, `Significativo` | `N` e `SpearmanRho` sem resumir; cor de fundo divergente −1 (verde) · 0 (branco) · +1 (laranja) |
| Colunas: IGR da operadora típica por porte | `Anl_R2Operadora[PorteUltimoMes]` × mediana de `IGR` | Elegivel = Verdadeiro. 15,2 · 16,7 · 35,5 |
| Dispersão: funil | X `BenefMedio` (log), Y `IGR` (log, filtro IGR > 0), legenda `Funil`, valores `NomeExibicao` | 26 acima · 11 abaixo · 3 com IGR 0 fora da escala log |
| Tabela de outliers | `NomeExibicao`, `Segmento`, `Porte`, `Reclamacoes`, `Esperado`, `IGR`, `ZFunil` | OutlierConsistente = Verdadeiro; ordenada por z decrescente. SELECT 38,6 em 1º |

### 5 · Glossário
Tabela `Glossario` (55 termos: 43 medidas e 12 conceitos), sem relacionamentos, com `Termo` classificado por `Ordem`.
Colunas: Termo · Definição · Como é calculado · Unidade · Leitura · Observação; `ExpressaoDAX` na dica de ferramenta.
Segmentação por `Pasta`.

## Checklist de conferência
Valores esperados de cada medida, calculados de forma independente em Python: [`README.md`](README.md) (seção de
valores esperados). Todos conferiram no relatório montado.
