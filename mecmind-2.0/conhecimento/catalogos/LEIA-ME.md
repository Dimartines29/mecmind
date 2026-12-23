# Catálogos

| Arquivo | Itens | Observação |
|---|---|---|
| `barras-redondas.csv` | 38 | 1/4" a 12". Só polegada: **faltam bitolas métricas de trefilado** |
| `chapas.csv` | 35 | nº 16 a 6 1/2" |
| `tubos.csv` | 233 | Ø12,7 a 203,2 mm, parede até 4,75 mm. **Falta tubo mecânico** (parede grossa, para usinar) |

O peso não fica no catálogo: é calculado pela geometria e pela densidade do material. O catálogo de tubos do v1 trazia
uma coluna "kg/m" que na verdade era kg por barra de 6 m (erro de 6 vezes), com três valores fora da curva
(48,30x2,65; 44,45x2,65; 127,00x3,35).

Para adicionar o catálogo de um fornecedor, siga as mesmas colunas e guarde o arquivo original dele junto.
Modelo de estoque para importar: `estoque-modelo.csv`.
