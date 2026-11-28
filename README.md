# MARSOCH — Machine Learning Repository to Social Histories

Base de referência para **classificar o perfil comunicativo de crianças com Transtorno do Espectro Autista (TEA)** e **especificar Histórias Sociais adequadas a esse perfil**. Ela integra dois instrumentos clínicos:

- **PROC**: Protocolo de Observação Comportamental (Zorzi & Hage, 2004), que avalia habilidades comunicativas, compreensão da linguagem e desenvolvimento cognitivo de crianças de 12 a 48 meses;
- **Communication Matrix** (Rowland), que classifica a comunicação expressiva em 7 níveis, do comportamento pré-intencional à linguagem.

A v2 acrescenta o **perfil sensorial**: os quadrantes de Dunn e a reatividade em 5 modalidades (DSM-5). Ela traz também a **especificação da História Social** (`hs_*`), que é o insumo do módulo generativo do PROTEA-M. A base é **agnóstica ao cenário**: descreve só a criança, e o cenário (enchente, incêndio, evacuação, ida ao médico…) é escolhido no módulo generativo. Até onde foi possível verificar, não existe na literatura outra base estruturada que integre o PROC à Communication Matrix e esteja organizada para aprendizado de máquina.

> **Status (v2.2.0):** 3.500 registros **sintéticos**. As regras de geração derivam da literatura e foram aplicadas computacionalmente. A revisão clínica pela **Fga. Alexssandra Katherine** está **pendente**. Valores, regras e pontuações podem mudar depois dela. A pontuação PROC segue a transcrição do formulário (pontos por item); a regra de soma de cada subseção e os itens incluídos na v2.1 ainda precisam ser conferidos com o livro do PROC (Zorzi & Hage, 2004).

## Conteúdo

| Arquivo | O que é |
|---|---|
| `marsoch.csv` | Modelo de domínio validado: os valores aceitos em cada coluna. **Fonte; não é alterado pelos scripts.** |
| `v2/marsoch_v2.csv` | **A base**: 3.500 registros com colunas numéricas (só `id` é texto); separador vírgula, UTF-8 |
| `v2/marsoch_v2_texto.xlsx` | A mesma base em **texto** (mesmas crianças e `id`s; cada código vira a categoria por extenso), em planilha Excel já separada em colunas, com cabeçalho congelado e filtro, para leitura humana e revisão clínica. A conversão é 1:1 e reversível (codebook, seção 1.1). Para ML, use o CSV numérico |
| `v2/codebook.md` | Dicionário de dados detalhado: cada variável, código, decisão, regra de geração e fonte científica; resultados de referência; mapeamentos em JSON |
| `gerar_marsoch_v2.py` | Gera `v2/marsoch_v2.csv`, `v2/marsoch_v2_texto.xlsx` e chama `codebook_v2.py` (somente biblioteca padrão; semente fixa 20261129, resultado idêntico byte a byte) |
| `gerar_marsoch.py` | Regras da v1: categorias dos itens, comportamentos da Matriz, contexto, oralidade por nível e tabela de cruzamento, **importados pela v2** (não apagar). Os itens e a pontuação PROC da v2.1 estão em `gerar_marsoch_v2.py` |
| `codebook_v2.py` | Escreve `v2/codebook.md` |
| `validar_marsoch_v2.py` | Integridade e modelos de referência; grava `validacao_v2.json` (requer `numpy`, `scipy`, `scikit-learn`) |
| `validacao_v2.json` | Resultado da última validação, lido pelo codebook |
| `requirements-validacao.txt` | Dependências da validação |

## Composição e balanceamento

- `nivel_matriz` 1–7: **500 registros por nível**.
- `fold` 1–5: 100 por nível em cada fold. `particao`: 2.800 treino / 700 teste (teste = fold 5).
- `subconjunto_binario == 1`: 375 registros de cada nível I–IV e todos os de V–VII, ou seja, **1.500 pré-simbólicos × 1.500 simbólicos**, balanceado também por fold.

## Tarefas

| Tarefa | Alvo | Linhas | Não use como entrada |
|---|---|---|---|
| Nível da Matriz (principal, ordinal) | `nivel_matriz` | todas | `alvo_binario`, `canal_comunicacao`, `proc_*`, `nivel_matriz_regra`, `hs_*`, `fold`, `particao`, `subconjunto_binario`, `id` |
| Pré-simbólico × simbólico (CEFC) | `alvo_binario` | `subconjunto_binario == 1` | as mesmas, e também `nivel_matriz` |
| Regressão da pontuação PROC | `proc_total` (ou uma área) | todas | os `proc_*` restantes, `nivel_matriz_regra`, alvos, `hs_*` |
| Canal de comunicação | `canal_comunicacao` | todas | `usa_oralidade`, `nivel_matriz`, `alvo_binario`, `proc_*`, `nivel_matriz_regra`, `hs_*` |

As tarefas de nível usam **83 variáveis de entrada**: demografia, habilidades dialógicas (incluindo intenção comunicativa), funções comunicativas, oralidade e meios de comunicação (gestos, vocalizações e meios verbais), 38 comportamentos, compreensão, manipulação, simbolismo, brinquedo, imitação gestual e sonora, sínteses do PROC, contexto e perfil sensorial. O codebook (seção 4) marca quais entradas determinam o nível e quais são irrelevantes (sexo, ambiente, parceiro e perfil sensorial). Essa marcação é uma referência verdadeira para avaliar explicações no CEFC.

As colunas `hs_*` não são entradas: elas são a **saída** que o módulo generativo usa (representação visual, quantidade de texto, ações por instrução, número de quadros, mediação do adulto, restrições auditiva, visual, tátil, vestibular e oral/olfativa, reforço de segurança e quadro de autorregulação). Elas são escritas de forma geral; o generativo aplica cada restrição aos estímulos do cenário escolhido (a restrição auditiva vale para a sirene da enchente e para o alarme de incêndio). O que depende da situação (os passos do cenário, os estímulos presentes, medos específicos da criança, quem a acompanha) não está na base: é parâmetro do generativo (codebook, seção 15). A avaliação clínica prevista na tese cobre só o cenário de inundação. Em produção, essas colunas são recalculadas a partir do nível previsto. Quando o CEFC retém a explicação (ABSTAIN), usa-se o formato conservador: o nível previsto menos 1, com todas as restrições sensoriais e mediação total. Detalhes nas seções 15 e 18 do codebook.

## Resultados de referência (validação cruzada pela coluna `fold`)

| Modelo | Acurácia, 7 níveis | Acurácia, binário |
|---|---|---|
| Gradient boosting (HistGB) | 0,950 | 0,986 |
| Regressão logística | 0,949 | 0,992 |
| SVM RBF (tese) | 0,945 | 0,991 |
| Random forest | 0,938 | 0,981 |
| Ensemble de ELM (tese) | 0,929 | 0,990 |
| Árvore de decisão (tese) | 0,883 | 0,970 |
| kNN k=7 (tese) | 0,838 | 0,976 |

Os erros na tarefa de 7 níveis ficam entre níveis vizinhos (kappa ponderado quadrático ≥ 0,98). Na tarefa binária, todos os modelos ficam entre 0,970 e 0,992. A integridade foi verificada: 0 células vazias, 0 perfis duplicados e 0 violações das regras de coerência.

## Como reproduzir

```bash
python gerar_marsoch_v2.py                               # gera v2/marsoch_v2.csv, v2/marsoch_v2_texto.xlsx e v2/codebook.md
pip install -r requirements-validacao.txt
python -X utf8 validar_marsoch_v2.py                     # gera validacao_v2.json
python gerar_marsoch_v2.py                               # (opcional) regenera o codebook com os resultados
```

## Histórico

- **v2.2.0 (2026-11-28):** nova coluna `hs_restricao_oral` (cheiros e sabores do cenário, para `reat_oral` = hiper-reativo); reforço de segurança vale também para situações de rotina ("comportamento seguro ou esperado"); codebook lista os parâmetros de cenário que o generativo deve receber. Demais valores idênticos aos da v2.1. Base oficial.
- **v2.1.0 (2026-11-28):** pontuação PROC por item conforme o formulário (70/60/70); itens do PROC incluídos: intenção comunicativa, imitação gestual e sonora, enunciados de duas palavras; gestos e vocalizações em colunas separadas; compreensão verbal com ordens de uma ação com e sem gestos; especificação `hs_*` agnóstica ao cenário.
- **v2.0.0 (2026-11-28):** 3.500 registros; perfil sensorial; especificação `hs_*`; alvos de 7 níveis e binário; codebook com fontes; pontuação PROC aproximada.
- **v1.0.0 (2026-11-28):** 200 registros, sem perfil sensorial. Substituída pela v2 e removida; pode ser regenerada com `python gerar_marsoch.py`.

## Como citar

Souza, D. M. *MARSOCH: base de referência para classificação do perfil comunicativo de crianças com TEA integrando PROC e Communication Matrix* (v2.2.0). Tese de doutorado, PPGEC/UPE, 2027.
