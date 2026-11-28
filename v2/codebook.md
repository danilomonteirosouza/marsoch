# MARSOCH v2.2.1 — Codebook

**MARSOCH** (*Machine Learning Repository to Social Histories*) é a base de dados do framework **PROTEA-M**. Esta versão integra três referências clínicas numa única tabela pronta para aprendizado de máquina:
1. **PROC**, Protocolo de Observação Comportamental [Zorzi2004; Hage2012], que avalia habilidades comunicativas, compreensão da linguagem oral e aspectos cognitivos de crianças de 12 a 48 meses;
2. **Communication Matrix** [Rowland2010; Rowland2011], que classifica a comunicação expressiva em 7 níveis;
3. **Perfil sensorial**, no modelo de quadrantes de Dunn [Dunn1997; Dunn2002; Dunn2014], com a reatividade por modalidade sensorial (critério B4 do DSM-5) [DSM5].

A base atende três usos do PROTEA-M:

| Uso | O que a base fornece |
|---|---|
| **Módulo preditivo** | Entradas estruturadas e interpretáveis e o alvo `nivel_matriz` (1–7, balanceado), para os modelos da tese (ELM, ensemble de ELM, SVM, kNN, árvore de decisão) e outros |
| **CEFC** (artigo IEEE Access) [CEFC] | O alvo binário `alvo_binario` (pré-simbólico × simbólico), um subconjunto binário exatamente balanceado, variáveis com nome clínico para as explicações e a relevância verdadeira de cada variável, conhecida pelo mecanismo gerador |
| **Módulo generativo** | A especificação de adaptação da História Social (`hs_*`) e o canal de comunicação, derivados do nível, da compreensão e do perfil sensorial. É o contrato entre os dois módulos |

> **Status da revisão clínica:** as regras, os valores e as pontuações foram derivados da literatura e aplicados computacionalmente. A revisão pela **Fga. Alexssandra Katherine** está **pendente**, e as decisões podem mudar depois dela. Todos os registros são **sintéticos**: nenhum dado pessoal real.

## Sumário

- 1. Arquivo e formato
- 2. Decisões de projeto (resumo)
- 3. Alvos
- 4. Tarefas de aprendizado e colunas permitidas
- 5. Variáveis de entrada: demografia
- 6. Variáveis de entrada: habilidades dialógicas (PROC)
- 7. Variáveis de entrada: funções comunicativas (PROC)
- 8. Variáveis de entrada: meios de comunicação e oralidade
- 9. Variáveis de entrada: comportamentos comunicativos (Matriz)
- 10. Variáveis de entrada: simbolismo, compreensão e cognição (PROC)
- 11. Variáveis de entrada: sínteses qualitativas do PROC
- 12. Variáveis de entrada: contexto
- 13. Variáveis de entrada: perfil sensorial
- 14. Colunas derivadas: pontuação PROC e nível pela regra
- 15. Especificação da História Social (`hs_*`)
- 16. Partições e balanceamento
- 17. Mecanismo gerador
- 18. Uso com os modelos da tese e com o CEFC
- 19. Resultados de referência
- 20. Limitações
- 21. Referências
- Apêndice A. Mapeamentos em JSON

## 1. Arquivo e formato

- Arquivo: `marsoch_v2.csv`. CSV com separador **vírgula**, UTF-8 sem BOM, cabeçalho na 1ª linha.
- **3500 linhas** (uma criança sintética por linha) e **105 colunas**.
- Todas as colunas são **numéricas inteiras**, exceto `id`. O significado de cada código está neste codebook e no Apêndice A.
- Sem valores ausentes. Quando um campo não se aplica à criança (por exemplo, meio oral de uma criança que não fala), o valor é o código 0 = "não se aplica".
- Gerado por `dados/marsoch/gerar_marsoch_v2.py` (biblioteca padrão do Python), com semente **20261129**. A execução é determinística: gera o mesmo arquivo byte a byte.
- Os itens e a pontuação PROC da v2.1 estão em `gerar_marsoch_v2.py` (seção 14). De `dados/marsoch/gerar_marsoch.py` (v1) são reaproveitados as categorias dos itens, os comportamentos da Matriz, o contexto, a oralidade por nível e a tabela de cruzamento.
- **A base é agnóstica ao cenário.** Ela descreve só a criança: perfil comunicativo, perfil sensorial e o formato de História Social adequado a ela. O cenário (enchente, incêndio, deslizamento, ida ao médico…) é escolhido no módulo generativo, que aplica as restrições `hs_*` aos estímulos daquele cenário.

### 1.1 Versão textual (`marsoch_v2_texto.xlsx`)

- Mesmas **3500 crianças**, mesmos `id`s e mesma ordem de `marsoch_v2.csv`, com cada código substituído pelo texto correspondente do dicionário deste codebook (Apêndice A). Planilha Excel com uma aba, **64 colunas**, já separada em colunas: cabeçalho em negrito, 1ª linha e coluna `ID` congeladas, filtro em todas as colunas e larguras ajustadas. Idade, pontuações PROC e fold são células numéricas.
- Serve para leitura humana e para a revisão clínica. **Para treinar modelos, use `marsoch_v2.csv`**: os scripts e o módulo preditivo leem CSV.
- Gerada pelo próprio `gerar_marsoch_v2.py`, só com a biblioteca padrão do Python (sem dependências) e com resultado idêntico byte a byte a cada execução.
- Os cabeçalhos seguem os nomes do `marsoch.csv`, com a grafia corrigida (ex.: "response ao interlocutor" → "Responde ao interlocutor"; "lingaguem" → "linguagem"). Os valores usam a mesma grafia corrigida das listas de categorias.
- Correspondência com a versão numérica:
  - itens ordinais (habilidades dialógicas, funções, gestos, vocalizações, compreensão, manipulação, simbolismo, brinquedo, imitação, sínteses do PROC, suporte): o código *k* vira a *k*-ésima categoria (contando de 0);
  - one-hot (`ambiente_*`, `parceiro_*`): uma única coluna com o valor marcado;
  - multi-hot (`comp_01`…`comp_38`): uma coluna "Descrição do comportamento" com os comportamentos presentes separados por " | " ("nenhum registrado" se nenhum);
  - `sexo_f`: masculino/feminino; `usa_oralidade` e `subconjunto_binario`: não/sim; nível em algarismos romanos mais uma coluna com o nome do nível;
  - perfil sensorial: "desempenho típico", "diferença provável", "diferença definitiva" e "hiporreativo", "típico", "hiper-reativo";
  - `hs_*`: a instrução por extenso (seção 15); restrições com 0 aparecem como "não se aplica".
- Pontuações PROC, idade e fold continuam numéricas. A única coluna que não existe na versão numérica é "Nome do nível da Matriz", para facilitar a leitura.
- A conversão é 1:1 e reversível: decodificar o texto de volta reproduz `marsoch_v2.csv` sem nenhuma diferença.

## 2. Decisões de projeto (resumo)

| # | Decisão | Justificativa | Fonte |
|---|---|---|---|
| 1 | Alvo principal = nível da Communication Matrix (1–7) | É o perfil comunicativo expressivo, num instrumento consolidado de 7 níveis ordenados | Rowland2010; Rowland2011 |
| 2 | Alvo binário = pré-simbólico (I–IV) × simbólico (V–VII) | A própria Matriz separa os níveis em pré-simbólicos (sem símbolos) e simbólicos. O CEFC opera com classificação binária | Rowland2011; CEFC |
| 3 | 500 registros por nível (total 3500) | 7 classes exatamente balanceadas; volume suficiente para o protocolo do CEFC (30% treino / 50% calibração / 20% teste, certificação com n mínimo de 19 a 29) | CEFC |
| 4 | Subconjunto binário balanceado (1.500 × 1.500) | 4 níveis pré-simbólicos contra 3 simbólicos dariam 57/43 na base inteira. Sorteando 375 por nível I–IV, estratificados por fold, as duas classes ficam iguais | — |
| 5 | Idade 12–48 meses; mínimo de 18 m no nível VI e 24 m no nível VII | Faixa de aplicação do PROC; idades típicas de surgimento dos níveis da Matriz. No TEA há atraso, então níveis baixos aparecem em qualquer idade | Hage2012; MatrixProfile |
| 6 | Sexo ≈ 4:1 (80% M / 20% F) em todos os níveis | Proporção observada no TEA | Maenner2023 |
| 7 | Probabilidade de usar fala por nível: 0 / 0 / 0 / 10 / 40 / 70 / 85% | Parte das crianças com TEA permanece minimamente verbal e se comunica por sinais, pictogramas ou escrita | Tager2013; Rowland2011 |
| 8 | Representação estruturada: ordinal + one-hot + multi-hot, sem embeddings de texto | Campos fechados e limpos (3–8 categorias), muitas escalas com ordem; com 200 a 3.500 registros, codificações simples e preservação da ordem superam embeddings | Grinsztajn2022; Shi2021; Pargent2022; Cerda2018 |
| 9 | Alvo tratado como ordinal (métricas: kappa ponderado quadrático e erro absoluto médio, além de acurácia) | Errar o nível por 1 é menos grave que errar por 5 | Frank2001; Gutierrez2016 |
| 10 | Perfil sensorial pelo modelo de quadrantes de Dunn + reatividade por modalidade | O PROC e a Matriz não avaliam processamento sensorial, mas a história precisa evitar gatilhos sensoriais (sons altos, luzes, contato, movimento), seja qual for o cenário | Dunn1997; Dunn2002; Dunn2014; DSM5 |
| 11 | Perfil sensorial independente do nível comunicativo | Os sintomas sensoriais no TEA são frequentes em toda a faixa de gravidade; o perfil sensorial é insumo do generativo, não preditor do nível | BenSasson2009; Tomchek2007 |
| 12 | Especificação `hs_*` derivada por regras, não aprendida | Traduz o perfil em decisões de formato da história (imagem, texto, nº de quadros, restrições sensoriais), seguindo os critérios de Carol Gray e guias de design amigável ao autismo | Gray2015; Aspect2025; Rowland2011 |
| 13 | Pontuação PROC por item conforme o formulário (70/60/70 = 200) | Pontos de cada categoria transcritos do formulário do PROC; máximos por área confirmados no artigo de valores de referência. A regra de cada subseção (soma, nível mais alto ou acumulada) foi escolhida por ser a única que reproduz o máximo impresso | Zorzi2004; Barroso2012; Hage2012 |
| 14 | Itens do PROC ausentes no `marsoch.csv` foram incluídos: intenção comunicativa, imitação gestual e sonora, enunciados de duas palavras; gestos e vocalizações em colunas separadas | Sem eles a pontuação não chega aos máximos do PROC (a imitação vale 20 dos 70 pontos cognitivos). A grafia e a estrutura seguem o formulário | Zorzi2004; Barroso2012 |
| 15 | Base agnóstica ao cenário | O perfil da criança não depende do desastre ou da situação. O cenário é parâmetro do módulo generativo, e as instruções `hs_*` são escritas de forma geral, com exemplos | Gray2015 |
| 16 | Faixas do cruzamento estendidas para 0–200 | A tabela original vai de 10 a 150. Converter pontuação em categoria exige faixas sem lacunas: 0–20 → I e 121–200 → VII (VII é o teto da Matriz) | Cruzamento |
| 17 | Modelo gerador de resposta graduada (Samejima) | Itens ordinais respondem a um traço latente, o nível comunicativo, com limiares por categoria: modelo clássico de teoria de resposta ao item para escalas ordenadas | Samejima1969 |
| 18 | Folds 1–5 estratificados; teste = fold 5 | Protocolo reproduzível e comparável entre modelos | Gebru2021 |

## 3. Alvos

### 3.1 `nivel_matriz`: alvo principal (ordinal, 1–7)

Nível de comunicação expressiva da Communication Matrix [Rowland2011]. É o nível usado para **gerar** o perfil, portanto o rótulo verdadeiro do mecanismo gerador.

| Código | Nível | Definição (Rowland) | Idade típica de surgimento | Idade na base (mín / média / máx, meses) | Registros |
|---|---|---|---|---|---|
| 1 | Comportamento pré-intencional | o comportamento expressa um estado (conforto, desconforto, fome) e não é dirigido a alguém; o adulto interpreta | 0–3 m | 12 / 30.1 / 48 | 500 |
| 2 | Comportamento intencional | o comportamento é intencional para agir sobre o ambiente, mas ainda não para se comunicar com alguém; o adulto interpreta a intenção | 3–8 m | 12 / 29.9 / 48 | 500 |
| 3 | Comunicação não convencional | comunicação intencional por gestos e vocalizações pré-simbólicos que não são socialmente convencionados (puxar a mão, empurrar) | 6–12 m | 12 / 30.2 / 48 | 500 |
| 4 | Comunicação convencional | gestos pré-simbólicos socialmente reconhecidos: apontar, acenar, balançar a cabeça, mostrar objetos | 12–18 m | 12 / 29.9 / 48 | 500 |
| 5 | Símbolos concretos | símbolos que se parecem com o que representam: fotos, objetos, pantomima, sons imitativos; usados isoladamente | 12–24 m | 12 / 29.4 / 48 | 500 |
| 6 | Símbolos abstratos | símbolos sem semelhança física com o referente: palavra falada, sinal manual, palavra escrita, pictograma abstrato; usados um de cada vez | 18–24 m | 18 / 33.0 / 48 | 500 |
| 7 | Linguagem | combina 2 ou 3 símbolos (concretos ou abstratos) com ordem que altera o significado | 24+ m | 24 / 35.6 / 48 | 500 |

Os níveis IV a VI podem coexistir na mesma criança [Rowland2011]. A base registra o nível predominante.

### 3.2 `alvo_binario`: alvo para o CEFC (0/1)

| Código | Classe | Níveis | Registros na base inteira | Registros no `subconjunto_binario` |
|---|---|---|---|---|
| 0 | pré-simbólico | I–IV | 2000 | 1500 |
| 1 | simbólico | V–VII | 1500 | 1500 |

A separação pré-simbólico × simbólico é a fronteira conceitual central da Matriz [Rowland2011]. Para o protagonista da história, ela muda tudo: crianças pré-simbólicas precisam de fotos reais e de objetos de referência; crianças simbólicas compreendem pictogramas e palavras. **Para tarefas binárias balanceadas, filtre `subconjunto_binario == 1`.**

### 3.3 `canal_comunicacao`: canal expressivo predominante (derivado, 0–4)

| Código | Canal | Regra | Registros |
|---|---|---|---|
| 0 | corporal/gestual não simbólico | nível I–III e não usa fala | 1500 |
| 1 | gestos convencionais e vocalizações | nível IV e não usa fala | 449 |
| 2 | símbolos concretos (fotos, objetos, pantomima) | nível V e não usa fala | 289 |
| 3 | símbolos abstratos sem fala (pictogramas, sinais, escrita) | nível VI–VII e não usa fala | 224 |
| 4 | fala | usa fala (`usa_oralidade = 1`) | 1038 |

Informa ao módulo generativo **por qual canal** a criança se expressa e, portanto, que tipo de resposta a história pode pedir. Deriva diretamente do nível e de `usa_oralidade`: não use essas colunas como entrada se `canal_comunicacao` for o alvo.

## 4. Tarefas de aprendizado e colunas permitidas

| Tarefa | Alvo | Filtro de linhas | **Não use como entrada** |
|---|---|---|---|
| Classificação ordinal de 7 níveis (principal) | `nivel_matriz` | todas | `alvo_binario`, `canal_comunicacao`, `proc_*`, `hs_*`, `fold`, `subconjunto_binario`, `id` |
| Classificação binária (CEFC) | `alvo_binario` | `subconjunto_binario == 1` | idem, e também `nivel_matriz` |
| Regressão da pontuação PROC | `proc_total` (ou uma das 3 áreas) | todas | `proc_*` restantes, alvos, `hs_*` |
| Canal de comunicação | `canal_comunicacao` | todas | `usa_oralidade`, `nivel_matriz`, `alvo_binario`, `proc_*`, `hs_*` |

Para as tarefas de nível, as **83 variáveis de entrada** são: demografia, habilidades dialógicas, funções comunicativas, oralidade e meios, comportamentos, simbolismo, compreensão e cognição, sínteses do PROC, contexto e perfil sensorial (seções 5–13).

**Relevância verdadeira (mecanismo gerador).** As variáveis marcadas como *relevantes* nas seções 5–13 são geradas a partir do nível latente. As marcadas como *irrelevantes* (sexo, ambiente, parceiro e todo o perfil sensorial) são independentes do nível. Isso serve de referência objetiva para avaliar explicações, por exemplo com o critério de sobreposição com a verdade do CEFC (`SyntheticGroundTruthCriterion`): um bom explicador não deveria colocar variáveis irrelevantes entre as mais importantes. `idade_meses` tem relevância **fraca**: só restringe o mínimo dos níveis VI e VII e o avanço dentro do nível VII.

## 5. Variáveis de entrada: demografia

#### `idade_meses`

Idade em meses, inteiro de 12 a 48 (a faixa do PROC [Hage2012]). Sorteada de forma uniforme entre a idade mínima do nível (12 meses nos níveis I–V, 18 no VI, 24 no VII [MatrixProfile]) e 48. No nível VII, crianças mais velhas tendem a estar mais adiantadas (ver seção 17). Relevância verdadeira: **fraca**.

| Nível | mín | média | máx |
|---|---|---|---|
| 1 | 12 | 30.1 | 48 |
| 2 | 12 | 29.9 | 48 |
| 3 | 12 | 30.2 | 48 |
| 4 | 12 | 29.9 | 48 |
| 5 | 12 | 29.4 | 48 |
| 6 | 18 | 33.0 | 48 |
| 7 | 24 | 35.6 | 48 |

#### `sexo_f`

0 = masculino, 1 = feminino. 700 meninas (20.0%), exatamente 20% em cada nível, refletindo a proporção ≈ 4:1 do TEA [Maenner2023]. Relevância verdadeira: **irrelevante**.

## 6. Variáveis de entrada: habilidades dialógicas (PROC)

Bloco **1a, habilidades dialógicas**, do PROC (área expressiva, máximo 20) [Zorzi2004; Barroso2012]. Escala de frequência observada durante a sessão: 0 = ausente, 1 = presente raramente, 2 = presente frequentemente (0 / 2 / 4 pontos). O nome original da coluna em `marsoch.csv` aparece entre parênteses. `intencao_comunicativa` é item do PROC que **não estava** no `marsoch.csv` e foi incluído na v2.1: ausente no nível I (pré-intencional) e presente a partir do nível III.

#### `intencao_comunicativa`

(`Intenção comunicativa`). Limiares de geração (em unidades de nível latente): [2.6, 4.0].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004]; domínio [Dominio].
- Pontos PROC por código: 0, 2, 4.
- Regra de pontuação: pontos da categoria marcada; os itens da subseção são somados.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausente | 925 (26.4%) | 500 | 425 | 0 | 0 | 0 | 0 | 0 |
| 1 | presente raramente | 809 (23.1%) | 0 | 75 | 483 | 235 | 16 | 0 | 0 |
| 2 | presente frequentemente | 1766 (50.5%) | 0 | 0 | 17 | 265 | 484 | 500 | 500 |

#### `inicia_interacao`

(`inicia a conversação/interação`). Limiares de geração (em unidades de nível latente): [2.6, 5.2].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004]; domínio [Dominio].
- Pontos PROC por código: 0, 2, 4.
- Regra de pontuação: pontos da categoria marcada; os itens da subseção são somados.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausente | 1049 (30.0%) | 500 | 438 | 111 | 0 | 0 | 0 | 0 |
| 1 | presente raramente | 1300 (37.1%) | 0 | 62 | 389 | 492 | 326 | 30 | 1 |
| 2 | presente frequentemente | 1151 (32.9%) | 0 | 0 | 0 | 8 | 174 | 470 | 499 |

#### `responde_interlocutor`

(`response ao interlocutor`). Limiares de geração (em unidades de nível latente): [1.6, 3.7].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004]; domínio [Dominio].
- Pontos PROC por código: 0, 2, 4.
- Regra de pontuação: pontos da categoria marcada; os itens da subseção são somados.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausente | 551 (15.7%) | 430 | 120 | 1 | 0 | 0 | 0 | 0 |
| 1 | presente raramente | 1046 (29.9%) | 70 | 380 | 448 | 143 | 5 | 0 | 0 |
| 2 | presente frequentemente | 1903 (54.4%) | 0 | 0 | 51 | 357 | 495 | 500 | 500 |

#### `aguarda_turno`

(`Aguarda seu turno`). Limiares de geração (em unidades de nível latente): [3.6, 6.6].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004]; domínio [Dominio].
- Pontos PROC por código: 0, 2, 4.
- Regra de pontuação: pontos da categoria marcada; os itens da subseção são somados.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausente | 1549 (44.3%) | 500 | 498 | 439 | 110 | 2 | 0 | 0 |
| 1 | presente raramente | 1474 (42.1%) | 0 | 2 | 61 | 390 | 498 | 434 | 89 |
| 2 | presente frequentemente | 477 (13.6%) | 0 | 0 | 0 | 0 | 0 | 66 | 411 |

#### `participa_atividade`

(`Participa ativamente da atividade`). Limiares de geração (em unidades de nível latente): [1.6, 3.7].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004]; domínio [Dominio].
- Pontos PROC por código: 0, 2, 4.
- Regra de pontuação: pontos da categoria marcada; os itens da subseção são somados.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausente | 567 (16.2%) | 438 | 126 | 3 | 0 | 0 | 0 | 0 |
| 1 | presente raramente | 1008 (28.8%) | 62 | 373 | 435 | 135 | 3 | 0 | 0 |
| 2 | presente frequentemente | 1925 (55.0%) | 0 | 1 | 62 | 365 | 497 | 500 | 500 |

## 7. Variáveis de entrada: funções comunicativas (PROC)

Funções comunicativas do PROC [Zorzi2004]: com que finalidade a criança se comunica. A ordem de surgimento segue o desenvolvimento pragmático. Primeiro vêm as funções instrumental (obter) e de protesto (recusar), que correspondem às razões "recusar" e "obter" da Matriz [Rowland2011]. Depois a interativa (social). Por fim, as simbólicas: nomeação, informativa, heurística (perguntar) e narrativa. Mesma escala 0/1/2. Bloco **1b** do PROC, máximo 15: 0 / 1 / 2 pontos por função e 0 / 1 / 3 na narrativa [Barroso2012].

#### `funcao_instrumental`

(`Instrumental`). Limiares de geração: [1.4, 2.5].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004]; Matriz [Rowland2011].
- Pontos PROC por código: 0, 1, 2.
- Regra de pontuação: pontos da categoria marcada; os itens da subseção são somados.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausente | 454 (13.0%) | 379 | 74 | 1 | 0 | 0 | 0 | 0 |
| 1 | presente raramente | 537 (15.3%) | 119 | 343 | 74 | 1 | 0 | 0 | 0 |
| 2 | presente frequentemente | 2509 (71.7%) | 2 | 83 | 425 | 499 | 500 | 500 | 500 |

#### `funcao_protesto`

(`Protesto`). Limiares de geração: [1.4, 2.5].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004]; Matriz [Rowland2011].
- Pontos PROC por código: 0, 1, 2.
- Regra de pontuação: pontos da categoria marcada; os itens da subseção são somados.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausente | 449 (12.8%) | 380 | 69 | 0 | 0 | 0 | 0 | 0 |
| 1 | presente raramente | 554 (15.8%) | 116 | 337 | 100 | 1 | 0 | 0 | 0 |
| 2 | presente frequentemente | 2497 (71.3%) | 4 | 94 | 400 | 499 | 500 | 500 | 500 |

#### `funcao_interativa`

(`Interativa`). Limiares de geração: [2.6, 5.0].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004]; Matriz [Rowland2011].
- Pontos PROC por código: 0, 1, 2.
- Regra de pontuação: pontos da categoria marcada; os itens da subseção são somados.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausente | 1037 (29.6%) | 499 | 433 | 103 | 2 | 0 | 0 | 0 |
| 1 | presente raramente | 1230 (35.1%) | 1 | 67 | 397 | 485 | 263 | 17 | 0 |
| 2 | presente frequentemente | 1233 (35.2%) | 0 | 0 | 0 | 13 | 237 | 483 | 500 |

#### `funcao_nomeacao`

(`Nomeação`). Limiares de geração: [5.2, 6.9].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004]; Matriz [Rowland2011].
- Pontos PROC por código: 0, 1, 2.
- Regra de pontuação: pontos da categoria marcada; os itens da subseção são somados.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausente | 2339 (66.8%) | 500 | 500 | 500 | 497 | 311 | 30 | 1 |
| 1 | presente raramente | 798 (22.8%) | 0 | 0 | 0 | 3 | 189 | 452 | 154 |
| 2 | presente frequentemente | 363 (10.4%) | 0 | 0 | 0 | 0 | 0 | 18 | 345 |

#### `funcao_informativa`

(`Informativa`). Limiares de geração: [6.4, 8.0].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004]; Matriz [Rowland2011].
- Pontos PROC por código: 0, 1, 2.
- Regra de pontuação: pontos da categoria marcada; os itens da subseção são somados.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausente | 2934 (83.8%) | 500 | 500 | 500 | 500 | 499 | 383 | 52 |
| 1 | presente raramente | 465 (13.3%) | 0 | 0 | 0 | 0 | 1 | 117 | 347 |
| 2 | presente frequentemente | 101 (2.9%) | 0 | 0 | 0 | 0 | 0 | 0 | 101 |

#### `funcao_heuristica`

(`Heurística`). Limiares de geração: [6.8, 8.6].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004]; Matriz [Rowland2011].
- Pontos PROC por código: 0, 1, 2.
- Regra de pontuação: pontos da categoria marcada; os itens da subseção são somados.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausente | 3066 (87.6%) | 500 | 500 | 500 | 500 | 500 | 450 | 116 |
| 1 | presente raramente | 401 (11.5%) | 0 | 0 | 0 | 0 | 0 | 50 | 351 |
| 2 | presente frequentemente | 33 (0.9%) | 0 | 0 | 0 | 0 | 0 | 0 | 33 |

#### `funcao_narrativa`

(`Narrativa`). Limiares de geração: [7.8, 9.2].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004]; Matriz [Rowland2011].
- Pontos PROC por código: 0, 1, 3.
- Regra de pontuação: pontos da categoria marcada; os itens da subseção são somados.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausente | 3362 (96.1%) | 500 | 500 | 500 | 500 | 500 | 500 | 362 |
| 1 | presente raramente | 132 (3.8%) | 0 | 0 | 0 | 0 | 0 | 0 | 132 |
| 2 | presente frequentemente | 6 (0.2%) | 0 | 0 | 0 | 0 | 0 | 0 | 6 |

## 8. Variáveis de entrada: meios de comunicação e oralidade

#### `usa_oralidade`

0 = não usa fala, 1 = usa fala (palavras ou frases). Sorteada com probabilidade 0 / 0 / 0 / 10 / 40 / 70 / 85% nos níveis I a VII [Tager2013; Rowland2011]. Relevância: **relevante**. Coerência imposta: sem fala → `meio_com_oralidade = 0` e `contextualizacao_linguagem = 0`, nenhuma síntese expressiva verbal e nenhum relato verbal no brincar.

| Nível | % que usa fala |
|---|---|
| 1 | 0.0% |
| 2 | 0.0% |
| 3 | 0.0% |
| 4 | 10.2% |
| 5 | 42.2% |
| 6 | 69.2% |
| 7 | 86.0% |

#### Bloco 1c do PROC: meios de comunicação (máximo 20)

No PROC os meios **sem oralidade** são duas colunas (gestos e vocalizações) e os **verbais**, uma terceira [Zorzi2004; Barroso2012]. Na v2.1 gestos e vocalizações viraram duas colunas ordinais (no `marsoch.csv` eram uma escolha única). Pontuação do bloco: gestos (até 5) + verbais (até 15) se a criança fala, ou gestos + vocalizações (até 2) se não fala, o que reproduz os máximos do formulário (7 sem fala, 20 com fala). Coerência imposta: nível I sem gestos comunicativos; nível IV com pelo menos gestos convencionais, que definem esse nível na Matriz [Rowland2011].

#### `gestos`

(`Meios de comunicação: gestos`). Limiares de geração: [1.4, 3.3, 4.7].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004; Barroso2012]; Matriz [Rowland2011].
- Pontos PROC por código: 0, 1, 2, 5.
- Regra de pontuação: pontos do nível mais alto atingido.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausência de gestos comunicativos | 561 (16.0%) | 500 | 58 | 3 | 0 | 0 | 0 | 0 |
| 1 | gestos não simbólicos elementares (pegar na mão e levar, cutucar, puxar) | 782 (22.3%) | 0 | 437 | 345 | 0 | 0 | 0 | 0 |
| 2 | gestos não simbólicos convencionais (apontar, negar com a cabeça, chamar com a mão) | 755 (21.6%) | 0 | 5 | 152 | 454 | 142 | 2 | 0 |
| 3 | gestos simbólicos | 1402 (40.1%) | 0 | 0 | 0 | 46 | 358 | 498 | 500 |

#### `vocalizacoes`

(`Meios de comunicação: vocalizações`). Limiares de geração: [0.8, 3.0].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004; Barroso2012]; Matriz [Rowland2011].
- Pontos PROC por código: 0, 1, 2.
- Regra de pontuação: pontos do nível mais alto atingido.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ausência de vocalizações | 182 (5.2%) | 172 | 10 | 0 | 0 | 0 | 0 | 0 |
| 1 | somente vocalizações não articuladas | 1062 (30.3%) | 328 | 479 | 240 | 15 | 0 | 0 | 0 |
| 2 | vocalizações não articuladas e articuladas com entonação da língua (jargão) | 2256 (64.5%) | 0 | 11 | 260 | 485 | 500 | 500 | 500 |

#### `meio_com_oralidade`

Meio de comunicação **com oralidade** (PROC, `MeiosDeComunicaçãoComOralidade`). Ordinal: de palavras isoladas até relato de experiências não imediatas. 0 = não se aplica (sem fala). "Enunciados de duas palavras" é categoria do PROC que não estava no `marsoch.csv` e foi incluída na v2.1. Pontos (nível mais alto): 7 / 7 / 9 / 11 / 13 / 15. Limiares de geração para quem fala: [6.0, 6.9, 7.6, 8.4, 9.1].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004; Barroso2012].
- Pontos PROC por código: 0, 7, 7, 9, 11, 13, 15.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | não se aplica | 2462 (70.3%) | 500 | 500 | 500 | 449 | 289 | 154 | 70 |
| 1 | palavras isoladas contextuais | 451 (12.9%) | 0 | 0 | 0 | 51 | 205 | 176 | 19 |
| 2 | palavras isoladas referenciais | 262 (7.5%) | 0 | 0 | 0 | 0 | 5 | 158 | 99 |
| 3 | enunciados de duas palavras | 167 (4.8%) | 0 | 0 | 0 | 0 | 1 | 11 | 155 |
| 4 | frases telegráficas com 3 ou mais palavras de categorias diferentes | 109 (3.1%) | 0 | 0 | 0 | 0 | 0 | 1 | 108 |
| 5 | relato de experiências imediatas com frases com 5/6 palavras sem omissões de elementos | 36 (1.0%) | 0 | 0 | 0 | 0 | 0 | 0 | 36 |
| 6 | relato verbal de experiências não imediatas | 13 (0.4%) | 0 | 0 | 0 | 0 | 0 | 0 | 13 |

#### `contextualizacao_linguagem`

Bloco **1d**, níveis de contextualização da linguagem (máximo 15): a fala se refere só ao imediato, ao passado/futuro imediato ou a eventos distantes. 0 = não se aplica. Limiares: [7.2, 8.9].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004; Barroso2012].
- Pontos PROC por código: 0, 5, 10, 15.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | não se aplica | 2462 (70.3%) | 500 | 500 | 500 | 449 | 289 | 154 | 70 |
| 1 | linguagem refere-se somente a situações imediatas e concretas | 797 (22.8%) | 0 | 0 | 0 | 51 | 211 | 345 | 190 |
| 2 | linguagem descreve a ação que está sendo realizada e faz referências ao passado e/ou futuro imediato sem ultrapassar o contexto imediato | 223 (6.4%) | 0 | 0 | 0 | 0 | 0 | 1 | 222 |
| 3 | linguagem vai além da situação imediata, referindo-se a eventos mais distantes no tempo | 18 (0.5%) | 0 | 0 | 0 | 0 | 0 | 0 | 18 |

## 9. Variáveis de entrada: comportamentos comunicativos (Matriz)

`comp_01` … `comp_38`: **multi-hot** (1 = a criança apresenta o comportamento). Cada criança tem de 1 a 3 comportamentos predominantes, sorteados entre os plausíveis para o seu nível. A lista vem do domínio validado [Dominio] e corresponde às categorias de comportamento da Communication Matrix [Rowland2011]: movimentos corporais, sons iniciais, expressões faciais, olhar, gestos simples, gestos convencionais, símbolos concretos, símbolos abstratos e linguagem. "Palavra em braille" foi **excluída**: o escopo do PROTEA-M não inclui crianças com deficiência visual. "Palavra falada" exige `usa_oralidade = 1`. Comportamentos simbólicos não orais (pictograma, sinal, escrita) têm peso maior para crianças sem fala. Relevância: **relevante**.

| Coluna | Comportamento | Níveis plausíveis | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|---|
| `comp_01` | chorar, gritar e empurrar | 1–3 | 320 | 197 | 80 | 43 | 0 | 0 | 0 | 0 |
| `comp_02` | movimentos de braços (empurrar, arremessar para longe) | 1–3 | 320 | 186 | 87 | 47 | 0 | 0 | 0 | 0 |
| `comp_03` | movimentos de cabeça (virar a cabeça para o lado, puxar a cabeça para trás) | 1–3 | 314 | 189 | 79 | 46 | 0 | 0 | 0 | 0 |
| `comp_04` | afastar-se da pessoa ou do objeto | 1–3 | 324 | 192 | 84 | 48 | 0 | 0 | 0 | 0 |
| `comp_05` | sorriso | 1–4 | 366 | 205 | 85 | 40 | 36 | 0 | 0 | 0 |
| `comp_06` | olhar para a pessoa | 2–4 | 162 | 0 | 65 | 61 | 36 | 0 | 0 | 0 |
| `comp_07` | olha para o item desejado | 2–4 | 152 | 0 | 66 | 44 | 42 | 0 | 0 | 0 |
| `comp_08` | pega o item desejado | 2–4 | 163 | 0 | 81 | 44 | 38 | 0 | 0 | 0 |
| `comp_09` | aborda as pessoas | 2–4 | 173 | 0 | 87 | 42 | 44 | 0 | 0 | 0 |
| `comp_10` | pega a sua mão | 2–4 | 159 | 0 | 66 | 46 | 47 | 0 | 0 | 0 |
| `comp_11` | te toca | 2–4 | 161 | 0 | 78 | 54 | 29 | 0 | 0 | 0 |
| `comp_12` | estende a mão ou te toca | 2–4 | 181 | 0 | 90 | 43 | 48 | 0 | 0 | 0 |
| `comp_13` | lhe entrega o item indesejado | 3–4 | 94 | 0 | 0 | 50 | 44 | 0 | 0 | 0 |
| `comp_14` | guia a sua mão até o item desejado ou o puxa até ele | 3–4 | 81 | 0 | 0 | 46 | 35 | 0 | 0 | 0 |
| `comp_15` | toca no objeto desejado (sem o pegar) | 3–4 | 89 | 0 | 0 | 42 | 47 | 0 | 0 | 0 |
| `comp_16` | levanta a mão ou estende a mão em sua direção (para cima) | 3–4 | 102 | 0 | 0 | 56 | 46 | 0 | 0 | 0 |
| `comp_17` | vocalizações específicas | 3–4 | 71 | 0 | 0 | 28 | 43 | 0 | 0 | 0 |
| `comp_18` | o olhar alterna entre você e o item desejado | 3–5 | 126 | 0 | 0 | 41 | 34 | 51 | 0 | 0 |
| `comp_19` | beijos, abraços, tapinhas de felicidade | 3–5 | 180 | 0 | 0 | 58 | 56 | 66 | 0 | 0 |
| `comp_20` | te convida a vir | 3–5 | 161 | 0 | 0 | 48 | 49 | 64 | 0 | 0 |
| `comp_21` | apontar, direcionar a mão ao objeto | 4–6 | 159 | 0 | 0 | 0 | 39 | 56 | 64 | 0 |
| `comp_22` | balança a cabeça negativamente | 4–6 | 163 | 0 | 0 | 0 | 38 | 67 | 58 | 0 |
| `comp_23` | acena com a cabeça | 4–6 | 165 | 0 | 0 | 0 | 39 | 57 | 69 | 0 |
| `comp_24` | acena com a cabeça dizendo sim | 4–6 | 171 | 0 | 0 | 0 | 49 | 61 | 61 | 0 |
| `comp_25` | acena com oi ou tchau | 4–6 | 139 | 0 | 0 | 0 | 43 | 50 | 46 | 0 |
| `comp_26` | dá de ombros | 4–6 | 156 | 0 | 0 | 0 | 44 | 50 | 62 | 0 |
| `comp_27` | vocalização específica indicando sim e não | 4–5 | 105 | 0 | 0 | 0 | 32 | 73 | 0 | 0 |
| `comp_28` | faz pantomima da ação desejada | 5–5 | 70 | 0 | 0 | 0 | 0 | 70 | 0 | 0 |
| `comp_29` | imita o som do item desejado | 5–5 | 73 | 0 | 0 | 0 | 0 | 73 | 0 | 0 |
| `comp_30` | indica foto ou desenho representando uma saudação | 5–6 (preferido sem fala) | 125 | 0 | 0 | 0 | 0 | 75 | 50 | 0 |
| `comp_31` | rejeita foto ou desenho do item indesejado | 5–6 (preferido sem fala) | 136 | 0 | 0 | 0 | 0 | 78 | 58 | 0 |
| `comp_32` | símbolos de objeto rejeitado representando o item indesejado | 5–6 (preferido sem fala) | 123 | 0 | 0 | 0 | 0 | 79 | 44 | 0 |
| `comp_33` | palavra falada | 6–7 (exige fala) | 641 | 0 | 0 | 0 | 0 | 0 | 270 | 371 |
| `comp_34` | sinalização manual | 6–7 (preferido sem fala) | 178 | 0 | 0 | 0 | 0 | 0 | 53 | 125 |
| `comp_35` | palavra escrita | 6–7 (preferido sem fala) | 172 | 0 | 0 | 0 | 0 | 0 | 43 | 129 |
| `comp_36` | símbolo abstrato em 3D | 6–6 (preferido sem fala) | 44 | 0 | 0 | 0 | 0 | 0 | 44 | 0 |
| `comp_37` | símbolo abstrato bidimensional | 6–7 (preferido sem fala) | 172 | 0 | 0 | 0 | 0 | 0 | 47 | 125 |
| `comp_38` | combina dois ou mais símbolos (tudo bem, quero não, pegar mais) | 7–7 | 195 | 0 | 0 | 0 | 0 | 0 | 0 | 195 |

## 10. Variáveis de entrada: simbolismo, compreensão e cognição (PROC)

Itens ordinais do PROC na área de compreensão (bloco 2, máximo 60) e na área cognitiva (blocos 3a manipulação, máximo 10; 3b simbolismo, 20; 3c brinquedo, 20; 3d imitação, 20) [Zorzi2004; Hage2012; Barroso2012]. A ordem das categorias segue a sequência de desenvolvimento descrita no protocolo e no domínio validado. Na v2.1, `compreensao_verbal` passou a separar ordens de uma ação com e sem gestos (30 e 40 pontos), como no formulário, e a **imitação** (gestual e sonora), que não estava no `marsoch.csv`, foi incluída. Imitar palavras ou frases exige fala.

#### `compreensao_verbal`

(`Compreensão verbal`). Área PROC: compreensao. Limiares de geração: [1.2, 2.2, 3.1, 4.1, 5.2, 6.6, 8.0].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004; Hage2012].
- Pontos PROC por código: 0, 10, 20, 30, 40, 50, 60, 60.
- Regra de pontuação: pontos do nível mais alto atingido.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | não apresenta respostas à linguagem | 366 (10.5%) | 333 | 33 | 0 | 0 | 0 | 0 | 0 |
| 1 | responde assistematicamente | 493 (14.1%) | 165 | 296 | 32 | 0 | 0 | 0 | 0 |
| 2 | atende quando é chamado | 456 (13.0%) | 2 | 159 | 262 | 33 | 0 | 0 | 0 |
| 3 | compreende ordens situacionais com uma ação, acompanhadas de gestos | 471 (13.5%) | 0 | 12 | 197 | 237 | 25 | 0 | 0 |
| 4 | compreende ordens situacionais com uma ação, sem gestos | 566 (16.2%) | 0 | 0 | 9 | 222 | 299 | 36 | 0 |
| 5 | compreende ordens com até duas ações | 660 (18.9%) | 0 | 0 | 0 | 8 | 176 | 385 | 91 |
| 6 | compreende ordens com três ou mais ações, solicitações e comentários somente quando se referem a objetos, pessoas ou situações presentes | 388 (11.1%) | 0 | 0 | 0 | 0 | 0 | 79 | 309 |
| 7 | compreende ordens com três ou mais ações, solicitações e comentários que se referem a objetos, pessoas ou situações ausentes | 100 (2.9%) | 0 | 0 | 0 | 0 | 0 | 0 | 100 |

#### `manipulacao_objetos`

(`FormasDeManipulaçãoDosObjetos`). Área PROC: cognitivo. Limiares de geração: [1.2, 1.8, 2.6, 3.6, 5.0, 6.6, 8.0].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004; Hage2012].
- Pontos PROC por código: 0, 0, 1, 1, 1, 2, 5, 10.
- Regra de pontuação: pontos do nível mais alto atingido.

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | não se interessa pelos objetos | 365 (10.4%) | 322 | 43 | 0 | 0 | 0 | 0 | 0 |
| 1 | desiste da atividade quando surge algum obstáculo | 288 (8.2%) | 142 | 139 | 7 | 0 | 0 | 0 | 0 |
| 2 | atua sobre os objetos de modo repetitivo ou estereotipado (põe tudo na boca, joga) | 379 (10.8%) | 34 | 254 | 88 | 3 | 0 | 0 | 0 |
| 3 | explora os objetos por meio de poucas ações | 508 (14.5%) | 2 | 62 | 330 | 114 | 0 | 0 | 0 |
| 4 | tempo de atenção curto, explorando os objetos de modo rápido e superficial | 707 (20.2%) | 0 | 2 | 75 | 360 | 250 | 20 | 0 |
| 5 | persiste na atividade quando surge algum obstáculo, tentando superá-lo | 762 (21.8%) | 0 | 0 | 0 | 23 | 249 | 403 | 87 |
| 6 | explora os objetos um a um de modo diversificado | 394 (11.3%) | 0 | 0 | 0 | 0 | 1 | 77 | 316 |
| 7 | atua sobre dois ou mais objetos ao mesmo tempo, relacionando-os de maneira diversificada | 97 (2.8%) | 0 | 0 | 0 | 0 | 0 | 0 | 97 |

#### `simbolismo`

(`Nível do desenvolvimento do simbolismo`). Área PROC: cognitivo. Limiares de geração: [1.8, 3.6, 5.1, 6.4, 7.5, 8.6].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004; Hage2012].
- Pontos PROC por código: 0, 1, 2, 3, 4, 5, 5.
- Regra de pontuação: soma dos pontos de todos os níveis até o atingido (0, 1, 3, 6, 10, 15, 20).

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | não apresenta conduta simbólica, somente sensório-motora | 636 (18.2%) | 468 | 164 | 4 | 0 | 0 | 0 | 0 |
| 1 | faz uso convencional dos objetos | 904 (25.8%) | 32 | 336 | 426 | 109 | 1 | 0 | 0 |
| 2 | apresenta esquemas simbólicos (concentrados no próprio corpo) | 716 (20.5%) | 0 | 0 | 70 | 382 | 255 | 9 | 0 |
| 3 | usa bonecos ou outros parceiros no brinquedo simbólico | 684 (19.5%) | 0 | 0 | 0 | 9 | 241 | 379 | 55 |
| 4 | organiza ações simbólicas em uma sequência | 334 (9.5%) | 0 | 0 | 0 | 0 | 3 | 112 | 219 |
| 5 | cria símbolos fazendo uso de objetos substitutos ou gestos simbólicos para representar objetos ausentes | 187 (5.3%) | 0 | 0 | 0 | 0 | 0 | 0 | 187 |
| 6 | faz uso da linguagem verbal para relatar o que está acontecendo na situação do brincar | 39 (1.1%) | 0 | 0 | 0 | 0 | 0 | 0 | 39 |

#### `organizacao_brinquedo`

(`NívelDeOrganizaçãoDoBrinquedo`). Área PROC: cognitivo. Limiares de geração: [2.4, 3.6, 5.0, 6.4, 7.8, 8.9].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004; Hage2012].
- Pontos PROC por código: 0, 1, 2, 3, 4, 5, 5.
- Regra de pontuação: soma dos pontos de todos os níveis até o atingido (0, 1, 3, 6, 10, 15, 20).

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | manipula os objetos sem uma organização dos mesmos | 936 (26.7%) | 498 | 382 | 56 | 0 | 0 | 0 | 0 |
| 1 | organiza as miniaturas em pequenos grupos, reproduzindo situações parciais, mas sem uma organização de todo o conjunto (ex.: cadeiras colocadas em volta da mesa) | 618 (17.7%) | 2 | 116 | 367 | 130 | 3 | 0 | 0 |
| 2 | faz pequenos agrupamentos de dois ou três objetos (ex.: xícara ao lado da colher) | 690 (19.7%) | 0 | 2 | 77 | 361 | 239 | 11 | 0 |
| 3 | enfileira os objetos (coloca um ao lado do outro, como se fizesse uma fila ou linha) | 700 (20.0%) | 0 | 0 | 0 | 9 | 253 | 382 | 56 |
| 4 | organiza os objetos distribuindo-os de modo a configurar os diversos cômodos da casa | 418 (11.9%) | 0 | 0 | 0 | 0 | 5 | 107 | 306 |
| 5 | agrupa os objetos em categorias definidas, formando classes | 118 (3.4%) | 0 | 0 | 0 | 0 | 0 | 0 | 118 |
| 6 | seria os objetos de acordo com diferenças (ex.: do maior para o menor) | 20 (0.6%) | 0 | 0 | 0 | 0 | 0 | 0 | 20 |

#### `imitacao_gestual`

(`Imitação gestual`). Área PROC: cognitivo. Limiares de geração: [2.0, 4.2].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004; Hage2012].
- Pontos PROC por código: 0, 1, 3.
- Regra de pontuação: soma dos pontos de todos os níveis até o atingido (0, 1, 4).

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | não reage | 739 (21.1%) | 484 | 237 | 18 | 0 | 0 | 0 | 0 |
| 1 | imita gestos visíveis no próprio corpo | 1098 (31.4%) | 16 | 263 | 479 | 317 | 23 | 0 | 0 |
| 2 | imita gestos não visíveis no próprio corpo (ex.: segurar a orelha, mostrar a língua) | 1663 (47.5%) | 0 | 0 | 3 | 183 | 477 | 500 | 500 |

#### `imitacao_sonora`

(`Imitação sonora`). Área PROC: cognitivo. Limiares de geração: [1.8, 3.2, 5.6, 7.0].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004; Hage2012].
- Pontos PROC por código: 0, 2, 3, 5, 6.
- Regra de pontuação: soma dos pontos de todos os níveis até o atingido (0, 2, 5, 10, 16).

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | não reage | 652 (18.6%) | 475 | 171 | 6 | 0 | 0 | 0 | 0 |
| 1 | imita sílabas | 672 (19.2%) | 25 | 323 | 293 | 30 | 1 | 0 | 0 |
| 2 | imita onomatopeias | 1452 (41.5%) | 0 | 6 | 201 | 470 | 481 | 224 | 70 |
| 3 | imita palavras | 481 (13.7%) | 0 | 0 | 0 | 0 | 18 | 274 | 189 |
| 4 | imita frases | 243 (6.9%) | 0 | 0 | 0 | 0 | 0 | 2 | 241 |

## 11. Variáveis de entrada: sínteses qualitativas do PROC

Classificações-síntese do PROC [Zorzi2004]. Não recebem pontos no PROC e são coerentes com os itens detalhados por regras duras:
- a compreensão-síntese é determinada pela compreensão verbal;
- o estágio cognitivo é compatível com o simbolismo;
- a expressão verbal exige fala;
- o nível I não tem comunicação intencional.

#### `habilidades_expressivas`

(`HabilidadesComunicativasExpressivas`). Limiares: [1.6, 5.0, 6.9, 8.3].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004].

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | não apresenta comunicação intencional | 500 (14.3%) | 500 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | comunicação intencional com funções primárias, restrita participação em atividade dialógica por meios não verbais e não simbólicos | 1740 (49.7%) | 0 | 500 | 500 | 481 | 244 | 15 | 0 |
| 2 | comunicação intencional plurifuncional, ampla participação em atividade dialógica por meios não verbais, mas simbólicos | 815 (23.3%) | 0 | 0 | 0 | 19 | 256 | 470 | 70 |
| 3 | comunicação intencional plurifuncional, ampla participação em atividade dialógica por meios verbais, mas ligados ao contexto imediato | 386 (11.0%) | 0 | 0 | 0 | 0 | 0 | 15 | 371 |
| 4 | comunicação intencional plurifuncional, ampla participação em atividade dialógica por meios verbais, não ligados ao contexto imediato | 59 (1.7%) | 0 | 0 | 0 | 0 | 0 | 0 | 59 |

#### `compreensao_linguagem_verbal`

(`CompreensãoDaLinguagemVerbal`). Limiares: [3.8, 5.2, 6.6, 8.0].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004].

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | não demonstra compreensão da linguagem oral | 1315 (37.6%) | 500 | 488 | 294 | 33 | 0 | 0 | 0 |
| 1 | compreende somente ordens com uma ação ligadas ao contexto imediato | 1037 (29.6%) | 0 | 12 | 206 | 459 | 324 | 36 | 0 |
| 2 | compreende ordens com até duas ações ligadas ao contexto imediato | 660 (18.9%) | 0 | 0 | 0 | 8 | 176 | 385 | 91 |
| 3 | compreende ordens com três ou mais ações e comentários ligados somente ao contexto imediato | 388 (11.1%) | 0 | 0 | 0 | 0 | 0 | 79 | 309 |
| 4 | compreende ordens com três ou mais ações e comentários não ligados ao contexto imediato | 100 (2.9%) | 0 | 0 | 0 | 0 | 0 | 0 | 100 |

#### `desenvolvimento_cognitivo`

(`AspectosDoDesenvolvimentoCognitivo`). Limiares: [2.8, 5.5, 7.5].

- Relevância verdadeira para o nível: **relevante**. Fonte: PROC [Zorzi2004].

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | sensório-motor – fases iniciais | 1121 (32.0%) | 500 | 473 | 143 | 5 | 0 | 0 | 0 |
| 1 | sensório-motor – fases avançadas | 1422 (40.6%) | 0 | 27 | 357 | 495 | 442 | 101 | 0 |
| 2 | transição entre sensório-motor e representativo | 798 (22.8%) | 0 | 0 | 0 | 0 | 58 | 399 | 341 |
| 3 | representativo | 159 (4.5%) | 0 | 0 | 0 | 0 | 0 | 0 | 159 |

`desenvolvimento_cognitivo` também pode servir de alvo secundário (estágio cognitivo). Nesse caso, retire `simbolismo` das entradas.

## 12. Variáveis de entrada: contexto

#### `ambiente_casa`, `ambiente_clinica`, `ambiente_escola` (one-hot)

Ambiente da observação, sorteado de modo uniforme e independente do nível. Relevância: **irrelevante** (útil como controle). Totais: `ambiente_casa` = 1182, `ambiente_clinica` = 1169, `ambiente_escola` = 1149.

#### `parceiro_familia`, `parceiro_professor`, `parceiro_amigo`, `parceiro_terapeuta` (one-hot)

Parceiro comunicacional, condicionado ao ambiente para manter a plausibilidade:

| Ambiente | Família | Professor | Amigo | Terapeuta |
|---|---|---|---|---|
| Casa | 0.60 | 0.10 | 0.15 | 0.15 |
| Clínica | 0.30 | 0.05 | 0.05 | 0.60 |
| Escola | 0.05 | 0.55 | 0.30 | 0.10 |

Relevância: **irrelevante**. Totais: `parceiro_familia` = 1108, `parceiro_professor` = 808, `parceiro_amigo` = 606, `parceiro_terapeuta` = 978.

#### `suporte_necessario`

Grau de suporte de que a criança precisa na comunicação. Ordinal: 0 = Total, 1 = Parcial, 2 = Independente. Limiares: [3.8, 7.8].

- Relevância verdadeira para o nível: **relevante**. Fonte: domínio [Dominio]; níveis de suporte do DSM-5 [DSM5].

| Código | Valor | Total | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | Total | 1632 (46.6%) | 500 | 499 | 457 | 172 | 4 | 0 | 0 |
| 1 | Parcial | 1735 (49.6%) | 0 | 1 | 43 | 328 | 496 | 500 | 367 |
| 2 | Independente | 133 (3.8%) | 0 | 0 | 0 | 0 | 0 | 0 | 133 |

## 13. Variáveis de entrada: perfil sensorial

O PROC e a Matriz não avaliam o processamento sensorial. Ele é indispensável para que a História Social não dispare **hiper-responsividade** nem **confusão**. Por isso foi incluído com base no **modelo de processamento sensorial de Dunn** [Dunn1997], usado no *Infant/Toddler Sensory Profile* (0–36 meses) [Dunn2002] e no *Sensory Profile 2* (até 14 anos) [Dunn2014]. Esses instrumentos cobrem a faixa de 12 a 48 meses da base. Diferenças sensoriais são muito frequentes no TEA: 42% a 88% nos estudos revisados e cerca de 90% em amostras pré-escolares avaliadas com o Short Sensory Profile [Tomchek2007; McIntosh1999]. Hiper ou hiporreatividade sensorial é critério diagnóstico B4 do DSM-5 [DSM5].

### 13.1 Quadrantes de Dunn (`sens_*`)

O modelo cruza **limiar neurológico** (alto ou baixo) com **estratégia de autorregulação** (passiva ou ativa). Cada quadrante é classificado como nos instrumentos: 0 = desempenho típico, 1 = diferença provável, 2 = diferença definitiva [Dunn2002].

| Coluna | Quadrante | Limiar | Estratégia | O que significa | Implicação para a história | P(típico) / P(provável) / P(definitiva) na geração | Distribuição na base (0 / 1 / 2) |
|---|---|---|---|---|---|---|---|
| `sens_registro_baixo` | Registro baixo | alto | passiva | demora a perceber estímulos; parece não notar alarmes, chamados ou sinais de perigo | estímulos de alerta claros e repetidos; reforço de segurança | 0.50 / 0.25 / 0.25 | 1728 / 891 / 881 |
| `sens_busca_sensorial` | Busca sensorial | alto | ativa | procura estímulos intensos (água, fogo, movimento, barulho) | regra explícita e literal sobre o comportamento seguro no cenário; ficar perto do adulto | 0.60 / 0.20 / 0.20 | 2103 / 677 / 720 |
| `sens_sensibilidade` | Sensibilidade sensorial | baixo | passiva | percebe estímulos com intensidade; incomoda-se, distrai-se | evitar estímulos intensos na história; antecipar os reais | 0.45 / 0.25 / 0.30 | 1545 / 911 / 1044 |
| `sens_evitacao` | Evitação sensorial | baixo | ativa | evita ou foge de estímulos intensos; pode reagir com fuga | quadro de autorregulação (fone, objeto de conforto) e antecipação | 0.50 / 0.25 / 0.25 | 1683 / 928 / 889 |

**Geração.** Dois fatores latentes independentes, um de limiar alto e um de limiar baixo. Cada quadrante = 0.75 × fator + ruído, o que dá uma correlação de cerca de 0.56 entre quadrantes do mesmo limiar, coerente com o modelo de Dunn. Os cortes reproduzem as probabilidades da tabela. Resultado: **88.3%** das crianças têm pelo menos um quadrante atípico, próximo dos ~90% relatados no TEA [Tomchek2007; BenSasson2009]. O perfil sensorial é **independente do nível comunicativo**: sintomas sensoriais ocorrem em toda a gravidade do TEA [BenSasson2009]. Relevância verdadeira para o nível: **irrelevante**. É insumo do módulo generativo.

### 13.2 Reatividade por modalidade (`reat_*`)

0 = hiporreativo, 1 = típico, 2 = hiper-reativo (critério B4 do DSM-5 [DSM5]; seções sensoriais do ITSP: auditiva, visual, tátil, vestibular, oral [Dunn2002]). A hiper-reatividade só ocorre se `sens_sensibilidade` ou `sens_evitacao` ≥ 1, e a hiporreatividade só se `sens_registro_baixo` ou `sens_busca_sensorial` ≥ 1. A probabilidade cresce com a intensidade do quadrante (× 1,3 na diferença provável e × 1,9 na definitiva para hiper; × 1,5 e × 2,4 para hipo). A reatividade **auditiva** tem a maior probabilidade de base, porque a intolerância a sons é das alterações mais frequentes no TEA [Tomchek2007; BenSasson2007].

| Coluna | Modalidade | Exemplos de gatilho (dependem do cenário escolhido no generativo) | P(hiper) base | P(hipo) base | Distribuição (0 hipo / 1 típico / 2 hiper) |
|---|---|---|---|---|---|
| `reat_auditiva` | auditiva | sirenes, alarmes, trovão, gritos, alto-falantes (enchente, incêndio, evacuação) | 0.45 | 0.15 | 508 / 1169 / 1823 |
| `reat_visual` | visual | luzes piscantes de viaturas, clarões, relâmpagos, fumaça | 0.30 | 0.10 | 427 / 1888 / 1185 |
| `reat_tatil` | tátil | roupa molhada, máscara ou colete, ser segurado ou carregado | 0.35 | 0.15 | 641 / 1469 / 1390 |
| `reat_vestibular` | vestibular (movimento) | barco, veículo em movimento, ser carregado no colo, escadas de emergência | 0.20 | 0.20 | 863 / 1815 / 822 |
| `reat_oral` | oral (gustativa/olfativa) | cheiros fortes (fumaça, lama), comida diferente no abrigo | 0.30 | 0.10 | 414 / 1842 / 1244 |

## 14. Colunas derivadas: pontuação PROC e nível pela regra

**Não use como entrada** para prever o nível: são funções diretas do perfil e vazariam o alvo.

| Coluna | Faixa | Composição |
|---|---|---|
| `proc_expressiva` | 0–70 | 1a dialógicas (5 itens × 0/2/4 = 20) + 1b funções (6 × 0/1/2 + narrativa 0/1/3 = 15) + 1c meios (gestos 0/1/2/5 + verbais 7–15 se fala, ou vocalizações 0/1/2 se não fala = 20) + 1d contextualização (5/10/15 = 15) |
| `proc_compreensao` | 0–60 | 2 `compreensao_verbal` (0, 10, 20, 30, 40, 50, 60, 60; nível mais alto) |
| `proc_cognitivo` | 0–70 | 3a `manipulacao_objetos` (até 10, nível mais alto) + 3b `simbolismo` (até 20, acumulada) + 3c `organizacao_brinquedo` (até 20, acumulada) + 3d imitação gestual (até 4) e sonora (até 16), acumulada |
| `proc_total` | 0–200 | soma das três áreas |

O nível pela regra PROC (`proc_total` convertido pela tabela de cruzamento) **não é gravado** na base, para não ser confundido com o nível verdadeiro `nivel_matriz`. Ele é usado só na geração (para descartar perfis incoerentes) e na validação, e pode ser recalculado a partir de `proc_total` com a tabela abaixo.

A divisão 70 / 60 / 70 = 200 pontos é a do PROC [Zorzi2004; Hage2012]. **Os pontos de cada item seguem o formulário** [Barroso2012]. A regra de cada subseção não está escrita nas fontes; foi escolhida a única que reproduz o máximo impresso: soma dos itens (1a, 1b), nível mais alto (1c, 1d, 2, 3a) e acumulada (3b, 3c, 3d; por exemplo, a imitação acumulada dá 1 + 3 + 2 + 3 + 5 + 6 = 20). **Conferir com o livro** [Zorzi2004]: a fonte dos pontos é uma transcrição secundária. Os limiares de geração foram calibrados para que cada nível caia na sua faixa do cruzamento. Para comparação, as crianças de 2 e 3 anos do estudo de referência pontuaram 51 e 58 (habilidades comunicativas), 51 e 59 (compreensão) e 32 e 45 (cognição) [Hage2012].

Tabela de cruzamento [Cruzamento], estendida para 0–200:

| `proc_total` | Nível pela regra | `proc_total` observado no nível (mín / média / máx) |
|---|---|---|
| 0–20 | 1 | 0 / 5.3 / 22 |
| 21–40 | 2 | 1 / 24.1 / 52 |
| 41–60 | 3 | 22 / 46.8 / 76 |
| 61–80 | 4 | 42 / 71.0 / 97 |
| 81–100 | 5 | 68 / 95.4 / 118 |
| 101–120 | 6 | 91 / 118.1 / 149 |
| 121–200 | 7 | 109 / 153.0 / 198 |

Concordância entre `nivel_matriz` e o nível pela regra PROC: **73.5% exata** e **100.0% dentro de ±1 nível**. Perfis a mais de 1 nível de distância são descartados na geração. As divergências de 1 nível representam casos de fronteira, como acontece na avaliação clínica real.

## 15. Especificação da História Social (`hs_*`)

Contrato entre o módulo preditivo e o generativo. Cada coluna traduz o perfil em uma decisão de formato da História Social, para que a mensagem seja **interpretável no nível comunicativo da criança** e **não dispare hiper-responsividade nem confusão**. Na base, as colunas são calculadas a partir do nível **verdadeiro**. Em produção, são recalculadas a partir do nível **previsto** (ou do formato conservador, ver 15.3), da compreensão observada e do perfil sensorial informado. Para gerar as histórias valem as regras de Carol Gray (Social Stories™ 10.2) [Gray2015]:
- um único tema por história;
- frases descritivas em maior número que as de orientação;
- linguagem positiva e literal, em 1ª ou 3ª pessoa;
- formato adequado à idade, à atenção e à habilidade da criança.

**A especificação é agnóstica ao cenário.** O cenário (enchente, incêndio, deslizamento, evacuação, ida ao médico…) é configurado no módulo generativo, fora da base. O generativo aplica cada restrição aos estímulos do cenário escolhido: por exemplo, a restrição auditiva vale para a sirene da enchente e para o alarme de incêndio; a tátil, para a roupa molhada e para a máscara.

**O que a base não contém e o generativo deve receber como parâmetro do cenário** (no momento de gerar a história):
- a descrição do cenário: os passos, na ordem, e o comportamento seguro ou esperado em cada um;
- os estímulos sensoriais presentes no cenário (sons, luzes, contatos, movimentos, cheiros), aos quais as restrições `hs_*` se aplicam;
- informações da criança específicas da situação: se já viveu algo parecido, medos específicos (água, fogo, animais, ambiente médico), quem estará com ela e limitações de mobilidade.
Esses dados dependem da situação e não do perfil comunicativo, por isso ficam fora da base. O reforço de segurança é escrito para situações de risco e de rotina ("comportamento seguro ou esperado"); o generativo ajusta a frase ao cenário.

### 15.1 Formato

| Coluna | Códigos | Regra | Fonte | Distribuição |
|---|---|---|---|---|
| `hs_representacao_visual` | 0 = fotografias reais do próprio ambiente da criança + objeto de referência concreto apresentado junto<br>1 = fotografias reais com gesto convencional modelado (apontar, acenar, balançar a cabeça)<br>2 = fotografias ou desenhos realistas (símbolos concretos: parecem com o que representam)<br>3 = pictogramas (símbolos abstratos) acompanhados da palavra escrita<br>4 = ilustrações com frases curtas (linguagem: combinação de símbolos) | I–III → 0; IV → 1; V → 2; VI → 3; VII → 4 | Níveis e tipos de símbolo da Matriz [Rowland2011]: pré-simbólicos precisam de referentes reais; símbolos concretos se parecem com o referente; abstratos não | 0: 1500, 1: 500, 2: 500, 3: 500, 4: 500 |
| `hs_texto` | 0 = sem texto na página: o adulto narra<br>1 = uma palavra-chave por quadro<br>2 = frase curta por quadro (até 5 palavras)<br>3 = frases simples por quadro (até 10 palavras) | I–IV → 0; V–VI → 1; VII → 2, ou 3 se fala frases (`meio_com_oralidade` ≥ 4) e compreende 3+ ações (`compreensao_linguagem_verbal` ≥ 3) | Matriz [Rowland2011]; PROC [Zorzi2004]; Gray [Gray2015] | 0: 2000, 1: 1000, 2: 347, 3: 153 |
| `hs_acoes_por_instrucao` | 1, 2 ou 3 ações por frase de orientação | `compreensao_linguagem_verbal` 0–1 → 1; 2 → 2; 3–4 → 3 | Compreensão de ordens com 1, 2 ou 3+ ações (PROC) [Zorzi2004] | 1: 2352, 2: 660, 3: 488 |
| `hs_numero_quadros` | 3, 4 ou 5 quadros (página única de quadrinhos, grade 2×2 ou 3×2 do PROTEA-M) | I–II → 3; III–V → 4; VI–VII → 5; menos 1 (mínimo 3) se `manipulacao_objetos` indica desistência ou atenção curta | Gray: comprimento adequado à atenção [Gray2015]; PROC [Zorzi2004] | 3: 1692, 4: 828, 5: 980 |
| `hs_mediacao_adulto` | 0 = adulto lê, modela e conduz fisicamente cada passo<br>1 = adulto lê e aponta cada quadro; criança observa e imita<br>2 = leitura compartilhada: criança acompanha e responde | I–III → 0; IV–V → 1; VI–VII → 2 | Matriz: nos níveis I–II a comunicação depende da interpretação do adulto [Rowland2011] | 0: 1500, 1: 1000, 2: 1000 |

### 15.2 Restrições sensoriais (0 = sem restrição, 1 = aplicar)

| Coluna | Regra | O que o generativo deve fazer | Fonte | Registros com 1 |
|---|---|---|---|---|
| `hs_restricao_auditiva` | `reat_auditiva` = 2 ou `sens_sensibilidade`/`sens_evitacao` = 2 | não representar sons por onomatopeias nem balões de som; mostrar alertas e avisos do cenário por estímulo visual calmo; antecipar que os sons reais podem ser altos e que pode usar abafador | Dunn [Dunn1997; Dunn2002]; DSM-5 [DSM5]; design amigável ao autismo [Aspect2025]; Gray [Gray2015] | 2037 (58.2%) |
| `hs_restricao_visual` | `reat_visual` = 2 | sem luzes piscando, clarões ou cores saturadas; paleta suave, fundo limpo, um foco por quadro | Dunn [Dunn1997; Dunn2002]; DSM-5 [DSM5]; design amigável ao autismo [Aspect2025]; Gray [Gray2015] | 1185 (33.9%) |
| `hs_restricao_tatil` | `reat_tatil` = 2 | antecipar os contatos táteis próprios do cenário (ex.: roupa molhada, equipamento de proteção, ser segurado) e incluir uma estratégia de conforto | Dunn [Dunn1997; Dunn2002]; DSM-5 [DSM5]; design amigável ao autismo [Aspect2025]; Gray [Gray2015] | 1390 (39.7%) |
| `hs_restricao_vestibular` | `reat_vestibular` = 2 | antecipar os deslocamentos e movimentos próprios do cenário (ex.: veículo, ser carregado no colo) e mostrar onde segurar e quem acompanha | Dunn [Dunn1997; Dunn2002]; DSM-5 [DSM5]; design amigável ao autismo [Aspect2025]; Gray [Gray2015] | 822 (23.5%) |
| `hs_restricao_oral` | `reat_oral` = 2 | antecipar os cheiros e sabores próprios do cenário (ex.: fumaça, lama, produtos de limpeza, comida diferente) e incluir uma estratégia de conforto (objeto ou alimento conhecido, afastar-se do cheiro com o adulto) | Dunn [Dunn1997; Dunn2002]; DSM-5 [DSM5]; design amigável ao autismo [Aspect2025]; Gray [Gray2015] | 1244 (35.5%) |
| `hs_reforco_seguranca` | `sens_busca_sensorial` ≥ 1, `sens_registro_baixo` = 2 ou hiporreatividade em ≥ 2 modalidades | incluir frase de orientação explícita e literal sobre o comportamento seguro ou esperado no cenário (ex.: não se aproximar do perigo, não tocar no que é perigoso; numa consulta, ficar sentado) e ficar perto do adulto | Dunn [Dunn1997; Dunn2002]; DSM-5 [DSM5]; design amigável ao autismo [Aspect2025]; Gray [Gray2015] | 1793 (51.2%) |
| `hs_quadro_autorregulacao` | `sens_evitacao` ≥ 1 ou `sens_sensibilidade` = 2 | incluir um quadro com estratégia de calma (respirar, objeto de conforto, fone, lugar seguro) | Dunn [Dunn1997; Dunn2002]; DSM-5 [DSM5]; design amigável ao autismo [Aspect2025]; Gray [Gray2015] | 2044 (58.4%) |

### 15.3 Integração com o CEFC (formato conservador)

O CEFC decide se a **explicação** da predição é liberada (EXPLAIN) ou retida (ABSTAIN) [CEFC].
- **EXPLAIN:** o generativo usa a especificação calculada com o nível previsto.
- **ABSTAIN** (ou sem predição): o generativo adota o **formato conservador**: a especificação do nível plausível mais baixo (o previsto menos 1, mínimo I), todas as restrições sensoriais ativadas e mediação do adulto nível 0. Errar para o formato mais simples e menos estimulante é seguro: uma criança simbólica ainda compreende fotos reais e frases curtas, mas o inverso não vale.

## 16. Partições e balanceamento

- `nivel_matriz`: **500 por nível** (7 classes exatamente balanceadas).
- `fold` (1–5): estratificado por nível, **100 por nível em cada fold** (fold 1 = 700, fold 2 = 700, fold 3 = 700, fold 4 = 700, fold 5 = 700).
- **Protocolo da tese** (validação cruzada aninhada): em cada rodada *k* = 1…5, teste = `fold == k` (20%, 700 registros, 100 por nível) e treino externo = demais folds (80%, 2.800). Dentro do treino externo, o código de treino faz a validação cruzada interna (K_in = 3) para escolher os hiperparâmetros e depois divide o treino externo em D_fit (64% da base) e D_cal (16% da base, calibração). Essas divisões internas não são gravadas na base: dependem da rodada externa e são geradas pelo código com semente fixa. Para uma divisão única, use teste = `fold == 5`.
- `subconjunto_binario`: 1 = participa da tarefa binária balanceada. Inclui 375 registros de cada nível I–IV (75 por fold) e todos os registros dos níveis V–VII: **1500 × 1500**, também balanceado por fold.
- O protocolo interno do CEFC (30% treino / 50% calibração / 20% teste, com a calibração dividida em 20/20/60) é aplicado pelo próprio código do CEFC sobre as linhas escolhidas.

## 17. Mecanismo gerador

1. **Nível-alvo** (1–7) fixado para cada registro, garantindo o balanceamento.
2. **Nível latente** = nível + habilidade individual (normal, desvio 0,30), compartilhada entre os itens para gerar correlação realista. No nível VII (aberto no topo, da combinação de 2–3 símbolos à narrativa), o latente é 6,8 + habilidade + um avanço uniforme de até 2,4 proporcional à idade (24 → 48 meses).
3. **Itens ordinais**: modelo de resposta graduada [Samejima1969]. Categoria = número de limiares do item ≤ latente + ruído do item (normal, desvio 0,45). Os limiares estão em unidades de nível da Matriz e foram calibrados para que a pontuação PROC de cada nível caia na sua faixa do cruzamento.
4. **Oralidade, meios, comportamentos e contexto** sorteados conforme as seções 8, 9 e 12.
5. **Regras duras de coerência**: compreensão-síntese ↔ compreensão verbal; estágio cognitivo ↔ simbolismo; expressão verbal e relato no brincar exigem fala; nível I sem intenção comunicativa e sem gestos comunicativos; intenção comunicativa presente a partir do nível III; nível IV com gestos convencionais; imitar palavras exige fala e imitar frases exige enunciados de duas palavras; narrativa frequente exige relato oral; nomeação limitada em crianças sem fala nos níveis III–IV.
6. **Pontuação PROC** calculada; o perfil é **descartado** se o nível pela regra difere do nível-alvo em mais de 1.
7. **Perfil sensorial** gerado independentemente (seção 13) e **especificação `hs_*`** derivada (seção 15).
8. **Duplicatas** (perfil e perfil sensorial idênticos) são descartadas.

Candidatos descartados por nível (incoerência ou duplicata): {2: 3, 3: 14, 4: 4, 5: 26, 6: 21, 7: 84}.

## 18. Uso com os modelos da tese e com o CEFC

- **Pré-processamento:** padronize as colunas numéricas (média 0, desvio 1) **ajustando só no treino de cada fold**. As codificações ordinal, one-hot e multi-hot já são finais e não usam estatística dos dados, então não vazam informação.
- **ELM e ensemble de ELM** (modelo da tese): use as entradas padronizadas. Softmax e temperature scaling continuam aplicáveis.
- **SVM, kNN e árvore de decisão** (baselines da tese): use as mesmas entradas. Árvores dispensam padronização.
- **Outros modelos recomendados:** random forest e gradient boosting, os mais fortes em dados tabulares [Grinsztajn2022], e TabPFN, o estado da arte em bases pequenas [Hollmann2025]. Para respeitar a ordem do alvo: o método de Frank & Hall [Frank2001] ou regressão ordinal [Gutierrez2016].
- **Métricas:** acurácia, acurácia balanceada, F1 macro, **kappa ponderado quadrático**, **erro absoluto médio em níveis** e calibração (ECE, Brier), que é essencial para o CEFC.
- **Codificação por frequência e SBERT** (usados na qualificação com a base antiga) **não são recomendados** para esta base. A frequência descarta a ordem das escalas e só traz ganho com muitas categorias [Pargent2022; Cerda2018]. Não há texto livre para o SBERT, e embeddings de rótulos fechados acrescentam dimensões sem informação [Shi2021; Grinsztajn2022].
- **CEFC:** use `alvo_binario` com `subconjunto_binario == 1`. As variáveis têm nome clínico, então explicações top-3 são legíveis (por exemplo, "simbolismo", "compreensão verbal"). As variáveis irrelevantes da seção 4 dão a referência verdadeira para o critério de sobreposição com a verdade. Para usar os 7 níveis, o CEFC precisa ser adaptado: f(x) = probabilidade da classe prevista e confiança = margem entre a 1ª e a 2ª classe.

## 19. Resultados de referência

Validação cruzada com `fold` (5 folds), entradas da seção 4 padronizadas por fold. Gerado por `validar_marsoch_v2.py`.

**Tarefa 1: nivel_matriz (7 classes, 3.500 registros)**

| Modelo | Acurácia | Acurácia balanceada | F1 macro | Kappa ponderado quadrático | Erro absoluto médio (níveis) |
|---|---|---|---|---|---|
| ELM ensemble (tese; 5×600 Swish, λ=1) | 0.929 | 0.929 | 0.929 | 0.991 | 0.071 |
| SVM RBF (tese) | 0.945 | 0.945 | 0.945 | 0.993 | 0.055 |
| kNN k=7 (tese) | 0.838 | 0.838 | 0.836 | 0.980 | 0.163 |
| Árvore de decisão (tese) | 0.883 | 0.883 | 0.883 | 0.985 | 0.117 |
| Regressão logística | 0.949 | 0.949 | 0.949 | 0.994 | 0.051 |
| Random forest | 0.938 | 0.938 | 0.938 | 0.992 | 0.062 |
| Gradient boosting (HistGB) | 0.950 | 0.950 | 0.950 | 0.994 | 0.050 |

**Tarefa 2: alvo_binario (subconjunto_binario, 3.000 registros)**

| Modelo | Acurácia | Acurácia balanceada | F1 macro | Kappa de Cohen | Taxa de erro |
|---|---|---|---|---|---|
| ELM ensemble (tese; 5×600 Swish, λ=1) | 0.990 | 0.990 | 0.990 | 0.980 | 0.010 |
| SVM RBF (tese) | 0.991 | 0.991 | 0.991 | 0.982 | 0.009 |
| kNN k=7 (tese) | 0.976 | 0.976 | 0.976 | 0.953 | 0.024 |
| Árvore de decisão (tese) | 0.970 | 0.970 | 0.970 | 0.940 | 0.030 |
| Regressão logística | 0.992 | 0.992 | 0.992 | 0.984 | 0.008 |
| Random forest | 0.981 | 0.981 | 0.981 | 0.963 | 0.019 |
| Gradient boosting (HistGB) | 0.986 | 0.986 | 0.986 | 0.971 | 0.014 |

**Leitura:**
- Os modelos da tese e os de referência aprendem bem o nível (acurácia de 0,84 a 0,95 e kappa quadrático de pelo menos 0,98). Os erros ficam entre níveis vizinhos (erro médio de no máximo 0,16 nível).
- A tarefa binária é mais fácil (acurácia de 0,97 a 0,99), o que é esperado: a fronteira pré-simbólico × simbólico é bem marcada.
- Para o CEFC, isso significa que as predições são confiáveis e o foco recai sobre falhas do **explicador**, que é exatamente o que o CEFC contém [CEFC].
- Estes resultados vêm de dados sintéticos e servem para comparar métodos, não para estimar o desempenho clínico.

**Checagens de integridade:** registros: 3500; células vazias: 0; perfis duplicados: 0; violações sem fala com meio oral: 0; violações nível×regra > 1: 0; violações hiper sem quadrante de limiar baixo: 0; maior |ρ| perfil sensorial × nível (esperado ≈ 0): 0.023; menor ρ item PROC × nível (esperado > 0): 0.304.

## 20. Limitações

- **Dados sintéticos:** a base é uma referência inicial para desenvolver e comparar métodos. Não é evidência clínica e não serve para diagnosticar crianças reais.
- **Revisão clínica pendente:** regras, ordem das categorias, oralidade por nível e especificação `hs_*` aguardam a revisão da Fga. Alexssandra Katherine.
- **Pontuação PROC por transcrição do formulário** [Barroso2012], não pelo livro [Zorzi2004]. A regra de cada subseção (soma, nível mais alto ou acumulada) foi inferida dos máximos impressos e precisa ser confirmada. Os itens incluídos na v2.1 (intenção comunicativa, imitação, enunciados de duas palavras) não constam do `marsoch.csv` validado e precisam de validação pela especialista.
- **Faixas do cruzamento PROC → Matriz** definidas pela experiência clínica; ainda precisam de validação empírica.
- **Perfil sensorial** construído no modelo de Dunn, mas sem aplicar itens reais do ITSP ou do SP2 (instrumentos com direitos autorais). As probabilidades são aproximações da literatura.
- **Independência entre perfil sensorial e nível** é uma simplificação. Dados reais podem mostrar associações fracas.
- **Sem dados reais,** não é possível medir a utilidade no esquema treinar no sintético e testar no real. Isso fica previsto para depois da aprovação do CEP.
- **Cenários:** a base é agnóstica ao cenário, mas a avaliação clínica prevista na tese (caso único, após o CEP) cobre só o cenário de inundação. A efetividade das histórias geradas para outros cenários não foi avaliada.
- **Fora do escopo:** crianças com deficiência visual, idades fora de 12–48 meses, outros idiomas (base em português do Brasil).

## 21. Referências

- **[Zorzi2004]** ZORZI, J. L.; HAGE, S. R. V. *PROC – Protocolo de Observação Comportamental: avaliação de linguagem e aspectos cognitivos infantis*. São José dos Campos: Pulso, 2004.
- **[Barroso2012]** BARROSO, V. *PROC – Protocolo de Observação Comportamental* (transcrição do formulário de Zorzi & Hage, 2004, com a pontuação por item). Blog Fga. Vanessa Barroso, 28 jan. 2012. https://fonovanessabarroso.blogspot.com/2012/01/proc-protocolo-de-observacao.html (fonte secundária; conferir com o livro).
- **[Hage2012]** HAGE, S. R. V.; PEREIRA, T. C.; ZORZI, J. L. Protocolo de Observação Comportamental – PROC: valores de referência para uma análise quantitativa. *Revista CEFAC*, v. 14, n. 4, 2012. http://www.scielo.br/j/rcefac/a/Sp83Rb7WDg7K4t7BQZnFXpM/
- **[Rowland2011]** ROWLAND, C. Using the Communication Matrix to assess expressive skills in early communicators. *Communication Disorders Quarterly*, v. 32, n. 3, p. 190–201, 2011.
- **[Rowland2010]** ROWLAND, C.; FRIED-OKEN, M. Communication Matrix: a clinical and research assessment tool targeting children with severe communication disorders. *Journal of Pediatric Rehabilitation Medicine*, v. 3, n. 4, p. 319–329, 2010.
- **[MatrixProfile]** DESIGN TO LEARN / OHSU. *Communication Matrix – profile* (idades típicas por nível: I 0–3 m; II 3–8 m; III 6–12 m; IV 12–18 m; V 12–24 m; VI 18–24 m; VII 24+ m). https://wvde.us/media/2965/comm-matrix-profilecopy ; https://communicationmatrix.org/Matrix/Pages/ResearchBasis
- **[Dunn1997]** DUNN, W. The impact of sensory processing abilities on the daily lives of young children and their families: a conceptual model. *Infants & Young Children*, v. 9, n. 4, p. 23–35, 1997.
- **[Dunn2002]** DUNN, W. *Infant/Toddler Sensory Profile: user's manual*. San Antonio: Psychological Corporation, 2002. (0–36 meses; classificação típico / diferença provável / diferença definitiva.) https://www.pearsonclinical.co.uk/content/dam/school/global/clinical/us/assets/sensory-profile/itsp-technical-report.pdf
- **[Dunn2014]** DUNN, W. *Sensory Profile 2: user's manual*. Bloomington: Pearson, 2014. (Família 0–14 anos; quadrantes registro, busca, sensibilidade, evitação.)
- **[McIntosh1999]** McINTOSH, D. N.; MILLER, L. J.; SHYU, V.; DUNN, W. Development and validation of the Short Sensory Profile. In: DUNN, W. *Sensory Profile manual*. San Antonio: Psychological Corporation, 1999. p. 59–73.
- **[Tomchek2007]** TOMCHEK, S. D.; DUNN, W. Sensory processing in children with and without autism: a comparative study using the Short Sensory Profile. *American Journal of Occupational Therapy*, v. 61, n. 2, p. 190–200, 2007. https://pubmed.ncbi.nlm.nih.gov/17436841/
- **[BenSasson2007]** BEN-SASSON, A. et al. Extreme sensory modulation behaviors in toddlers with autism spectrum disorders. *American Journal of Occupational Therapy*, v. 61, n. 5, p. 584–592, 2007. https://bu.edu/autism/files/2010/03/Ben-Sasson-et-al._Sensory-Mod.-Toddlers-ASD_20071.pdf
- **[BenSasson2009]** BEN-SASSON, A. et al. A meta-analysis of sensory modulation symptoms in individuals with autism spectrum disorders. *Journal of Autism and Developmental Disorders*, v. 39, p. 1–11, 2009.
- **[DSM5]** AMERICAN PSYCHIATRIC ASSOCIATION. *Diagnostic and Statistical Manual of Mental Disorders* (DSM-5). 5. ed. 2013. Critério B4 (hiper ou hiporreatividade a estímulos sensoriais) e níveis de suporte.
- **[Maenner2023]** MAENNER, M. J. et al. Prevalence and characteristics of autism spectrum disorder among children aged 8 years – ADDM Network, 2020. *MMWR Surveillance Summaries*, v. 72, n. 2, 2023. (ASD ≈ 3,8 vezes mais frequente em meninos.)
- **[Tager2013]** TAGER-FLUSBERG, H.; KASARI, C. Minimally verbal school-aged children with autism spectrum disorder: the neglected end of the spectrum. *Autism Research*, v. 6, n. 6, p. 468–478, 2013. (≈ 25–30% permanecem minimamente verbais.)
- **[Gray2015]** GRAY, C. *The New Social Story Book*. 15th anniversary ed. Arlington: Future Horizons, 2015. (Critérios Social Stories™ 10.2.) https://www.actcommunity.ca/wp-content/uploads/2019/08/Handout-6-Slides-per-Page-39-Pages.pdf
- **[Aspect2025]** AUTISM SPECTRUM AUSTRALIA (Aspect). *Autism Friendly Design Guide*. 2025. https://www.aspect.org.au/uploads/documents/Aspect-Autism-Friendly-Design-Guide-July-2025.pdf
- **[Samejima1969]** SAMEJIMA, F. Estimation of latent ability using a response pattern of graded scores. *Psychometrika Monograph Supplement*, n. 17, 1969.
- **[Gebru2021]** GEBRU, T. et al. Datasheets for datasets. *Communications of the ACM*, v. 64, n. 12, p. 86–92, 2021.
- **[Grinsztajn2022]** GRINSZTAJN, L.; OYALLON, E.; VAROQUAUX, G. Why do tree-based models still outperform deep learning on typical tabular data? *NeurIPS Datasets and Benchmarks*, 2022. https://arxiv.org/abs/2207.08815
- **[Shi2021]** SHI, X. et al. Benchmarking multimodal AutoML for tabular data with text fields. *NeurIPS Datasets and Benchmarks*, 2021. https://arxiv.org/abs/2111.02705
- **[Pargent2022]** PARGENT, F. et al. Regularized target encoding outperforms traditional methods in supervised machine learning with high cardinality features. *Computational Statistics*, v. 37, p. 2671–2692, 2022. https://arxiv.org/abs/2104.00629
- **[Cerda2018]** CERDA, P.; VAROQUAUX, G.; KÉGL, B. Similarity encoding for learning with dirty categorical variables. *Machine Learning*, v. 107, p. 1477–1494, 2018.
- **[Hollmann2025]** HOLLMANN, N. et al. Accurate predictions on small data with a tabular foundation model. *Nature*, v. 637, p. 319–326, 2025. https://pubmed.ncbi.nlm.nih.gov/39780007/
- **[Frank2001]** FRANK, E.; HALL, M. A simple approach to ordinal classification. In: *European Conference on Machine Learning (ECML)*, 2001. p. 145–156.
- **[Gutierrez2016]** GUTIÉRREZ, P. A. et al. Ordinal regression methods: survey and experimental study. *IEEE Transactions on Knowledge and Data Engineering*, v. 28, n. 1, p. 127–146, 2016.
- **[Cruzamento]** Arquivo `dados/cruzamento_matriz_protocolo.txt` (PROTEA-M): faixas de pontuação PROC → nível da Matriz definidas por especialista (10–20 → 1; 21–40 → 2; 41–60 → 3; 61–80 → 4; 81–100 → 5; 101–120 → 6; 121–150 → 7).
- **[Dominio]** Arquivo `dados/marsoch/marsoch.csv` (PROTEA-M): modelo de domínio validado por especialistas (valores aceitos de cada item PROC/Matriz).
- **[CEFC]** SOUZA, D. M.; FERNANDES, S. M. M.; CORREIA. CEFC – Calibrated Explanation Fault Containment for Dependable Explainable AI. Submetido ao *IEEE Access* (em revisão).

## Apêndice A. Mapeamentos em JSON

```json
{
  "nivel_matriz": {
    "1": "Comportamento pré-intencional",
    "2": "Comportamento intencional",
    "3": "Comunicação não convencional",
    "4": "Comunicação convencional",
    "5": "Símbolos concretos",
    "6": "Símbolos abstratos",
    "7": "Linguagem"
  },
  "alvo_binario": {
    "0": "pré-simbólico (I–IV)",
    "1": "simbólico (V–VII)"
  },
  "canal_comunicacao": {
    "0": "corporal/gestual não simbólico",
    "1": "gestos convencionais e vocalizações",
    "2": "símbolos concretos (fotos, objetos, pantomima)",
    "3": "símbolos abstratos sem fala (pictogramas, sinais, escrita)",
    "4": "fala"
  },
  "frequencia (dialógicas e funções)": {
    "0": "ausente",
    "1": "presente raramente",
    "2": "presente frequentemente"
  },
  "gestos": {
    "0": "ausência de gestos comunicativos",
    "1": "gestos não simbólicos elementares (pegar na mão e levar, cutucar, puxar)",
    "2": "gestos não simbólicos convencionais (apontar, negar com a cabeça, chamar com a mão)",
    "3": "gestos simbólicos"
  },
  "vocalizacoes": {
    "0": "ausência de vocalizações",
    "1": "somente vocalizações não articuladas",
    "2": "vocalizações não articuladas e articuladas com entonação da língua (jargão)"
  },
  "compreensao_verbal": {
    "0": "não apresenta respostas à linguagem",
    "1": "responde assistematicamente",
    "2": "atende quando é chamado",
    "3": "compreende ordens situacionais com uma ação, acompanhadas de gestos",
    "4": "compreende ordens situacionais com uma ação, sem gestos",
    "5": "compreende ordens com até duas ações",
    "6": "compreende ordens com três ou mais ações, solicitações e comentários somente quando se referem a objetos, pessoas ou situações presentes",
    "7": "compreende ordens com três ou mais ações, solicitações e comentários que se referem a objetos, pessoas ou situações ausentes"
  },
  "manipulacao_objetos": {
    "0": "não se interessa pelos objetos",
    "1": "desiste da atividade quando surge algum obstáculo",
    "2": "atua sobre os objetos de modo repetitivo ou estereotipado (põe tudo na boca, joga)",
    "3": "explora os objetos por meio de poucas ações",
    "4": "tempo de atenção curto, explorando os objetos de modo rápido e superficial",
    "5": "persiste na atividade quando surge algum obstáculo, tentando superá-lo",
    "6": "explora os objetos um a um de modo diversificado",
    "7": "atua sobre dois ou mais objetos ao mesmo tempo, relacionando-os de maneira diversificada"
  },
  "simbolismo": {
    "0": "não apresenta conduta simbólica, somente sensório-motora",
    "1": "faz uso convencional dos objetos",
    "2": "apresenta esquemas simbólicos (concentrados no próprio corpo)",
    "3": "usa bonecos ou outros parceiros no brinquedo simbólico",
    "4": "organiza ações simbólicas em uma sequência",
    "5": "cria símbolos fazendo uso de objetos substitutos ou gestos simbólicos para representar objetos ausentes",
    "6": "faz uso da linguagem verbal para relatar o que está acontecendo na situação do brincar"
  },
  "organizacao_brinquedo": {
    "0": "manipula os objetos sem uma organização dos mesmos",
    "1": "organiza as miniaturas em pequenos grupos, reproduzindo situações parciais, mas sem uma organização de todo o conjunto (ex.: cadeiras colocadas em volta da mesa)",
    "2": "faz pequenos agrupamentos de dois ou três objetos (ex.: xícara ao lado da colher)",
    "3": "enfileira os objetos (coloca um ao lado do outro, como se fizesse uma fila ou linha)",
    "4": "organiza os objetos distribuindo-os de modo a configurar os diversos cômodos da casa",
    "5": "agrupa os objetos em categorias definidas, formando classes",
    "6": "seria os objetos de acordo com diferenças (ex.: do maior para o menor)"
  },
  "imitacao_gestual": {
    "0": "não reage",
    "1": "imita gestos visíveis no próprio corpo",
    "2": "imita gestos não visíveis no próprio corpo (ex.: segurar a orelha, mostrar a língua)"
  },
  "imitacao_sonora": {
    "0": "não reage",
    "1": "imita sílabas",
    "2": "imita onomatopeias",
    "3": "imita palavras",
    "4": "imita frases"
  },
  "habilidades_expressivas": {
    "0": "não apresenta comunicação intencional",
    "1": "comunicação intencional com funções primárias, restrita participação em atividade dialógica por meios não verbais e não simbólicos",
    "2": "comunicação intencional plurifuncional, ampla participação em atividade dialógica por meios não verbais, mas simbólicos",
    "3": "comunicação intencional plurifuncional, ampla participação em atividade dialógica por meios verbais, mas ligados ao contexto imediato",
    "4": "comunicação intencional plurifuncional, ampla participação em atividade dialógica por meios verbais, não ligados ao contexto imediato"
  },
  "compreensao_linguagem_verbal": {
    "0": "não demonstra compreensão da linguagem oral",
    "1": "compreende somente ordens com uma ação ligadas ao contexto imediato",
    "2": "compreende ordens com até duas ações ligadas ao contexto imediato",
    "3": "compreende ordens com três ou mais ações e comentários ligados somente ao contexto imediato",
    "4": "compreende ordens com três ou mais ações e comentários não ligados ao contexto imediato"
  },
  "desenvolvimento_cognitivo": {
    "0": "sensório-motor – fases iniciais",
    "1": "sensório-motor – fases avançadas",
    "2": "transição entre sensório-motor e representativo",
    "3": "representativo"
  },
  "meio_com_oralidade": {
    "0": "não se aplica",
    "1": "palavras isoladas contextuais",
    "2": "palavras isoladas referenciais",
    "3": "enunciados de duas palavras",
    "4": "frases telegráficas com 3 ou mais palavras de categorias diferentes",
    "5": "relato de experiências imediatas com frases com 5/6 palavras sem omissões de elementos",
    "6": "relato verbal de experiências não imediatas"
  },
  "contextualizacao_linguagem": {
    "0": "não se aplica",
    "1": "linguagem refere-se somente a situações imediatas e concretas",
    "2": "linguagem descreve a ação que está sendo realizada e faz referências ao passado e/ou futuro imediato sem ultrapassar o contexto imediato",
    "3": "linguagem vai além da situação imediata, referindo-se a eventos mais distantes no tempo"
  },
  "comp_*": {
    "comp_01": "chorar, gritar e empurrar",
    "comp_02": "movimentos de braços (empurrar, arremessar para longe)",
    "comp_03": "movimentos de cabeça (virar a cabeça para o lado, puxar a cabeça para trás)",
    "comp_04": "afastar-se da pessoa ou do objeto",
    "comp_05": "sorriso",
    "comp_06": "olhar para a pessoa",
    "comp_07": "olha para o item desejado",
    "comp_08": "pega o item desejado",
    "comp_09": "aborda as pessoas",
    "comp_10": "pega a sua mão",
    "comp_11": "te toca",
    "comp_12": "estende a mão ou te toca",
    "comp_13": "lhe entrega o item indesejado",
    "comp_14": "guia a sua mão até o item desejado ou o puxa até ele",
    "comp_15": "toca no objeto desejado (sem o pegar)",
    "comp_16": "levanta a mão ou estende a mão em sua direção (para cima)",
    "comp_17": "vocalizações específicas",
    "comp_18": "o olhar alterna entre você e o item desejado",
    "comp_19": "beijos, abraços, tapinhas de felicidade",
    "comp_20": "te convida a vir",
    "comp_21": "apontar, direcionar a mão ao objeto",
    "comp_22": "balança a cabeça negativamente",
    "comp_23": "acena com a cabeça",
    "comp_24": "acena com a cabeça dizendo sim",
    "comp_25": "acena com oi ou tchau",
    "comp_26": "dá de ombros",
    "comp_27": "vocalização específica indicando sim e não",
    "comp_28": "faz pantomima da ação desejada",
    "comp_29": "imita o som do item desejado",
    "comp_30": "indica foto ou desenho representando uma saudação",
    "comp_31": "rejeita foto ou desenho do item indesejado",
    "comp_32": "símbolos de objeto rejeitado representando o item indesejado",
    "comp_33": "palavra falada",
    "comp_34": "sinalização manual",
    "comp_35": "palavra escrita",
    "comp_36": "símbolo abstrato em 3D",
    "comp_37": "símbolo abstrato bidimensional",
    "comp_38": "combina dois ou mais símbolos (tudo bem, quero não, pegar mais)"
  },
  "suporte_necessario": {
    "0": "Total",
    "1": "Parcial",
    "2": "Independente"
  },
  "sens_*": {
    "0": "desempenho típico",
    "1": "diferença provável",
    "2": "diferença definitiva"
  },
  "reat_*": {
    "0": "hiporreativo",
    "1": "típico",
    "2": "hiper-reativo"
  },
  "hs_representacao_visual": {
    "0": "fotografias reais do próprio ambiente da criança + objeto de referência concreto apresentado junto",
    "1": "fotografias reais com gesto convencional modelado (apontar, acenar, balançar a cabeça)",
    "2": "fotografias ou desenhos realistas (símbolos concretos: parecem com o que representam)",
    "3": "pictogramas (símbolos abstratos) acompanhados da palavra escrita",
    "4": "ilustrações com frases curtas (linguagem: combinação de símbolos)"
  },
  "hs_texto": {
    "0": "sem texto na página: o adulto narra",
    "1": "uma palavra-chave por quadro",
    "2": "frase curta por quadro (até 5 palavras)",
    "3": "frases simples por quadro (até 10 palavras)"
  },
  "hs_mediacao_adulto": {
    "0": "adulto lê, modela e conduz fisicamente cada passo",
    "1": "adulto lê e aponta cada quadro; criança observa e imita",
    "2": "leitura compartilhada: criança acompanha e responde"
  }
}
```
