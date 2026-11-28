# -*- coding: utf-8 -*-
"""Escreve v2/codebook.md a partir das regras de gerar_marsoch_v2.py (mantém código e documentação em sincronia)."""
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))

REFS = {
    "Zorzi2004": "ZORZI, J. L.; HAGE, S. R. V. *PROC – Protocolo de Observação Comportamental: avaliação de linguagem e aspectos cognitivos infantis*. São José dos Campos: Pulso, 2004.",
    "Barroso2012": "BARROSO, V. *PROC – Protocolo de Observação Comportamental* (transcrição do formulário de Zorzi & Hage, 2004, com a pontuação por item). Blog Fga. Vanessa Barroso, 28 jan. 2012. https://fonovanessabarroso.blogspot.com/2012/01/proc-protocolo-de-observacao.html (fonte secundária; conferir com o livro).",
    "Hage2012": "HAGE, S. R. V.; PEREIRA, T. C.; ZORZI, J. L. Protocolo de Observação Comportamental – PROC: valores de referência para uma análise quantitativa. *Revista CEFAC*, v. 14, n. 4, 2012. http://www.scielo.br/j/rcefac/a/Sp83Rb7WDg7K4t7BQZnFXpM/",
    "Rowland2011": "ROWLAND, C. Using the Communication Matrix to assess expressive skills in early communicators. *Communication Disorders Quarterly*, v. 32, n. 3, p. 190–201, 2011.",
    "Rowland2010": "ROWLAND, C.; FRIED-OKEN, M. Communication Matrix: a clinical and research assessment tool targeting children with severe communication disorders. *Journal of Pediatric Rehabilitation Medicine*, v. 3, n. 4, p. 319–329, 2010.",
    "MatrixProfile": "DESIGN TO LEARN / OHSU. *Communication Matrix – profile* (idades típicas por nível: I 0–3 m; II 3–8 m; III 6–12 m; IV 12–18 m; V 12–24 m; VI 18–24 m; VII 24+ m). https://wvde.us/media/2965/comm-matrix-profilecopy ; https://communicationmatrix.org/Matrix/Pages/ResearchBasis",
    "Dunn1997": "DUNN, W. The impact of sensory processing abilities on the daily lives of young children and their families: a conceptual model. *Infants & Young Children*, v. 9, n. 4, p. 23–35, 1997.",
    "Dunn2002": "DUNN, W. *Infant/Toddler Sensory Profile: user's manual*. San Antonio: Psychological Corporation, 2002. (0–36 meses; classificação típico / diferença provável / diferença definitiva.) https://www.pearsonclinical.co.uk/content/dam/school/global/clinical/us/assets/sensory-profile/itsp-technical-report.pdf",
    "Dunn2014": "DUNN, W. *Sensory Profile 2: user's manual*. Bloomington: Pearson, 2014. (Família 0–14 anos; quadrantes registro, busca, sensibilidade, evitação.)",
    "McIntosh1999": "McINTOSH, D. N.; MILLER, L. J.; SHYU, V.; DUNN, W. Development and validation of the Short Sensory Profile. In: DUNN, W. *Sensory Profile manual*. San Antonio: Psychological Corporation, 1999. p. 59–73.",
    "Tomchek2007": "TOMCHEK, S. D.; DUNN, W. Sensory processing in children with and without autism: a comparative study using the Short Sensory Profile. *American Journal of Occupational Therapy*, v. 61, n. 2, p. 190–200, 2007. https://pubmed.ncbi.nlm.nih.gov/17436841/",
    "BenSasson2007": "BEN-SASSON, A. et al. Extreme sensory modulation behaviors in toddlers with autism spectrum disorders. *American Journal of Occupational Therapy*, v. 61, n. 5, p. 584–592, 2007. https://bu.edu/autism/files/2010/03/Ben-Sasson-et-al._Sensory-Mod.-Toddlers-ASD_20071.pdf",
    "BenSasson2009": "BEN-SASSON, A. et al. A meta-analysis of sensory modulation symptoms in individuals with autism spectrum disorders. *Journal of Autism and Developmental Disorders*, v. 39, p. 1–11, 2009.",
    "DSM5": "AMERICAN PSYCHIATRIC ASSOCIATION. *Diagnostic and Statistical Manual of Mental Disorders* (DSM-5). 5. ed. 2013. Critério B4 (hiper ou hiporreatividade a estímulos sensoriais) e níveis de suporte.",
    "Maenner2023": "MAENNER, M. J. et al. Prevalence and characteristics of autism spectrum disorder among children aged 8 years – ADDM Network, 2020. *MMWR Surveillance Summaries*, v. 72, n. 2, 2023. (ASD ≈ 3,8 vezes mais frequente em meninos.)",
    "Tager2013": "TAGER-FLUSBERG, H.; KASARI, C. Minimally verbal school-aged children with autism spectrum disorder: the neglected end of the spectrum. *Autism Research*, v. 6, n. 6, p. 468–478, 2013. (≈ 25–30% permanecem minimamente verbais.)",
    "Gray2015": "GRAY, C. *The New Social Story Book*. 15th anniversary ed. Arlington: Future Horizons, 2015. (Critérios Social Stories™ 10.2.) https://www.actcommunity.ca/wp-content/uploads/2019/08/Handout-6-Slides-per-Page-39-Pages.pdf",
    "Aspect2025": "AUTISM SPECTRUM AUSTRALIA (Aspect). *Autism Friendly Design Guide*. 2025. https://www.aspect.org.au/uploads/documents/Aspect-Autism-Friendly-Design-Guide-July-2025.pdf",
    "Samejima1969": "SAMEJIMA, F. Estimation of latent ability using a response pattern of graded scores. *Psychometrika Monograph Supplement*, n. 17, 1969.",
    "Gebru2021": "GEBRU, T. et al. Datasheets for datasets. *Communications of the ACM*, v. 64, n. 12, p. 86–92, 2021.",
    "Grinsztajn2022": "GRINSZTAJN, L.; OYALLON, E.; VAROQUAUX, G. Why do tree-based models still outperform deep learning on typical tabular data? *NeurIPS Datasets and Benchmarks*, 2022. https://arxiv.org/abs/2207.08815",
    "Shi2021": "SHI, X. et al. Benchmarking multimodal AutoML for tabular data with text fields. *NeurIPS Datasets and Benchmarks*, 2021. https://arxiv.org/abs/2111.02705",
    "Pargent2022": "PARGENT, F. et al. Regularized target encoding outperforms traditional methods in supervised machine learning with high cardinality features. *Computational Statistics*, v. 37, p. 2671–2692, 2022. https://arxiv.org/abs/2104.00629",
    "Cerda2018": "CERDA, P.; VAROQUAUX, G.; KÉGL, B. Similarity encoding for learning with dirty categorical variables. *Machine Learning*, v. 107, p. 1477–1494, 2018.",
    "Hollmann2025": "HOLLMANN, N. et al. Accurate predictions on small data with a tabular foundation model. *Nature*, v. 637, p. 319–326, 2025. https://pubmed.ncbi.nlm.nih.gov/39780007/",
    "Frank2001": "FRANK, E.; HALL, M. A simple approach to ordinal classification. In: *European Conference on Machine Learning (ECML)*, 2001. p. 145–156.",
    "Gutierrez2016": "GUTIÉRREZ, P. A. et al. Ordinal regression methods: survey and experimental study. *IEEE Transactions on Knowledge and Data Engineering*, v. 28, n. 1, p. 127–146, 2016.",
    "Cruzamento": "Arquivo `dados/cruzamento_matriz_protocolo.txt` (PROTEA-M): faixas de pontuação PROC → nível da Matriz definidas por especialista (10–20 → 1; 21–40 → 2; 41–60 → 3; 61–80 → 4; 81–100 → 5; 101–120 → 6; 121–150 → 7).",
    "Dominio": "Arquivo `dados/marsoch/marsoch.csv` (PROTEA-M): modelo de domínio validado por especialistas (valores aceitos de cada item PROC/Matriz).",
    "CEFC": "SOUZA, D. M.; FERNANDES, S. M. M.; CORREIA. CEFC – Calibrated Explanation Fault Containment for Dependable Explainable AI. Submetido ao *IEEE Access* (em revisão).",
}


def pct(n, tot):
    return f"{100 * n / tot:.1f}%"


def escrever(caminho, g, est):
    v1 = g.v1
    L = []
    a = L.append
    N = est["n"]

    a(f"# MARSOCH v{g.VERSAO} — Codebook\n")
    a("**MARSOCH** (*Machine Learning Repository to Social Histories*) é a base de dados do framework **PROTEA-M**. "
      "Esta versão integra três referências clínicas numa única tabela pronta para aprendizado de máquina:")
    a("1. **PROC**, Protocolo de Observação Comportamental [Zorzi2004; Hage2012], que avalia habilidades comunicativas, compreensão da linguagem oral e aspectos cognitivos de crianças de 12 a 48 meses;")
    a("2. **Communication Matrix** [Rowland2010; Rowland2011], que classifica a comunicação expressiva em 7 níveis;")
    a("3. **Perfil sensorial**, no modelo de quadrantes de Dunn [Dunn1997; Dunn2002; Dunn2014], com a reatividade por modalidade sensorial (critério B4 do DSM-5) [DSM5].\n")
    a("A base atende três usos do PROTEA-M:\n")
    a("| Uso | O que a base fornece |\n|---|---|")
    a("| **Módulo preditivo** | Entradas estruturadas e interpretáveis e o alvo `nivel_matriz` (1–7, balanceado), para os modelos da tese (ELM, ensemble de ELM, SVM, kNN, árvore de decisão) e outros |")
    a("| **CEFC** (artigo IEEE Access) [CEFC] | O alvo binário `alvo_binario` (pré-simbólico × simbólico), um subconjunto binário exatamente balanceado, variáveis com nome clínico para as explicações e a relevância verdadeira de cada variável, conhecida pelo mecanismo gerador |")
    a("| **Módulo generativo** | A especificação de adaptação da História Social (`hs_*`) e o canal de comunicação, derivados do nível, da compreensão e do perfil sensorial. É o contrato entre os dois módulos |\n")
    a("> **Status da revisão clínica:** as regras, os valores e as pontuações foram derivados da literatura e aplicados computacionalmente. "
      "A revisão pela **Fga. Alexssandra Katherine** está **pendente**, e as decisões podem mudar depois dela. "
      "Todos os registros são **sintéticos**: nenhum dado pessoal real.\n")

    # ---------------------------------------------------------------
    a("## Sumário\n")
    for t in ["1. Arquivo e formato", "2. Decisões de projeto (resumo)", "3. Alvos", "4. Tarefas de aprendizado e colunas permitidas",
              "5. Variáveis de entrada: demografia", "6. Variáveis de entrada: habilidades dialógicas (PROC)",
              "7. Variáveis de entrada: funções comunicativas (PROC)", "8. Variáveis de entrada: meios de comunicação e oralidade",
              "9. Variáveis de entrada: comportamentos comunicativos (Matriz)", "10. Variáveis de entrada: simbolismo, compreensão e cognição (PROC)",
              "11. Variáveis de entrada: sínteses qualitativas do PROC", "12. Variáveis de entrada: contexto", "13. Variáveis de entrada: perfil sensorial",
              "14. Colunas derivadas: pontuação PROC e nível pela regra", "15. Especificação da História Social (`hs_*`)",
              "16. Partições e balanceamento", "17. Mecanismo gerador", "18. Uso com os modelos da tese e com o CEFC",
              "19. Resultados de referência", "20. Limitações", "21. Referências", "Apêndice A. Mapeamentos em JSON"]:
        a(f"- {t}")
    a("")

    # ---------------------------------------------------------------
    a("## 1. Arquivo e formato\n")
    a(f"- Arquivo: `marsoch_v2.csv`. CSV com separador **vírgula**, UTF-8 sem BOM, cabeçalho na 1ª linha.")
    a(f"- **{N} linhas** (uma criança sintética por linha) e **{est['n_colunas']} colunas**.")
    a("- Todas as colunas são **numéricas inteiras**, exceto `id`. O significado de cada código está neste codebook e no Apêndice A.")
    a("- Sem valores ausentes. Quando um campo não se aplica à criança (por exemplo, meio oral de uma criança que não fala), o valor é o código 0 = \"não se aplica\".")
    a(f"- Gerado por `dados/marsoch/gerar_marsoch_v2.py` (biblioteca padrão do Python), com semente **{g.SEMENTE}**. A execução é determinística: gera o mesmo arquivo byte a byte.")
    a("- Os itens e a pontuação PROC da v2.1 estão em `gerar_marsoch_v2.py` (seção 14). De `dados/marsoch/gerar_marsoch.py` (v1) são reaproveitados as categorias dos itens, os comportamentos da Matriz, o contexto, a oralidade por nível e a tabela de cruzamento.")
    a("- **A base é agnóstica ao cenário.** Ela descreve só a criança: perfil comunicativo, perfil sensorial e o formato de História Social adequado a ela. O cenário (enchente, incêndio, deslizamento, ida ao médico…) é escolhido no módulo generativo, que aplica as restrições `hs_*` aos estímulos daquele cenário.\n")
    a("### 1.1 Versão textual (`marsoch_v2_texto.xlsx`)\n")
    a(f"- Mesmas **{N} crianças**, mesmos `id`s e mesma ordem de `marsoch_v2.csv`, com cada código substituído pelo texto correspondente do dicionário deste codebook (Apêndice A). "
      f"Planilha Excel com uma aba, **{len(g.COLUNAS_TEXTO)} colunas**, já separada em colunas: cabeçalho em negrito, 1ª linha e coluna `ID` congeladas, filtro em todas as colunas e larguras ajustadas. Idade, pontuações PROC e fold são células numéricas.")
    a("- Serve para leitura humana e para a revisão clínica. **Para treinar modelos, use `marsoch_v2.csv`**: os scripts e o módulo preditivo leem CSV.")
    a("- Gerada pelo próprio `gerar_marsoch_v2.py`, só com a biblioteca padrão do Python (sem dependências) e com resultado idêntico byte a byte a cada execução.")
    a("- Os cabeçalhos seguem os nomes do `marsoch.csv`, com a grafia corrigida (ex.: \"response ao interlocutor\" → \"Responde ao interlocutor\"; \"lingaguem\" → \"linguagem\"). Os valores usam a mesma grafia corrigida das listas de categorias.")
    a("- Correspondência com a versão numérica:")
    a("  - itens ordinais (habilidades dialógicas, funções, gestos, vocalizações, compreensão, manipulação, simbolismo, brinquedo, imitação, sínteses do PROC, suporte): o código *k* vira a *k*-ésima categoria (contando de 0);")
    a("  - one-hot (`ambiente_*`, `parceiro_*`): uma única coluna com o valor marcado;")
    a(f"  - multi-hot (`comp_01`…`comp_38`): uma coluna \"Descrição do comportamento\" com os comportamentos presentes separados por \" | \" (\"{g.SEM_COMPORTAMENTO}\" se nenhum);")
    a("  - `sexo_f`: masculino/feminino; `usa_oralidade` e `subconjunto_binario`: não/sim; nível em algarismos romanos mais uma coluna com o nome do nível;")
    a("  - perfil sensorial: \"desempenho típico\", \"diferença provável\", \"diferença definitiva\" e \"hiporreativo\", \"típico\", \"hiper-reativo\";")
    a(f"  - `hs_*`: a instrução por extenso (seção 15); restrições com 0 aparecem como \"{g.NAO_APLICAR}\".")
    a("- Pontuações PROC, idade e fold continuam numéricas. A única coluna que não existe na versão numérica é \"Nome do nível da Matriz\", para facilitar a leitura.")
    a("- A conversão é 1:1 e reversível: decodificar o texto de volta reproduz `marsoch_v2.csv` sem nenhuma diferença.\n")

    # ---------------------------------------------------------------
    a("## 2. Decisões de projeto (resumo)\n")
    a("| # | Decisão | Justificativa | Fonte |\n|---|---|---|---|")
    dec = [
        ("Alvo principal = nível da Communication Matrix (1–7)", "É o perfil comunicativo expressivo, num instrumento consolidado de 7 níveis ordenados", "Rowland2010; Rowland2011"),
        ("Alvo binário = pré-simbólico (I–IV) × simbólico (V–VII)", "A própria Matriz separa os níveis em pré-simbólicos (sem símbolos) e simbólicos. O CEFC opera com classificação binária", "Rowland2011; CEFC"),
        (f"{g.N_POR_NIVEL} registros por nível (total {N})", "7 classes exatamente balanceadas; volume suficiente para o protocolo do CEFC (30% treino / 50% calibração / 20% teste, certificação com n mínimo de 19 a 29)", "CEFC"),
        ("Subconjunto binário balanceado (1.500 × 1.500)", "4 níveis pré-simbólicos contra 3 simbólicos dariam 57/43 na base inteira. Sorteando 375 por nível I–IV, estratificados por fold, as duas classes ficam iguais", "—"),
        ("Idade 12–48 meses; mínimo de 18 m no nível VI e 24 m no nível VII", "Faixa de aplicação do PROC; idades típicas de surgimento dos níveis da Matriz. No TEA há atraso, então níveis baixos aparecem em qualquer idade", "Hage2012; MatrixProfile"),
        ("Sexo ≈ 4:1 (80% M / 20% F) em todos os níveis", "Proporção observada no TEA", "Maenner2023"),
        ("Probabilidade de usar fala por nível: 0 / 0 / 0 / 10 / 40 / 70 / 85%", "Parte das crianças com TEA permanece minimamente verbal e se comunica por sinais, pictogramas ou escrita", "Tager2013; Rowland2011"),
        ("Representação estruturada: ordinal + one-hot + multi-hot, sem embeddings de texto", "Campos fechados e limpos (3–8 categorias), muitas escalas com ordem; com 200 a 3.500 registros, codificações simples e preservação da ordem superam embeddings", "Grinsztajn2022; Shi2021; Pargent2022; Cerda2018"),
        ("Alvo tratado como ordinal (métricas: kappa ponderado quadrático e erro absoluto médio, além de acurácia)", "Errar o nível por 1 é menos grave que errar por 5", "Frank2001; Gutierrez2016"),
        ("Perfil sensorial pelo modelo de quadrantes de Dunn + reatividade por modalidade", "O PROC e a Matriz não avaliam processamento sensorial, mas a história precisa evitar gatilhos sensoriais (sons altos, luzes, contato, movimento), seja qual for o cenário", "Dunn1997; Dunn2002; Dunn2014; DSM5"),
        ("Perfil sensorial independente do nível comunicativo", "Os sintomas sensoriais no TEA são frequentes em toda a faixa de gravidade; o perfil sensorial é insumo do generativo, não preditor do nível", "BenSasson2009; Tomchek2007"),
        ("Especificação `hs_*` derivada por regras, não aprendida", "Traduz o perfil em decisões de formato da história (imagem, texto, nº de quadros, restrições sensoriais), seguindo os critérios de Carol Gray e guias de design amigável ao autismo", "Gray2015; Aspect2025; Rowland2011"),
        ("Pontuação PROC por item conforme o formulário (70/60/70 = 200)", "Pontos de cada categoria transcritos do formulário do PROC; máximos por área confirmados no artigo de valores de referência. A regra de cada subseção (soma, nível mais alto ou acumulada) foi escolhida por ser a única que reproduz o máximo impresso", "Zorzi2004; Barroso2012; Hage2012"),
        ("Itens do PROC ausentes no `marsoch.csv` foram incluídos: intenção comunicativa, imitação gestual e sonora, enunciados de duas palavras; gestos e vocalizações em colunas separadas", "Sem eles a pontuação não chega aos máximos do PROC (a imitação vale 20 dos 70 pontos cognitivos). A grafia e a estrutura seguem o formulário", "Zorzi2004; Barroso2012"),
        ("Base agnóstica ao cenário", "O perfil da criança não depende do desastre ou da situação. O cenário é parâmetro do módulo generativo, e as instruções `hs_*` são escritas de forma geral, com exemplos", "Gray2015"),
        ("Faixas do cruzamento estendidas para 0–200", "A tabela original vai de 10 a 150. Converter pontuação em categoria exige faixas sem lacunas: 0–20 → I e 121–200 → VII (VII é o teto da Matriz)", "Cruzamento"),
        ("Modelo gerador de resposta graduada (Samejima)", "Itens ordinais respondem a um traço latente, o nível comunicativo, com limiares por categoria: modelo clássico de teoria de resposta ao item para escalas ordenadas", "Samejima1969"),
        ("Folds 1–5 estratificados; teste = fold 5", "Protocolo reproduzível e comparável entre modelos", "Gebru2021"),
    ]
    for i, (d, j, f) in enumerate(dec, 1):
        a(f"| {i} | {d} | {j} | {f} |")
    a("")

    # ---------------------------------------------------------------
    a("## 3. Alvos\n")
    a("### 3.1 `nivel_matriz`: alvo principal (ordinal, 1–7)\n")
    a("Nível de comunicação expressiva da Communication Matrix [Rowland2011]. É o nível usado para **gerar** o perfil, portanto o rótulo verdadeiro do mecanismo gerador.\n")
    a("| Código | Nível | Definição (Rowland) | Idade típica de surgimento | Idade na base (mín / média / máx, meses) | Registros |\n|---|---|---|---|---|---|")
    defs = {
        1: ("Comportamento pré-intencional", "o comportamento expressa um estado (conforto, desconforto, fome) e não é dirigido a alguém; o adulto interpreta", "0–3 m"),
        2: ("Comportamento intencional", "o comportamento é intencional para agir sobre o ambiente, mas ainda não para se comunicar com alguém; o adulto interpreta a intenção", "3–8 m"),
        3: ("Comunicação não convencional", "comunicação intencional por gestos e vocalizações pré-simbólicos que não são socialmente convencionados (puxar a mão, empurrar)", "6–12 m"),
        4: ("Comunicação convencional", "gestos pré-simbólicos socialmente reconhecidos: apontar, acenar, balançar a cabeça, mostrar objetos", "12–18 m"),
        5: ("Símbolos concretos", "símbolos que se parecem com o que representam: fotos, objetos, pantomima, sons imitativos; usados isoladamente", "12–24 m"),
        6: ("Símbolos abstratos", "símbolos sem semelhança física com o referente: palavra falada, sinal manual, palavra escrita, pictograma abstrato; usados um de cada vez", "18–24 m"),
        7: ("Linguagem", "combina 2 ou 3 símbolos (concretos ou abstratos) com ordem que altera o significado", "24+ m"),
    }
    for n in range(1, 8):
        nm, df, it = defs[n]
        mi, me, ma = est["idade"][n]
        a(f"| {n} | {nm} | {df} | {it} | {mi} / {me} / {ma} | {est['por_nivel'][n]} |")
    a("\nOs níveis IV a VI podem coexistir na mesma criança [Rowland2011]. A base registra o nível predominante.\n")
    a("### 3.2 `alvo_binario`: alvo para o CEFC (0/1)\n")
    a("| Código | Classe | Níveis | Registros na base inteira | Registros no `subconjunto_binario` |\n|---|---|---|---|---|")
    b = est["binario"]
    a(f"| 0 | pré-simbólico | I–IV | {b['base_inteira_0']} | {b['classe_0']} |")
    a(f"| 1 | simbólico | V–VII | {b['base_inteira_1']} | {b['classe_1']} |")
    a("\nA separação pré-simbólico × simbólico é a fronteira conceitual central da Matriz [Rowland2011]. "
      "Para o protagonista da história, ela muda tudo: crianças pré-simbólicas precisam de fotos reais e de objetos de referência; crianças simbólicas compreendem pictogramas e palavras. "
      "**Para tarefas binárias balanceadas, filtre `subconjunto_binario == 1`.**\n")
    a("### 3.3 `canal_comunicacao`: canal expressivo predominante (derivado, 0–4)\n")
    a("| Código | Canal | Regra | Registros |\n|---|---|---|---|")
    regras_canal = ["nível I–III e não usa fala", "nível IV e não usa fala", "nível V e não usa fala",
                    "nível VI–VII e não usa fala", "usa fala (`usa_oralidade = 1`)"]
    for i, c in enumerate(g.CANAL):
        a(f"| {i} | {c} | {regras_canal[i]} | {est['dist']['canal_comunicacao'].get(i, 0)} |")
    a("\nInforma ao módulo generativo **por qual canal** a criança se expressa e, portanto, que tipo de resposta a história pode pedir. "
      "Deriva diretamente do nível e de `usa_oralidade`: não use essas colunas como entrada se `canal_comunicacao` for o alvo.\n")

    # ---------------------------------------------------------------
    a("## 4. Tarefas de aprendizado e colunas permitidas\n")
    a("| Tarefa | Alvo | Filtro de linhas | **Não use como entrada** |\n|---|---|---|---|")
    a("| Classificação ordinal de 7 níveis (principal) | `nivel_matriz` | todas | `alvo_binario`, `canal_comunicacao`, `proc_*`, `hs_*`, `fold`, `subconjunto_binario`, `id` |")
    a("| Classificação binária (CEFC) | `alvo_binario` | `subconjunto_binario == 1` | idem, e também `nivel_matriz` |")
    a("| Regressão da pontuação PROC | `proc_total` (ou uma das 3 áreas) | todas | `proc_*` restantes, alvos, `hs_*` |")
    a("| Canal de comunicação | `canal_comunicacao` | todas | `usa_oralidade`, `nivel_matriz`, `alvo_binario`, `proc_*`, `hs_*` |")
    a(f"\nPara as tarefas de nível, as **{est['n_entradas']} variáveis de entrada** são: demografia, habilidades dialógicas, funções comunicativas, oralidade e meios, comportamentos, simbolismo, compreensão e cognição, sínteses do PROC, contexto e perfil sensorial (seções 5–13).\n")
    a("**Relevância verdadeira (mecanismo gerador).** As variáveis marcadas como *relevantes* nas seções 5–13 são geradas a partir do nível latente. "
      "As marcadas como *irrelevantes* (sexo, ambiente, parceiro e todo o perfil sensorial) são independentes do nível. "
      "Isso serve de referência objetiva para avaliar explicações, por exemplo com o critério de sobreposição com a verdade do CEFC (`SyntheticGroundTruthCriterion`): um bom explicador não deveria colocar variáveis irrelevantes entre as mais importantes. "
      "`idade_meses` tem relevância **fraca**: só restringe o mínimo dos níveis VI e VII e o avanço dentro do nível VII.\n")

    # ---------------------------------------------------------------
    def tabela_item(col, cats, pts=None, fonte="", rel=True, extra=""):
        a(f"#### `{col}`\n")
        if extra:
            a(extra + "\n")
        a(f"- Relevância verdadeira para o nível: **{'relevante' if rel else 'irrelevante'}**. Fonte: {fonte}.")
        if pts is not None:
            a(f"- Pontos PROC por código: {', '.join(str(p) for p in pts)}.")
        if col in g.ITEM and g.ITEM[col][6]:
            regra = {"item": "pontos da categoria marcada; os itens da subseção são somados",
                     "maior": "pontos do nível mais alto atingido",
                     "acumulada": "soma dos pontos de todos os níveis até o atingido (" +
                                  ", ".join(str(g.pontos_item(col, k)) for k in range(len(cats))) + ")"}[g.ITEM[col][6]]
            a(f"- Regra de pontuação: {regra}.")
        cab = "| Código | Valor | Total |" + "".join(f" N{n} |" for n in range(1, 8))
        a("\n" + cab)
        a("|---|---|---|" + "---|" * 7)
        for i, c in enumerate(cats):
            tot = est["dist"][col].get(i, 0)
            pn = "".join(f" {est['por_nivel_col'][col][n].get(i, 0)} |" for n in range(1, 8))
            a(f"| {i} | {c} | {tot} ({pct(tot, N)}) |{pn}")
        a("")

    ITEM = g.ITEM
    a("## 5. Variáveis de entrada: demografia\n")
    a("#### `idade_meses`\n")
    a("Idade em meses, inteiro de 12 a 48 (a faixa do PROC [Hage2012]). Sorteada de forma uniforme entre a idade mínima do nível (12 meses nos níveis I–V, 18 no VI, 24 no VII [MatrixProfile]) e 48. No nível VII, crianças mais velhas tendem a estar mais adiantadas (ver seção 17). Relevância verdadeira: **fraca**.\n")
    a("| Nível | mín | média | máx |\n|---|---|---|---|")
    for n in range(1, 8):
        mi, me, ma = est["idade"][n]
        a(f"| {n} | {mi} | {me} | {ma} |")
    a("\n#### `sexo_f`\n")
    a(f"0 = masculino, 1 = feminino. {est['sexo_f']} meninas ({pct(est['sexo_f'], N)}), exatamente 20% em cada nível, refletindo a proporção ≈ 4:1 do TEA [Maenner2023]. Relevância verdadeira: **irrelevante**.\n")

    a("## 6. Variáveis de entrada: habilidades dialógicas (PROC)\n")
    a("Bloco **1a, habilidades dialógicas**, do PROC (área expressiva, máximo 20) [Zorzi2004; Barroso2012]. Escala de frequência observada durante a sessão: 0 = ausente, 1 = presente raramente, 2 = presente frequentemente (0 / 2 / 4 pontos). "
      "O nome original da coluna em `marsoch.csv` aparece entre parênteses. `intencao_comunicativa` é item do PROC que **não estava** no `marsoch.csv` e foi incluído na v2.1: ausente no nível I (pré-intencional) e presente a partir do nível III.\n")
    for col in g.COLS_DIALOGO:
        it = ITEM[col]
        tabela_item(col, it[2], it[4], "PROC [Zorzi2004]; domínio [Dominio]", True,
                    f"(`{it[1].strip()}`). Limiares de geração (em unidades de nível latente): {it[3]}.")

    a("## 7. Variáveis de entrada: funções comunicativas (PROC)\n")
    a("Funções comunicativas do PROC [Zorzi2004]: com que finalidade a criança se comunica. A ordem de surgimento segue o desenvolvimento pragmático. "
      "Primeiro vêm as funções instrumental (obter) e de protesto (recusar), que correspondem às razões \"recusar\" e \"obter\" da Matriz [Rowland2011]. "
      "Depois a interativa (social). Por fim, as simbólicas: nomeação, informativa, heurística (perguntar) e narrativa. Mesma escala 0/1/2. Bloco **1b** do PROC, máximo 15: 0 / 1 / 2 pontos por função e 0 / 1 / 3 na narrativa [Barroso2012].\n")
    for col in g.COLS_FUNCOES:
        it = ITEM[col]
        tabela_item(col, it[2], it[4], "PROC [Zorzi2004]; Matriz [Rowland2011]", True,
                    f"(`{it[1].strip()}`). Limiares de geração: {it[3]}.")

    a("## 8. Variáveis de entrada: meios de comunicação e oralidade\n")
    a("#### `usa_oralidade`\n")
    a("0 = não usa fala, 1 = usa fala (palavras ou frases). Sorteada com probabilidade 0 / 0 / 0 / 10 / 40 / 70 / 85% nos níveis I a VII [Tager2013; Rowland2011]. Relevância: **relevante**. "
      "Coerência imposta: sem fala → `meio_com_oralidade = 0` e `contextualizacao_linguagem = 0`, nenhuma síntese expressiva verbal e nenhum relato verbal no brincar.\n")
    a("| Nível | % que usa fala |\n|---|---|")
    for n in range(1, 8):
        c = est["por_nivel_col"]["usa_oralidade"][n]
        a(f"| {n} | {pct(c.get(1, 0), sum(c.values()))} |")
    a("\n#### Bloco 1c do PROC: meios de comunicação (máximo 20)\n")
    a("No PROC os meios **sem oralidade** são duas colunas (gestos e vocalizações) e os **verbais**, uma terceira [Zorzi2004; Barroso2012]. "
      "Na v2.1 gestos e vocalizações viraram duas colunas ordinais (no `marsoch.csv` eram uma escolha única). Pontuação do bloco: gestos (até 5) + verbais (até 15) se a criança fala, ou gestos + vocalizações (até 2) se não fala, o que reproduz os máximos do formulário (7 sem fala, 20 com fala). "
      "Coerência imposta: nível I sem gestos comunicativos; nível IV com pelo menos gestos convencionais, que definem esse nível na Matriz [Rowland2011].\n")
    for col in g.COLS_MEIOS:
        it = ITEM[col]
        tabela_item(col, it[2], it[4], "PROC [Zorzi2004; Barroso2012]; Matriz [Rowland2011]", True,
                    f"(`{it[1]}`). Limiares de geração: {it[3]}.")
    tabela_item("meio_com_oralidade", g.MEIO_COM_ORAL, g.PONTOS_MEIO_COM_ORAL, "PROC [Zorzi2004; Barroso2012]", True,
                f"Meio de comunicação **com oralidade** (PROC, `MeiosDeComunicaçãoComOralidade`). Ordinal: de palavras isoladas até relato de experiências não imediatas. 0 = não se aplica (sem fala). \"Enunciados de duas palavras\" é categoria do PROC que não estava no `marsoch.csv` e foi incluída na v2.1. Pontos (nível mais alto): 7 / 7 / 9 / 11 / 13 / 15. Limiares de geração para quem fala: {g.LIMIARES_COM_ORAL[1:]}.")
    tabela_item("contextualizacao_linguagem", g.CONTEXTUALIZACAO, g.PONTOS_CONTEXTUALIZACAO, "PROC [Zorzi2004; Barroso2012]", True,
                f"Bloco **1d**, níveis de contextualização da linguagem (máximo 15): a fala se refere só ao imediato, ao passado/futuro imediato ou a eventos distantes. 0 = não se aplica. Limiares: {g.LIMIARES_CONTEXTUALIZACAO[1:]}.")

    a("## 9. Variáveis de entrada: comportamentos comunicativos (Matriz)\n")
    a("`comp_01` … `comp_38`: **multi-hot** (1 = a criança apresenta o comportamento). Cada criança tem de 1 a 3 comportamentos predominantes, sorteados entre os plausíveis para o seu nível. "
      "A lista vem do domínio validado [Dominio] e corresponde às categorias de comportamento da Communication Matrix [Rowland2011]: movimentos corporais, sons iniciais, expressões faciais, olhar, gestos simples, gestos convencionais, símbolos concretos, símbolos abstratos e linguagem. "
      "\"Palavra em braille\" foi **excluída**: o escopo do PROTEA-M não inclui crianças com deficiência visual. \"Palavra falada\" exige `usa_oralidade = 1`. Comportamentos simbólicos não orais (pictograma, sinal, escrita) têm peso maior para crianças sem fala. Relevância: **relevante**.\n")
    a("| Coluna | Comportamento | Níveis plausíveis | Total |" + "".join(f" N{n} |" for n in range(1, 8)))
    a("|---|---|---|---|" + "---|" * 7)
    for i, (t, o, lo, hi, eo, ps) in enumerate(v1.COMPORTAMENTOS):
        col = f"comp_{i + 1:02d}"
        tot = est["dist"][col].get(1, 0)
        pn = "".join(f" {est['por_nivel_col'][col][n].get(1, 0)} |" for n in range(1, 8))
        ex = " (exige fala)" if eo else (" (preferido sem fala)" if ps else "")
        a(f"| `{col}` | {t} | {lo}–{hi}{ex} | {tot} |{pn}")
    a("")

    a("## 10. Variáveis de entrada: simbolismo, compreensão e cognição (PROC)\n")
    a("Itens ordinais do PROC na área de compreensão (bloco 2, máximo 60) e na área cognitiva (blocos 3a manipulação, máximo 10; 3b simbolismo, 20; 3c brinquedo, 20; 3d imitação, 20) [Zorzi2004; Hage2012; Barroso2012]. A ordem das categorias segue a sequência de desenvolvimento descrita no protocolo e no domínio validado. "
      "Na v2.1, `compreensao_verbal` passou a separar ordens de uma ação com e sem gestos (30 e 40 pontos), como no formulário, e a **imitação** (gestual e sonora), que não estava no `marsoch.csv`, foi incluída. Imitar palavras ou frases exige fala.\n")
    for col in g.COLS_PROC_ORD:
        it = ITEM[col]
        tabela_item(col, it[2], it[4], "PROC [Zorzi2004; Hage2012]", True,
                    f"(`{it[1].strip()}`). Área PROC: {it[5]}. Limiares de geração: {it[3]}.")

    a("## 11. Variáveis de entrada: sínteses qualitativas do PROC\n")
    a("Classificações-síntese do PROC [Zorzi2004]. Não recebem pontos no PROC e são coerentes com os itens detalhados por regras duras:")
    a("- a compreensão-síntese é determinada pela compreensão verbal;")
    a("- o estágio cognitivo é compatível com o simbolismo;")
    a("- a expressão verbal exige fala;")
    a("- o nível I não tem comunicação intencional.\n")
    for col in g.COLS_SINTESE:
        it = ITEM[col]
        tabela_item(col, it[2], None, "PROC [Zorzi2004]", True, f"(`{it[1].strip()}`). Limiares: {it[3]}.")
    a("`desenvolvimento_cognitivo` também pode servir de alvo secundário (estágio cognitivo). Nesse caso, retire `simbolismo` das entradas.\n")

    a("## 12. Variáveis de entrada: contexto\n")
    a("#### `ambiente_casa`, `ambiente_clinica`, `ambiente_escola` (one-hot)\n")
    a("Ambiente da observação, sorteado de modo uniforme e independente do nível. Relevância: **irrelevante** (útil como controle). Totais: " +
      ", ".join(f"`{c}` = {est['dist'][c].get(1, 0)}" for c in g.COLS_AMB) + ".\n")
    a("#### `parceiro_familia`, `parceiro_professor`, `parceiro_amigo`, `parceiro_terapeuta` (one-hot)\n")
    a("Parceiro comunicacional, condicionado ao ambiente para manter a plausibilidade:\n")
    a("| Ambiente | Família | Professor | Amigo | Terapeuta |\n|---|---|---|---|---|")
    for k, nome in enumerate(v1.AMBIENTES):
        p = v1.PARCEIRO_POR_AMBIENTE[k]
        a(f"| {nome} | {p[0]:.2f} | {p[1]:.2f} | {p[2]:.2f} | {p[3]:.2f} |")
    a("\nRelevância: **irrelevante**. Totais: " + ", ".join(f"`{c}` = {est['dist'][c].get(1, 0)}" for c in g.COLS_PAR) + ".\n")
    tabela_item("suporte_necessario", v1.SUPORTES, None, "domínio [Dominio]; níveis de suporte do DSM-5 [DSM5]", True,
                f"Grau de suporte de que a criança precisa na comunicação. Ordinal: 0 = Total, 1 = Parcial, 2 = Independente. Limiares: {v1.LIMIARES_SUPORTE}.")

    a("## 13. Variáveis de entrada: perfil sensorial\n")
    a("O PROC e a Matriz não avaliam o processamento sensorial. Ele é indispensável para que a História Social não dispare **hiper-responsividade** nem **confusão**. "
      "Por isso foi incluído com base no **modelo de processamento sensorial de Dunn** [Dunn1997], usado no *Infant/Toddler Sensory Profile* (0–36 meses) [Dunn2002] e no *Sensory Profile 2* (até 14 anos) [Dunn2014]. "
      "Esses instrumentos cobrem a faixa de 12 a 48 meses da base. Diferenças sensoriais são muito frequentes no TEA: 42% a 88% nos estudos revisados e cerca de 90% em amostras pré-escolares avaliadas com o Short Sensory Profile [Tomchek2007; McIntosh1999]. "
      "Hiper ou hiporreatividade sensorial é critério diagnóstico B4 do DSM-5 [DSM5].\n")
    a("### 13.1 Quadrantes de Dunn (`sens_*`)\n")
    a("O modelo cruza **limiar neurológico** (alto ou baixo) com **estratégia de autorregulação** (passiva ou ativa). Cada quadrante é classificado como nos instrumentos: "
      "0 = desempenho típico, 1 = diferença provável, 2 = diferença definitiva [Dunn2002].\n")
    a("| Coluna | Quadrante | Limiar | Estratégia | O que significa | Implicação para a história | P(típico) / P(provável) / P(definitiva) na geração | Distribuição na base (0 / 1 / 2) |\n|---|---|---|---|---|---|---|---|")
    signif = {
        "sens_registro_baixo": ("alto", "passiva", "demora a perceber estímulos; parece não notar alarmes, chamados ou sinais de perigo", "estímulos de alerta claros e repetidos; reforço de segurança"),
        "sens_busca_sensorial": ("alto", "ativa", "procura estímulos intensos (água, fogo, movimento, barulho)", "regra explícita e literal sobre o comportamento seguro no cenário; ficar perto do adulto"),
        "sens_sensibilidade": ("baixo", "passiva", "percebe estímulos com intensidade; incomoda-se, distrai-se", "evitar estímulos intensos na história; antecipar os reais"),
        "sens_evitacao": ("baixo", "ativa", "evita ou foge de estímulos intensos; pode reagir com fuga", "quadro de autorregulação (fone, objeto de conforto) e antecipação"),
    }
    for col, nome, fator, p0, p1 in g.QUADRANTES:
        s = signif[col]
        d = est["dist"][col]
        a(f"| `{col}` | {nome} | {s[0]} | {s[1]} | {s[2]} | {s[3]} | {p0:.2f} / {p1:.2f} / {1 - p0 - p1:.2f} | {d.get(0, 0)} / {d.get(1, 0)} / {d.get(2, 0)} |")
    a(f"\n**Geração.** Dois fatores latentes independentes, um de limiar alto e um de limiar baixo. Cada quadrante = {g.CARGA_FATOR} × fator + ruído, o que dá uma correlação de cerca de {g.CARGA_FATOR ** 2:.2f} entre quadrantes do mesmo limiar, coerente com o modelo de Dunn. "
      f"Os cortes reproduzem as probabilidades da tabela. Resultado: **{pct(est['algum_sensorial_atipico'] * N, N)}** das crianças têm pelo menos um quadrante atípico, próximo dos ~90% relatados no TEA [Tomchek2007; BenSasson2009]. "
      "O perfil sensorial é **independente do nível comunicativo**: sintomas sensoriais ocorrem em toda a gravidade do TEA [BenSasson2009]. Relevância verdadeira para o nível: **irrelevante**. É insumo do módulo generativo.\n")
    a("### 13.2 Reatividade por modalidade (`reat_*`)\n")
    a("0 = hiporreativo, 1 = típico, 2 = hiper-reativo (critério B4 do DSM-5 [DSM5]; seções sensoriais do ITSP: auditiva, visual, tátil, vestibular, oral [Dunn2002]). "
      "A hiper-reatividade só ocorre se `sens_sensibilidade` ou `sens_evitacao` ≥ 1, e a hiporreatividade só se `sens_registro_baixo` ou `sens_busca_sensorial` ≥ 1. "
      "A probabilidade cresce com a intensidade do quadrante (× 1,3 na diferença provável e × 1,9 na definitiva para hiper; × 1,5 e × 2,4 para hipo). "
      "A reatividade **auditiva** tem a maior probabilidade de base, porque a intolerância a sons é das alterações mais frequentes no TEA [Tomchek2007; BenSasson2007].\n")
    a("| Coluna | Modalidade | Exemplos de gatilho (dependem do cenário escolhido no generativo) | P(hiper) base | P(hipo) base | Distribuição (0 hipo / 1 típico / 2 hiper) |\n|---|---|---|---|---|---|")
    gat = {"reat_auditiva": "sirenes, alarmes, trovão, gritos, alto-falantes (enchente, incêndio, evacuação)",
           "reat_visual": "luzes piscantes de viaturas, clarões, relâmpagos, fumaça",
           "reat_tatil": "roupa molhada, máscara ou colete, ser segurado ou carregado",
           "reat_vestibular": "barco, veículo em movimento, ser carregado no colo, escadas de emergência",
           "reat_oral": "cheiros fortes (fumaça, lama), comida diferente no abrigo"}
    for col, nome, ph, pl in g.MODALIDADES:
        d = est["dist"][col]
        a(f"| `{col}` | {nome} | {gat[col]} | {ph:.2f} | {pl:.2f} | {d.get(0, 0)} / {d.get(1, 0)} / {d.get(2, 0)} |")
    a("")

    a("## 14. Colunas derivadas: pontuação PROC e nível pela regra\n")
    a("**Não use como entrada** para prever o nível: são funções diretas do perfil e vazariam o alvo.\n")
    a("| Coluna | Faixa | Composição |\n|---|---|---|")
    a("| `proc_expressiva` | 0–70 | 1a dialógicas (5 itens × 0/2/4 = 20) + 1b funções (6 × 0/1/2 + narrativa 0/1/3 = 15) + 1c meios (gestos 0/1/2/5 + verbais 7–15 se fala, ou vocalizações 0/1/2 se não fala = 20) + 1d contextualização (5/10/15 = 15) |")
    a("| `proc_compreensao` | 0–60 | 2 `compreensao_verbal` (0, 10, 20, 30, 40, 50, 60, 60; nível mais alto) |")
    a("| `proc_cognitivo` | 0–70 | 3a `manipulacao_objetos` (até 10, nível mais alto) + 3b `simbolismo` (até 20, acumulada) + 3c `organizacao_brinquedo` (até 20, acumulada) + 3d imitação gestual (até 4) e sonora (até 16), acumulada |")
    a("| `proc_total` | 0–200 | soma das três áreas |\n")
    a("O nível pela regra PROC (`proc_total` convertido pela tabela de cruzamento) **não é gravado** na base, para não ser confundido com o nível verdadeiro `nivel_matriz`. Ele é usado só na geração (para descartar perfis incoerentes) e na validação, e pode ser recalculado a partir de `proc_total` com a tabela abaixo.\n")
    a("A divisão 70 / 60 / 70 = 200 pontos é a do PROC [Zorzi2004; Hage2012]. **Os pontos de cada item seguem o formulário** [Barroso2012]. A regra de cada subseção não está escrita nas fontes; foi escolhida a única que reproduz o máximo impresso: soma dos itens (1a, 1b), nível mais alto (1c, 1d, 2, 3a) e acumulada (3b, 3c, 3d; por exemplo, a imitação acumulada dá 1 + 3 + 2 + 3 + 5 + 6 = 20). "
      "**Conferir com o livro** [Zorzi2004]: a fonte dos pontos é uma transcrição secundária. "
      "Os limiares de geração foram calibrados para que cada nível caia na sua faixa do cruzamento. Para comparação, as crianças de 2 e 3 anos do estudo de referência pontuaram 51 e 58 (habilidades comunicativas), 51 e 59 (compreensão) e 32 e 45 (cognição) [Hage2012].\n")
    a("Tabela de cruzamento [Cruzamento], estendida para 0–200:\n")
    a("| `proc_total` | Nível pela regra | `proc_total` observado no nível (mín / média / máx) |\n|---|---|---|")
    for lo, hi, nv in v1.FAIXAS_PROC:
        mi, me, ma = est["proc"][nv]
        a(f"| {lo}–{hi} | {nv} | {mi} / {me} / {ma} |")
    a(f"\nConcordância entre `nivel_matriz` e o nível pela regra PROC: **{pct(est['concordancia_regra'] * N, N)} exata** e **{pct(est['dentro_1'] * N, N)} dentro de ±1 nível**. "
      "Perfis a mais de 1 nível de distância são descartados na geração. As divergências de 1 nível representam casos de fronteira, como acontece na avaliação clínica real.\n")

    a("## 15. Especificação da História Social (`hs_*`)\n")
    a("Contrato entre o módulo preditivo e o generativo. Cada coluna traduz o perfil em uma decisão de formato da História Social, para que a mensagem seja **interpretável no nível comunicativo da criança** e **não dispare hiper-responsividade nem confusão**. "
      "Na base, as colunas são calculadas a partir do nível **verdadeiro**. Em produção, são recalculadas a partir do nível **previsto** (ou do formato conservador, ver 15.3), da compreensão observada e do perfil sensorial informado. "
      "Para gerar as histórias valem as regras de Carol Gray (Social Stories™ 10.2) [Gray2015]:")
    a("- um único tema por história;")
    a("- frases descritivas em maior número que as de orientação;")
    a("- linguagem positiva e literal, em 1ª ou 3ª pessoa;")
    a("- formato adequado à idade, à atenção e à habilidade da criança.\n")
    a("**A especificação é agnóstica ao cenário.** O cenário (enchente, incêndio, deslizamento, evacuação, ida ao médico…) é configurado no módulo generativo, fora da base. "
      "O generativo aplica cada restrição aos estímulos do cenário escolhido: por exemplo, a restrição auditiva vale para a sirene da enchente e para o alarme de incêndio; a tátil, para a roupa molhada e para a máscara.\n")
    a("**O que a base não contém e o generativo deve receber como parâmetro do cenário** (no momento de gerar a história):")
    a("- a descrição do cenário: os passos, na ordem, e o comportamento seguro ou esperado em cada um;")
    a("- os estímulos sensoriais presentes no cenário (sons, luzes, contatos, movimentos, cheiros), aos quais as restrições `hs_*` se aplicam;")
    a("- informações da criança específicas da situação: se já viveu algo parecido, medos específicos (água, fogo, animais, ambiente médico), quem estará com ela e limitações de mobilidade.")
    a("Esses dados dependem da situação e não do perfil comunicativo, por isso ficam fora da base. O reforço de segurança é escrito para situações de risco e de rotina (\"comportamento seguro ou esperado\"); o generativo ajusta a frase ao cenário.\n")
    a("### 15.1 Formato\n")
    a("| Coluna | Códigos | Regra | Fonte | Distribuição |\n|---|---|---|---|---|")
    a("| `hs_representacao_visual` | " + "<br>".join(f"{i} = {t}" for i, t in enumerate(g.HS_REPRESENTACAO)) +
      " | I–III → 0; IV → 1; V → 2; VI → 3; VII → 4 | Níveis e tipos de símbolo da Matriz [Rowland2011]: pré-simbólicos precisam de referentes reais; símbolos concretos se parecem com o referente; abstratos não | " +
      ", ".join(f"{k}: {v}" for k, v in est["dist"]["hs_representacao_visual"].items()) + " |")
    a("| `hs_texto` | " + "<br>".join(f"{i} = {t}" for i, t in enumerate(g.HS_TEXTO)) +
      f" | I–IV → 0; V–VI → 1; VII → 2, ou 3 se fala frases (`meio_com_oralidade` ≥ {g.IDX_FRASES}) e compreende 3+ ações (`compreensao_linguagem_verbal` ≥ 3) | Matriz [Rowland2011]; PROC [Zorzi2004]; Gray [Gray2015] | " +
      ", ".join(f"{k}: {v}" for k, v in est["dist"]["hs_texto"].items()) + " |")
    a("| `hs_acoes_por_instrucao` | 1, 2 ou 3 ações por frase de orientação | `compreensao_linguagem_verbal` 0–1 → 1; 2 → 2; 3–4 → 3 | Compreensão de ordens com 1, 2 ou 3+ ações (PROC) [Zorzi2004] | " +
      ", ".join(f"{k}: {v}" for k, v in est["dist"]["hs_acoes_por_instrucao"].items()) + " |")
    a("| `hs_numero_quadros` | 3, 4 ou 5 quadros (página única de quadrinhos, grade 2×2 ou 3×2 do PROTEA-M) | I–II → 3; III–V → 4; VI–VII → 5; menos 1 (mínimo 3) se `manipulacao_objetos` indica desistência ou atenção curta | Gray: comprimento adequado à atenção [Gray2015]; PROC [Zorzi2004] | " +
      ", ".join(f"{k}: {v}" for k, v in est["dist"]["hs_numero_quadros"].items()) + " |")
    a("| `hs_mediacao_adulto` | " + "<br>".join(f"{i} = {t}" for i, t in enumerate(g.HS_MEDIACAO)) +
      " | I–III → 0; IV–V → 1; VI–VII → 2 | Matriz: nos níveis I–II a comunicação depende da interpretação do adulto [Rowland2011] | " +
      ", ".join(f"{k}: {v}" for k, v in est["dist"]["hs_mediacao_adulto"].items()) + " |")
    a("\n### 15.2 Restrições sensoriais (0 = sem restrição, 1 = aplicar)\n")
    a("| Coluna | Regra | O que o generativo deve fazer | Fonte | Registros com 1 |\n|---|---|---|---|---|")
    regras_hs = {
        "hs_restricao_auditiva": "`reat_auditiva` = 2 ou `sens_sensibilidade`/`sens_evitacao` = 2",
        "hs_restricao_visual": "`reat_visual` = 2",
        "hs_restricao_tatil": "`reat_tatil` = 2",
        "hs_restricao_vestibular": "`reat_vestibular` = 2",
        "hs_restricao_oral": "`reat_oral` = 2",
        "hs_reforco_seguranca": "`sens_busca_sensorial` ≥ 1, `sens_registro_baixo` = 2 ou hiporreatividade em ≥ 2 modalidades",
        "hs_quadro_autorregulacao": "`sens_evitacao` ≥ 1 ou `sens_sensibilidade` = 2",
    }
    hs_sens = [(col, regras_hs[col], acao) for col, _h, acao in g.HS_RESTRICOES]
    for col, reg, acao in hs_sens:
        a(f"| `{col}` | {reg} | {acao} | Dunn [Dunn1997; Dunn2002]; DSM-5 [DSM5]; design amigável ao autismo [Aspect2025]; Gray [Gray2015] | {est['dist'][col].get(1, 0)} ({pct(est['dist'][col].get(1, 0), N)}) |")
    a("\n### 15.3 Integração com o CEFC (formato conservador)\n")
    a("O CEFC decide se a **explicação** da predição é liberada (EXPLAIN) ou retida (ABSTAIN) [CEFC].")
    a("- **EXPLAIN:** o generativo usa a especificação calculada com o nível previsto.")
    a("- **ABSTAIN** (ou sem predição): o generativo adota o **formato conservador**: a especificação do nível plausível mais baixo (o previsto menos 1, mínimo I), todas as restrições sensoriais ativadas e mediação do adulto nível 0. "
      "Errar para o formato mais simples e menos estimulante é seguro: uma criança simbólica ainda compreende fotos reais e frases curtas, mas o inverso não vale.\n")

    a("## 16. Partições e balanceamento\n")
    a(f"- `nivel_matriz`: **{g.N_POR_NIVEL} por nível** (7 classes exatamente balanceadas).")
    a(f"- `fold` (1–5): estratificado por nível, **100 por nível em cada fold** ({', '.join(f'fold {k} = {v}' for k, v in est['folds'].items())}).")
    a("- **Protocolo da tese** (validação cruzada aninhada): em cada rodada *k* = 1…5, teste = `fold == k` (20%, 700 registros, 100 por nível) e treino externo = demais folds (80%, 2.800). "
      "Dentro do treino externo, o código de treino faz a validação cruzada interna (K_in = 3) para escolher os hiperparâmetros e depois divide o treino externo em D_fit (64% da base) e D_cal (16% da base, calibração). "
      "Essas divisões internas não são gravadas na base: dependem da rodada externa e são geradas pelo código com semente fixa. Para uma divisão única, use teste = `fold == 5`.")
    a(f"- `subconjunto_binario`: 1 = participa da tarefa binária balanceada. Inclui 375 registros de cada nível I–IV (75 por fold) e todos os registros dos níveis V–VII: **{b['classe_0']} × {b['classe_1']}**, também balanceado por fold.")
    a("- O protocolo interno do CEFC (30% treino / 50% calibração / 20% teste, com a calibração dividida em 20/20/60) é aplicado pelo próprio código do CEFC sobre as linhas escolhidas.\n")

    a("## 17. Mecanismo gerador\n")
    a("1. **Nível-alvo** (1–7) fixado para cada registro, garantindo o balanceamento.")
    a("2. **Nível latente** = nível + habilidade individual (normal, desvio 0,30), compartilhada entre os itens para gerar correlação realista. "
      "No nível VII (aberto no topo, da combinação de 2–3 símbolos à narrativa), o latente é 6,8 + habilidade + um avanço uniforme de até 2,4 proporcional à idade (24 → 48 meses).")
    a("3. **Itens ordinais**: modelo de resposta graduada [Samejima1969]. Categoria = número de limiares do item ≤ latente + ruído do item (normal, desvio 0,45). "
      "Os limiares estão em unidades de nível da Matriz e foram calibrados para que a pontuação PROC de cada nível caia na sua faixa do cruzamento.")
    a("4. **Oralidade, meios, comportamentos e contexto** sorteados conforme as seções 8, 9 e 12.")
    a("5. **Regras duras de coerência**: compreensão-síntese ↔ compreensão verbal; estágio cognitivo ↔ simbolismo; expressão verbal e relato no brincar exigem fala; nível I sem intenção comunicativa e sem gestos comunicativos; intenção comunicativa presente a partir do nível III; nível IV com gestos convencionais; imitar palavras exige fala e imitar frases exige enunciados de duas palavras; narrativa frequente exige relato oral; nomeação limitada em crianças sem fala nos níveis III–IV.")
    a("6. **Pontuação PROC** calculada; o perfil é **descartado** se o nível pela regra difere do nível-alvo em mais de 1.")
    a("7. **Perfil sensorial** gerado independentemente (seção 13) e **especificação `hs_*`** derivada (seção 15).")
    a("8. **Duplicatas** (perfil e perfil sensorial idênticos) são descartadas.")
    a(f"\nCandidatos descartados por nível (incoerência ou duplicata): {est['rejeitados']}.\n")

    a("## 18. Uso com os modelos da tese e com o CEFC\n")
    a("- **Pré-processamento:** padronize as colunas numéricas (média 0, desvio 1) **ajustando só no treino de cada fold**. As codificações ordinal, one-hot e multi-hot já são finais e não usam estatística dos dados, então não vazam informação.")
    a("- **ELM e ensemble de ELM** (modelo da tese): use as entradas padronizadas. Softmax e temperature scaling continuam aplicáveis.")
    a("- **SVM, kNN e árvore de decisão** (baselines da tese): use as mesmas entradas. Árvores dispensam padronização.")
    a("- **Outros modelos recomendados:** random forest e gradient boosting, os mais fortes em dados tabulares [Grinsztajn2022], e TabPFN, o estado da arte em bases pequenas [Hollmann2025]. Para respeitar a ordem do alvo: o método de Frank & Hall [Frank2001] ou regressão ordinal [Gutierrez2016].")
    a("- **Métricas:** acurácia, acurácia balanceada, F1 macro, **kappa ponderado quadrático**, **erro absoluto médio em níveis** e calibração (ECE, Brier), que é essencial para o CEFC.")
    a("- **Codificação por frequência e SBERT** (usados na qualificação com a base antiga) **não são recomendados** para esta base. A frequência descarta a ordem das escalas e só traz ganho com muitas categorias [Pargent2022; Cerda2018]. Não há texto livre para o SBERT, e embeddings de rótulos fechados acrescentam dimensões sem informação [Shi2021; Grinsztajn2022].")
    a("- **CEFC:** use `alvo_binario` com `subconjunto_binario == 1`. As variáveis têm nome clínico, então explicações top-3 são legíveis (por exemplo, \"simbolismo\", \"compreensão verbal\"). As variáveis irrelevantes da seção 4 dão a referência verdadeira para o critério de sobreposição com a verdade. "
      "Para usar os 7 níveis, o CEFC precisa ser adaptado: f(x) = probabilidade da classe prevista e confiança = margem entre a 1ª e a 2ª classe.\n")

    a("## 19. Resultados de referência\n")
    res_path = os.path.join(AQUI, "validacao_v2.json")
    if os.path.exists(res_path):
        with open(res_path, encoding="utf-8") as f:
            res = json.load(f)
        a(f"Validação cruzada com `fold` (5 folds), entradas da seção 4 padronizadas por fold. Gerado por `validar_marsoch_v2.py`.\n")
        for tarefa, linhas in res["tarefas"].items():
            a(f"**{tarefa}**\n")
            if "7 classes" in tarefa:
                a("| Modelo | Acurácia | Acurácia balanceada | F1 macro | Kappa ponderado quadrático | Erro absoluto médio (níveis) |\n|---|---|---|---|---|---|")
            else:
                a("| Modelo | Acurácia | Acurácia balanceada | F1 macro | Kappa de Cohen | Taxa de erro |\n|---|---|---|---|---|---|")
            for m, v in linhas.items():
                a(f"| {m} | {v['acc']:.3f} | {v['bacc']:.3f} | {v['f1']:.3f} | {v.get('qwk', float('nan')):.3f} | {v.get('mae', float('nan')):.3f} |")
            a("")
        t7 = next(v for k, v in res["tarefas"].items() if "7 classes" in k)
        tb = next(v for k, v in res["tarefas"].items() if "7 classes" not in k)
        f2 = lambda x: f"{x:.2f}".replace(".", ",")  # noqa: E731
        a("**Leitura:**")
        a(f"- Os modelos da tese e os de referência aprendem bem o nível (acurácia de {f2(min(v['acc'] for v in t7.values()))} a {f2(max(v['acc'] for v in t7.values()))} "
          f"e kappa quadrático de pelo menos {f2(min(v['qwk'] for v in t7.values()))}). Os erros ficam entre níveis vizinhos (erro médio de no máximo {f2(max(v['mae'] for v in t7.values()))} nível).")
        a(f"- A tarefa binária é mais fácil (acurácia de {f2(min(v['acc'] for v in tb.values()))} a {f2(max(v['acc'] for v in tb.values()))}), o que é esperado: a fronteira pré-simbólico × simbólico é bem marcada.")
        a("- Para o CEFC, isso significa que as predições são confiáveis e o foco recai sobre falhas do **explicador**, que é exatamente o que o CEFC contém [CEFC].")
        a("- Estes resultados vêm de dados sintéticos e servem para comparar métodos, não para estimar o desempenho clínico.\n")
        if "checagens" in res:
            a("**Checagens de integridade:** " + "; ".join(f"{k}: {v}" for k, v in res["checagens"].items()) + ".\n")
    else:
        a("Execute `validar_marsoch_v2.py` para preencher esta seção.\n")

    a("## 20. Limitações\n")
    a("- **Dados sintéticos:** a base é uma referência inicial para desenvolver e comparar métodos. Não é evidência clínica e não serve para diagnosticar crianças reais.")
    a("- **Revisão clínica pendente:** regras, ordem das categorias, oralidade por nível e especificação `hs_*` aguardam a revisão da Fga. Alexssandra Katherine.")
    a("- **Pontuação PROC por transcrição do formulário** [Barroso2012], não pelo livro [Zorzi2004]. A regra de cada subseção (soma, nível mais alto ou acumulada) foi inferida dos máximos impressos e precisa ser confirmada. Os itens incluídos na v2.1 (intenção comunicativa, imitação, enunciados de duas palavras) não constam do `marsoch.csv` validado e precisam de validação pela especialista.")
    a("- **Faixas do cruzamento PROC → Matriz** definidas pela experiência clínica; ainda precisam de validação empírica.")
    a("- **Perfil sensorial** construído no modelo de Dunn, mas sem aplicar itens reais do ITSP ou do SP2 (instrumentos com direitos autorais). As probabilidades são aproximações da literatura.")
    a("- **Independência entre perfil sensorial e nível** é uma simplificação. Dados reais podem mostrar associações fracas.")
    a("- **Sem dados reais,** não é possível medir a utilidade no esquema treinar no sintético e testar no real. Isso fica previsto para depois da aprovação do CEP.")
    a("- **Cenários:** a base é agnóstica ao cenário, mas a avaliação clínica prevista na tese (caso único, após o CEP) cobre só o cenário de inundação. A efetividade das histórias geradas para outros cenários não foi avaliada.")
    a("- **Fora do escopo:** crianças com deficiência visual, idades fora de 12–48 meses, outros idiomas (base em português do Brasil).\n")

    a("## 21. Referências\n")
    for k, v in REFS.items():
        a(f"- **[{k}]** {v}")
    a("")

    a("## Apêndice A. Mapeamentos em JSON\n")
    mapa = {
        "nivel_matriz": {str(n): defs[n][0] for n in range(1, 8)},
        "alvo_binario": {"0": "pré-simbólico (I–IV)", "1": "simbólico (V–VII)"},
        "canal_comunicacao": {str(i): c for i, c in enumerate(g.CANAL)},
        "frequencia (dialógicas e funções)": {str(i): c for i, c in enumerate(v1.FREQ)},
    }
    for col in g.COLS_MEIOS + g.COLS_PROC_ORD + g.COLS_SINTESE:
        mapa[col] = {str(i): c for i, c in enumerate(ITEM[col][2])}
    mapa["meio_com_oralidade"] = {str(i): c for i, c in enumerate(g.MEIO_COM_ORAL)}
    mapa["contextualizacao_linguagem"] = {str(i): c for i, c in enumerate(g.CONTEXTUALIZACAO)}
    mapa["comp_*"] = {f"comp_{i + 1:02d}": t[0] for i, t in enumerate(v1.COMPORTAMENTOS)}
    mapa["suporte_necessario"] = {str(i): c for i, c in enumerate(v1.SUPORTES)}
    mapa["sens_*"] = {str(i): c for i, c in enumerate(g.CLASSE_QUADRANTE)}
    mapa["reat_*"] = {str(i): c for i, c in enumerate(g.CLASSE_REAT)}
    mapa["hs_representacao_visual"] = {str(i): c for i, c in enumerate(g.HS_REPRESENTACAO)}
    mapa["hs_texto"] = {str(i): c for i, c in enumerate(g.HS_TEXTO)}
    mapa["hs_mediacao_adulto"] = {str(i): c for i, c in enumerate(g.HS_MEDIACAO)}
    a("```json")
    a(json.dumps(mapa, ensure_ascii=False, indent=2))
    a("```")

    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
