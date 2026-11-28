# -*- coding: utf-8 -*-
"""
Gerador da MARSOCH v1 — base sintética de perfis comunicativos de crianças com TEA
que integra o PROC (Protocolo de Observação Comportamental, Zorzi & Hage, 2004)
à Communication Matrix (Rowland).

- Domínio de valores: marsoch.csv (modelo validado; NÃO é alterado por este script).
- Alvo: nivel_matriz (1–7, níveis da Communication Matrix).
- Pontuação PROC aproximada (70 expressiva / 60 compreensão / 70 cognitivo = 200),
  a ser substituída pela pontuação oficial do manual do PROC.
- Regras clínicas derivadas da literatura, aplicadas computacionalmente.
  A versão atual da base (v2, gerar_marsoch_v2.py) foi validada e aprovada por especialistas.

Uso:  python gerar_marsoch.py            (somente biblioteca padrão; semente fixa)
Saída: v1/  (dataset legível, dataset numérico, codebook e planilhas de revisão)
"""
import csv
import json
import math
import os
import random
import unicodedata
from collections import Counter, defaultdict

VERSAO = "1.0.0"
SEMENTE = 20261128
N_TOTAL = 200
AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "v1")
REVISAO = os.path.join(SAIDA, "revisao_especialista")

NA = "não se aplica"

# ---------------------------------------------------------------------------
# 1. Níveis da Communication Matrix e regras demográficas
# ---------------------------------------------------------------------------
NIVEIS = {
    1: "Comportamento pré-intencional",
    2: "Comportamento intencional",
    3: "Comunicação não convencional",
    4: "Comunicação convencional",
    5: "Símbolos concretos",
    6: "Símbolos abstratos",
    7: "Linguagem",
}
# Faixas do cruzamento PROC -> Matriz (dados/cruzamento_matriz_protocolo.txt),
# estendidas para cobrir 0–200 sem lacunas (0–9 -> 1; 151–200 -> 7).
FAIXAS_PROC = [(0, 20, 1), (21, 40, 2), (41, 60, 3), (61, 80, 4),
               (81, 100, 5), (101, 120, 6), (121, 200, 7)]
# Idade mínima (meses) por nível: idade típica de surgimento na Matriz
# (V: 12–24 m; VI: 18–24 m; VII: 24+ m). Faixa do PROC: 12–48 meses.
IDADE_MIN = {1: 12, 2: 12, 3: 12, 4: 12, 5: 12, 6: 18, 7: 24}
IDADE_MAX = 48
# Balanceamento: 4 níveis com 29 e 3 com 28; sexo ~4:1 (160 M / 40 F).
N_POR_NIVEL = {1: 29, 2: 29, 3: 29, 4: 29, 5: 28, 6: 28, 7: 28}
SEXO_POR_NIVEL = {1: (23, 6), 2: (23, 6), 3: (23, 6), 4: (23, 6),
                  5: (23, 5), 6: (23, 5), 7: (22, 6)}
# Probabilidade de a criança usar oralidade (fala) por nível; no TEA parte das
# crianças em níveis simbólicos comunica-se por sinais/símbolos sem fala.
P_ORAL = {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.10, 5: 0.40, 6: 0.70, 7: 0.85}

# ---------------------------------------------------------------------------
# 2. Itens ordinais: modelo de resposta graduada (Samejima). Cada item tem
#    limiares em "unidades de nível da Matriz"; a categoria é o nº de limiares
#    <= nível latente da criança (nível + habilidade individual + ruído do item).
# ---------------------------------------------------------------------------
FREQ = ["ausente", "presente raramente", "presente frequentemente"]

# (coluna, nome original no marsoch.csv, categorias, limiares, pontos PROC, área)
ITENS_ORDINAIS = [
    # --- Habilidades dialógicas (PROC, área expressiva)
    ("inicia_interacao", "inicia a conversação/interação", FREQ, [2.6, 5.2], [0, 2, 4], "expressiva"),
    ("responde_interlocutor", "response ao interlocutor", FREQ, [1.8, 4.1], [0, 2, 4], "expressiva"),
    ("aguarda_turno", "Aguarda seu turno", FREQ, [3.6, 6.6], [0, 2, 4], "expressiva"),
    ("participa_atividade", "Participa ativamente da atividade", FREQ, [1.8, 4.1], [0, 2, 4], "expressiva"),
    # --- Funções comunicativas (PROC, área expressiva)
    ("funcao_instrumental", "Instrumental", FREQ, [1.6, 2.9], [0, 2, 4], "expressiva"),
    ("funcao_protesto", "Protesto", FREQ, [1.6, 2.9], [0, 2, 4], "expressiva"),
    ("funcao_interativa", "Interativa", FREQ, [2.6, 5.0], [0, 2, 4], "expressiva"),
    ("funcao_nomeacao", "Nomeação", FREQ, [5.2, 6.9], [0, 2, 4], "expressiva"),
    ("funcao_informativa", "Informativa", FREQ, [6.4, 8.0], [0, 2, 4], "expressiva"),
    ("funcao_heuristica", "Heurística", FREQ, [6.8, 8.6], [0, 2, 4], "expressiva"),
    ("funcao_narrativa", "Narrativa", FREQ, [7.8, 9.2], [0, 2, 4], "expressiva"),
    # --- Simbolismo e compreensão
    ("simbolismo", "Nível do desenvolvimento do simbolismo", [
        "não apresenta conduta simbólica, somente sensório-motora",
        "faz uso convencional dos objetos",
        "apresenta esquemas simbólicos (concentrados no próprio corpo)",
        "usa bonecos ou outros parceiros no brinquedo simbólico",
        "organiza ações simbólicas em uma sequência",
        "cria símbolos fazendo uso de objetos substitutos ou gestos simbólicos para representar objetos ausentes",
        "faz uso da linguagem verbal para relatar o que está acontecendo na situação do brincar",
    ], [1.8, 3.6, 5.1, 6.4, 7.5, 8.6], [0, 4, 8, 12, 16, 20, 24], "cognitivo"),
    ("compreensao_verbal", "Compreensão verbal", [
        "não apresenta respostas à linguagem",
        "responde assistematicamente",
        "atende quando é chamado",
        "compreende somente ordens com uma ação",
        "compreende ordens com até duas ações",
        "compreende ordens com três ou mais ações, solicitações e comentários somente quando se referem a objetos, pessoas ou situações presentes",
        "compreende ordens com três ou mais ações, solicitações e comentários que se referem a objetos, pessoas ou situações ausentes",
    ], [1.5, 2.6, 3.8, 5.2, 6.6, 8.0], [0, 6, 14, 24, 36, 48, 60], "compreensao"),
    ("manipulacao_objetos", "FormasDeManipulaçãoDosObjetos", [
        "não se interessa pelos objetos",
        "desiste da atividade quando surge algum obstáculo",
        "atua sobre os objetos de modo repetitivo ou estereotipado (põe tudo na boca, joga)",
        "explora os objetos por meio de poucas ações",
        "tempo de atenção curto, explorando os objetos de modo rápido e superficial",
        "persiste na atividade quando surge algum obstáculo, tentando superá-lo",
        "explora os objetos um a um de modo diversificado",
        "atua sobre dois ou mais objetos ao mesmo tempo, relacionando-os de maneira diversificada",
    ], [1.4, 2.0, 2.8, 3.8, 5.2, 6.6, 8.0], [0, 3, 5, 8, 11, 14, 17, 20], "cognitivo"),
    ("organizacao_brinquedo", "NívelDeOrganizaçãoDoBrinquedo", [
        "manipula os objetos sem uma organização dos mesmos",
        "organiza as miniaturas em pequenos grupos, reproduzindo situações parciais, mas sem uma organização de todo o conjunto (ex.: cadeiras colocadas em volta da mesa)",
        "faz pequenos agrupamentos de dois ou três objetos (ex.: xícara ao lado da colher)",
        "enfileira os objetos (coloca um ao lado do outro, como se fizesse uma fila ou linha)",
        "organiza os objetos distribuindo-os de modo a configurar os diversos cômodos da casa",
        "agrupa os objetos em categorias definidas, formando classes",
        "seria os objetos de acordo com diferenças (ex.: do maior para o menor)",
    ], [2.4, 3.6, 5.0, 6.4, 7.8, 8.9], [0, 4, 8, 12, 16, 20, 26], "cognitivo"),
    ("habilidades_expressivas", "HabilidadesComunicativasExpressivas", [
        "não apresenta comunicação intencional",
        "comunicação intencional com funções primárias, restrita participação em atividade dialógica por meios não verbais e não simbólicos",
        "comunicação intencional plurifuncional, ampla participação em atividade dialógica por meios não verbais, mas simbólicos",
        "comunicação intencional plurifuncional, ampla participação em atividade dialógica por meios verbais, mas ligados ao contexto imediato",
        "comunicação intencional plurifuncional, ampla participação em atividade dialógica por meios verbais, não ligados ao contexto imediato",
    ], [1.6, 5.0, 6.9, 8.3], None, "sintese"),
    ("compreensao_linguagem_verbal", " CompreensãoDaLinguagemVerbal", [
        "não demonstra compreensão da linguagem oral",
        "compreende somente ordens com uma ação ligadas ao contexto imediato",
        "compreende ordens com até duas ações ligadas ao contexto imediato",
        "compreende ordens com três ou mais ações e comentários ligados somente ao contexto imediato",
        "compreende ordens com três ou mais ações e comentários não ligados ao contexto imediato",
    ], [3.8, 5.2, 6.6, 8.0], None, "sintese"),
    ("desenvolvimento_cognitivo", "AspectosDoDesenvolvimentoCognitivo", [
        "sensório-motor – fases iniciais",
        "sensório-motor – fases avançadas",
        "transição entre sensório-motor e representativo",
        "representativo",
    ], [2.8, 5.5, 7.5], None, "sintese"),
]
SIGMA_ITEM = 0.45      # ruído individual de cada item (em níveis)
SIGMA_HAB = 0.30       # habilidade individual compartilhada (correlação entre itens)
CALIBRACAO = False     # True só para diagnosticar a pontuação (desliga a rejeição)

# Coerência entre escalas de síntese e itens detalhados (regras duras)
COMP7_PARA_COMP5 = {0: {0}, 1: {0}, 2: {0}, 3: {1}, 4: {2}, 5: {3}, 6: {4}}
SIMB_PARA_COGN = {0: {0}, 1: {0, 1}, 2: {1}, 3: {1, 2}, 4: {2}, 5: {2, 3}, 6: {3}}

# ---------------------------------------------------------------------------
# 3. Meios de comunicação e contexto
# ---------------------------------------------------------------------------
MEIO_SEM_ORAL = [
    "somente gestos não simbólicos elementares",
    "gestos não simbólicos convencionais",
    "gestos simbólicos",
    "somente vocalizações não articuladas",
    "vocalizações não articuladas e articuladas com entonação da língua (jargão)",
]
PONTOS_MEIO_SEM_ORAL = [2, 5, 8, 2, 4]
MEIO_COM_ORAL = [
    NA,
    "palavras isoladas contextuais",
    "palavras isoladas referenciais",
    "frases telegráficas com 3 ou mais palavras de categorias diferentes",
    "relato de experiências imediatas com frases com 5/6 palavras sem omissões de elementos",
    "relato verbal de experiências não imediatas",
]
LIMIARES_COM_ORAL = [-99, 6.4, 7.5, 8.3, 9.0]   # se a criança usa oralidade, pelo menos categoria 1
PONTOS_MEIO_COM_ORAL = [0, 2, 4, 6, 8, 10]
CONTEXTUALIZACAO = [
    NA,
    "linguagem refere-se somente a situações imediatas e concretas",
    "linguagem descreve a ação que está sendo realizada e faz referências ao passado e/ou futuro imediato sem ultrapassar o contexto imediato",
    "linguagem vai além da situação imediata, referindo-se a eventos mais distantes no tempo",
]
LIMIARES_CONTEXTUALIZACAO = [-99, 7.2, 8.9]
PONTOS_CONTEXTUALIZACAO = [0, 2, 5, 8]
AMBIENTES = ["Casa", "Clínica", "Escola"]
PARCEIROS = ["Família", "Professor", "Amigo", "Terapeuta"]
SUPORTES = ["Total", "Parcial", "Independente"]
# Parceiro mais provável em cada ambiente (Família, Professor, Amigo, Terapeuta);
# o ambiente é sorteado de modo uniforme e independe do nível.
PARCEIRO_POR_AMBIENTE = {
    0: [0.60, 0.10, 0.15, 0.15],   # Casa
    1: [0.30, 0.05, 0.05, 0.60],   # Clínica
    2: [0.05, 0.55, 0.30, 0.10],   # Escola
}
LIMIARES_SUPORTE = [3.8, 7.8]


def dist_meio_sem_oral(lat):
    """Distribuição do meio predominante sem oralidade conforme o nível latente."""
    if lat < 2.5:
        return [0.55, 0.0, 0.0, 0.45, 0.0]
    if lat < 3.5:
        return [0.35, 0.05, 0.0, 0.15, 0.45]
    if lat < 4.5:
        return [0.05, 0.70, 0.0, 0.0, 0.25]
    if lat < 5.5:
        return [0.0, 0.40, 0.55, 0.0, 0.05]
    return [0.0, 0.15, 0.85, 0.0, 0.0]


# ---------------------------------------------------------------------------
# 4. Comportamentos comunicativos (lista do marsoch.csv, agrupados pelas
#    categorias de comportamento da Communication Matrix). Cada um tem a faixa
#    de níveis em que é plausível como comportamento comunicativo predominante.
#    "palavra em braille" fica fora da geração: o escopo da tese exclui
#    crianças com deficiência visual.
# ---------------------------------------------------------------------------
# (texto corrigido, texto original, nível mín, nível máx, exige_oral, prefere_sem_oral)
COMPORTAMENTOS = [
    ("chorar, gritar e empurrar", "Chorar, gritar e empurrar", 1, 3, False, False),
    ("movimentos de braços (empurrar, arremessar para longe)", "movimentos de braços (empurrar, arremessar para longe)", 1, 3, False, False),
    ("movimentos de cabeça (virar a cabeça para o lado, puxar a cabeça para trás)", "movimentos de cabeça (virar a cabeça para o lado, puxar a cabeça para lembraça)", 1, 3, False, False),
    ("afastar-se da pessoa ou do objeto", "afastar-se da pessoa ou do objeto", 1, 3, False, False),
    ("sorriso", "sorriso", 1, 4, False, False),
    ("olhar para a pessoa", "olhar para a pessoa", 2, 4, False, False),
    ("olha para o item desejado", "olha para o item desejado", 2, 4, False, False),
    ("pega o item desejado", "pega o item desejado", 2, 4, False, False),
    ("aborda as pessoas", "aborda as pessoas", 2, 4, False, False),
    ("pega a sua mão", "pega a sua mão", 2, 4, False, False),
    ("te toca", "te toca", 2, 4, False, False),
    ("estende a mão ou te toca", "estende a mão ou te toca", 2, 4, False, False),
    ("lhe entrega o item indesejado", "lhe entrega o item indesejado", 3, 4, False, False),
    ("guia a sua mão até o item desejado ou o puxa até ele", "guia a sua mão até o item desejado ou o puxa até ele", 3, 4, False, False),
    ("toca no objeto desejado (sem o pegar)", "toca no objeto desejado (sem o pegar)", 3, 4, False, False),
    ("levanta a mão ou estende a mão em sua direção (para cima)", "levanta a mão ou estende a mão em sua direção (para cima)", 3, 4, False, False),
    ("vocalizações específicas", "vocalizações específicas", 3, 4, False, False),
    ("o olhar alterna entre você e o item desejado", "o olhar alterna entre você e o item desejado", 3, 5, False, False),
    ("beijos, abraços, tapinhas de felicidade", "beijos abraços, tapinhas de feliz", 3, 5, False, False),
    ("te convida a vir", "te convida a vir", 3, 5, False, False),
    ("apontar, direcionar a mão ao objeto", "Apontar, direcionar a mão ao objeto", 4, 6, False, False),
    ("balança a cabeça negativamente", "balança a cabeça negativamente", 4, 6, False, False),
    ("acena com a cabeça", "acena com a cabeça", 4, 6, False, False),
    ("acena com a cabeça dizendo sim", "acena com a cabeça dizendo sim", 4, 6, False, False),
    ("acena com oi ou tchau", "acena com oi ou tchau", 4, 6, False, False),
    ("dá de ombros", "da de ombros", 4, 6, False, False),
    ("vocalização específica indicando sim e não", "vocalização específica indicando sim e não", 4, 5, False, False),
    ("faz pantomima da ação desejada", "patomimas ação desejada", 5, 5, False, False),
    ("imita o som do item desejado", "imita o som do item desejado", 5, 5, False, False),
    ("indica foto ou desenho representando uma saudação", "indica foto ou desenho representando uma saudação", 5, 6, False, True),
    ("rejeita foto ou desenho do item indesejado", "rejeita foto ou desenho do item indesejado", 5, 6, False, True),
    ("símbolos de objeto rejeitado representando o item indesejado", "simbolos de objeto rejeitado representando item indesejado", 5, 6, False, True),
    ("palavra falada", "palavra falada", 6, 7, True, False),
    ("sinalização manual", "sinalização manual", 6, 7, False, True),
    ("palavra escrita", "palavra escrita", 6, 7, False, True),
    ("símbolo abstrato em 3D", "simbolo abstrato em 3D", 6, 6, False, True),
    ("símbolo abstrato bidimensional", "simbolo abstrato bidemensional", 6, 7, False, True),
    ("combina dois ou mais símbolos (tudo bem, quero não, pegar mais)", "combina dois ou mais simbolos (tudo bem, quero não, pegar mais)", 7, 7, False, False),
]
COMPORTAMENTO_EXCLUIDO = ("palavra em braille", "palavra em braile",
                          "fora do escopo: a tese exclui crianças com deficiência visual")


# ---------------------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------------------
def categoria(latente, limiares):
    return sum(1 for t in limiares if latente >= t)


def escolher(rng, pesos):
    r = rng.random() * sum(pesos)
    acc = 0.0
    for i, p in enumerate(pesos):
        acc += p
        if r < acc:
            return i
    return len(pesos) - 1


def nivel_por_pontuacao(total):
    for lo, hi, nv in FAIXAS_PROC:
        if lo <= total <= hi:
            return nv
    raise ValueError(total)


def slug(txt):
    t = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode()
    t = "".join(c if c.isalnum() else "_" for c in t.lower())
    while "__" in t:
        t = t.replace("__", "_")
    return t.strip("_")[:40]


ITEM = {it[0]: it for it in ITENS_ORDINAIS}


def gerar_registro(rng, nivel):
    """Gera um perfil coerente para o nível-alvo (rejeição se violar regra dura)."""
    hab = rng.gauss(0, SIGMA_HAB)
    reg = {"nivel": nivel}
    reg["idade_meses"] = rng.randint(IDADE_MIN[nivel], IDADE_MAX)
    lat_base = nivel + hab
    if nivel == 7:
        # O nível VII é aberto no topo: vai da combinação de 2–3 símbolos até a
        # linguagem narrativa. Crianças mais velhas tendem a estar mais adiante
        # (o PROC avalia até 48 meses, além do teto da Matriz).
        prog = (reg["idade_meses"] - IDADE_MIN[7]) / (IDADE_MAX - IDADE_MIN[7])
        lat_base = 6.8 + hab + rng.uniform(0.0, 1.0) * prog * 2.4

    for col, _orig, cats, lim, _pts, _area in ITENS_ORDINAIS:
        lat = lat_base + rng.gauss(0, SIGMA_ITEM)
        reg[col] = min(categoria(lat, lim), len(cats) - 1)

    oral = rng.random() < P_ORAL[nivel]
    reg["usa_oralidade"] = int(oral)
    lat = lat_base + rng.gauss(0, SIGMA_ITEM)
    reg["meio_sem_oralidade"] = escolher(rng, dist_meio_sem_oral(lat))
    if oral:
        reg["meio_com_oralidade"] = max(1, categoria(lat_base + rng.gauss(0, SIGMA_ITEM), LIMIARES_COM_ORAL))
        reg["contextualizacao_linguagem"] = max(1, categoria(lat_base + rng.gauss(0, SIGMA_ITEM), LIMIARES_CONTEXTUALIZACAO))
    else:
        reg["meio_com_oralidade"] = 0
        reg["contextualizacao_linguagem"] = 0

    reg["ambiente"] = rng.randrange(len(AMBIENTES))
    reg["parceiro_comunicacional"] = escolher(rng, PARCEIRO_POR_AMBIENTE[reg["ambiente"]])
    reg["suporte_necessario"] = categoria(lat_base + rng.gauss(0, SIGMA_ITEM), LIMIARES_SUPORTE)

    # Comportamentos: 1 a 3 entre os plausíveis no nível
    cand = []
    for i, (_t, _o, lo, hi, exige_oral, prefere_sem) in enumerate(COMPORTAMENTOS):
        if not (lo <= nivel <= hi):
            continue
        if exige_oral and not oral:
            continue
        peso = 1.0
        if prefere_sem and oral:
            peso = 0.4
        if prefere_sem and not oral:
            peso = 2.0
        cand.append((i, peso))
    k = min(len(cand), 1 + escolher(rng, [0.35, 0.40, 0.25]))
    escolhidos = []
    pool = list(cand)
    for _ in range(k):
        j = escolher(rng, [p for _, p in pool])
        escolhidos.append(pool.pop(j)[0])
    if oral and nivel >= 6 and 32 not in escolhidos and rng.random() < 0.7:
        escolhidos[-1] = 32          # quem fala tende a ter "palavra falada" entre os comportamentos
    reg["comportamentos"] = sorted(set(escolhidos))

    # ---- Regras duras de coerência
    if reg["compreensao_linguagem_verbal"] not in COMP7_PARA_COMP5[reg["compreensao_verbal"]]:
        reg["compreensao_linguagem_verbal"] = min(COMP7_PARA_COMP5[reg["compreensao_verbal"]])
    if reg["desenvolvimento_cognitivo"] not in SIMB_PARA_COGN[reg["simbolismo"]]:
        return None
    if not oral and reg["habilidades_expressivas"] >= 3:      # expressão verbal exige oralidade
        reg["habilidades_expressivas"] = 2 if nivel >= 5 else 1
    if oral and reg["habilidades_expressivas"] < 3 and nivel >= 7:
        reg["habilidades_expressivas"] = 3
    if nivel == 1 and reg["habilidades_expressivas"] > 0:     # nível I = sem intenção comunicativa
        reg["habilidades_expressivas"] = 0
    if nivel >= 2 and reg["habilidades_expressivas"] == 0:
        reg["habilidades_expressivas"] = 1
    if reg["simbolismo"] == 6 and not oral:                    # relato verbal no brincar exige fala
        return None
    if reg["funcao_narrativa"] == 2 and reg["meio_com_oralidade"] < 4 and reg["contextualizacao_linguagem"] < 3:
        reg["funcao_narrativa"] = 1
    if nivel <= 4 and reg["funcao_nomeacao"] > 0 and not oral:
        reg["funcao_nomeacao"] = 0 if nivel <= 3 else min(reg["funcao_nomeacao"], 1)

    # ---- Pontuação PROC (aproximada; substituir pela oficial do manual)
    expr = sum(ITEM[c][4][reg[c]] for c in ITEM if ITEM[c][5] == "expressiva")
    expr += PONTOS_MEIO_SEM_ORAL[reg["meio_sem_oralidade"]]
    expr += PONTOS_MEIO_COM_ORAL[reg["meio_com_oralidade"]]
    expr += PONTOS_CONTEXTUALIZACAO[reg["contextualizacao_linguagem"]]
    comp = ITEM["compreensao_verbal"][4][reg["compreensao_verbal"]]
    cogn = sum(ITEM[c][4][reg[c]] for c in ITEM if ITEM[c][5] == "cognitivo")
    reg["proc_expressiva"], reg["proc_compreensao"], reg["proc_cognitivo"] = expr, comp, cogn
    reg["proc_total"] = expr + comp + cogn
    reg["nivel_matriz_regra"] = nivel_por_pontuacao(reg["proc_total"])
    if abs(reg["nivel_matriz_regra"] - nivel) > 1 and not CALIBRACAO:
        return None                                            # perfil incoerente com o nível
    return reg


def assinatura(reg):
    chaves = [c for c in ITEM] + ["meio_sem_oralidade", "meio_com_oralidade",
                                  "contextualizacao_linguagem", "ambiente",
                                  "parceiro_comunicacional", "suporte_necessario", "idade_meses"]
    return tuple(reg[c] for c in chaves) + tuple(reg["comportamentos"])


def gerar():
    rng = random.Random(SEMENTE)
    registros, vistos, rejeitados = [], set(), Counter()
    for nivel, n in N_POR_NIVEL.items():
        m, f = SEXO_POR_NIVEL[nivel]
        sexos = ["M"] * m + ["F"] * f
        rng.shuffle(sexos)
        feitos = 0
        while feitos < n:
            reg = gerar_registro(rng, nivel)
            if reg is None:
                rejeitados[nivel] += 1
                continue
            sig = assinatura(reg)
            if sig in vistos:
                rejeitados[nivel] += 1
                continue
            vistos.add(sig)
            reg["sexo"] = sexos[feitos]
            registros.append(reg)
            feitos += 1
    # Embaralha a ordem e numera
    rng.shuffle(registros)
    for i, reg in enumerate(registros, 1):
        reg["id"] = f"MARSOCH_{i:04d}"
    # Folds estratificados por nível (1–5); teste = fold 5 (20%)
    por_nivel = defaultdict(list)
    for reg in registros:
        por_nivel[reg["nivel"]].append(reg)
    for nivel, regs in por_nivel.items():
        ordem = list(regs)
        rng.shuffle(ordem)
        for j, reg in enumerate(ordem):
            reg["fold"] = (j + nivel) % 5 + 1   # deslocamento por nível equilibra os folds (40 cada)
            reg["particao"] = "teste" if reg["fold"] == 5 else "treino"
    return registros, rejeitados


# ---------------------------------------------------------------------------
# Saídas
# ---------------------------------------------------------------------------
COLUNAS_ITENS = [it[0] for it in ITENS_ORDINAIS]
ORDEM_LEGIVEL = (["id", "idade_meses", "sexo"]
                 + COLUNAS_ITENS[:11]
                 + ["ambiente", "parceiro_comunicacional", "suporte_necessario",
                    "meio_sem_oralidade", "meio_com_oralidade", "contextualizacao_linguagem",
                    "comportamentos"]
                 + COLUNAS_ITENS[11:]
                 + ["proc_expressiva", "proc_compreensao", "proc_cognitivo", "proc_total",
                    "nivel_matriz", "nome_nivel_matriz", "nivel_matriz_regra",
                    "particao", "fold", "sintetico", "versao_base", "semente", "status_revisao"])


def para_texto(reg):
    out = {}
    for c in ORDEM_LEGIVEL:
        if c in ITEM:
            out[c] = ITEM[c][2][reg[c]]
        elif c == "meio_sem_oralidade":
            out[c] = MEIO_SEM_ORAL[reg[c]]
        elif c == "meio_com_oralidade":
            out[c] = MEIO_COM_ORAL[reg[c]]
        elif c == "contextualizacao_linguagem":
            out[c] = CONTEXTUALIZACAO[reg[c]]
        elif c == "ambiente":
            out[c] = AMBIENTES[reg[c]]
        elif c == "parceiro_comunicacional":
            out[c] = PARCEIROS[reg[c]]
        elif c == "suporte_necessario":
            out[c] = SUPORTES[reg[c]]
        elif c == "comportamentos":
            out[c] = " | ".join(COMPORTAMENTOS[i][0] for i in reg[c])
        elif c == "nivel_matriz":
            out[c] = reg["nivel"]
        elif c == "nome_nivel_matriz":
            out[c] = NIVEIS[reg["nivel"]]
        elif c == "sintetico":
            out[c] = 1
        elif c == "versao_base":
            out[c] = VERSAO
        elif c == "semente":
            out[c] = SEMENTE
        elif c == "status_revisao":
            out[c] = "pendente"
        else:
            out[c] = reg[c]
    return out


def colunas_ml():
    cols = ["id", "idade_meses", "sexo_f"]
    cols += COLUNAS_ITENS
    cols += [f"ambiente_{slug(a)}" for a in AMBIENTES]
    cols += [f"parceiro_{slug(p)}" for p in PARCEIROS]
    cols += ["suporte_necessario", "usa_oralidade"]
    cols += [f"meio_sem_oral_{i}" for i in range(len(MEIO_SEM_ORAL))]
    cols += ["meio_com_oralidade", "contextualizacao_linguagem"]
    cols += [f"comp_{i + 1:02d}" for i in range(len(COMPORTAMENTOS))]
    cols += ["proc_expressiva", "proc_compreensao", "proc_cognitivo", "proc_total",
             "nivel_matriz_regra", "nivel_matriz", "particao", "fold"]
    return cols


def para_ml(reg):
    out = {"id": reg["id"], "idade_meses": reg["idade_meses"], "sexo_f": int(reg["sexo"] == "F")}
    for c in COLUNAS_ITENS:
        out[c] = reg[c]
    for i, a in enumerate(AMBIENTES):
        out[f"ambiente_{slug(a)}"] = int(reg["ambiente"] == i)
    for i, p in enumerate(PARCEIROS):
        out[f"parceiro_{slug(p)}"] = int(reg["parceiro_comunicacional"] == i)
    out["suporte_necessario"] = reg["suporte_necessario"]
    out["usa_oralidade"] = reg["usa_oralidade"]
    for i in range(len(MEIO_SEM_ORAL)):
        out[f"meio_sem_oral_{i}"] = int(reg["meio_sem_oralidade"] == i)
    out["meio_com_oralidade"] = reg["meio_com_oralidade"]
    out["contextualizacao_linguagem"] = reg["contextualizacao_linguagem"]
    for i in range(len(COMPORTAMENTOS)):
        out[f"comp_{i + 1:02d}"] = int(i in reg["comportamentos"])
    for c in ["proc_expressiva", "proc_compreensao", "proc_cognitivo", "proc_total", "nivel_matriz_regra"]:
        out[c] = reg[c]
    out["nivel_matriz"] = reg["nivel"]
    out["particao"] = reg["particao"]
    out["fold"] = reg["fold"]
    return out


def escrever_csv(caminho, linhas, colunas):
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=colunas, delimiter=";")
        w.writeheader()
        w.writerows(linhas)


def escrever_codebook(caminho):
    L = []
    a = L.append
    a(f"# MARSOCH v{VERSAO} — Dicionário de dados (codebook)\n")
    a("Gerado automaticamente por `gerar_marsoch.py`. Arquivos: `marsoch_v1.csv` (valores em texto) "
      "e `marsoch_v1_ml.csv` (codificação numérica). Separador `;`, UTF-8 com BOM.\n")
    a("**Status:** versão inicial (v1), anterior à validação por especialistas; valores, regras e pontuações "
      "foram revistos na v2.\n")
    a("## Alvo e rótulos\n")
    a("| Coluna | Tipo | Descrição |\n|---|---|---|")
    a("| `nivel_matriz` | ordinal 1–7 | **Alvo principal.** Nível da Communication Matrix do perfil gerado pelas regras clínicas. |")
    a("| `nome_nivel_matriz` | texto | Nome do nível (só no arquivo legível). |")
    a("| `nivel_matriz_regra` | ordinal 1–7 | Nível obtido pela pontuação PROC e pela tabela de cruzamento. **Auditoria — não usar como entrada.** |")
    a("| `proc_expressiva`, `proc_compreensao`, `proc_cognitivo`, `proc_total` | inteiro | Pontuação PROC aproximada (0–70, 0–60, 0–70, 0–200). **Derivadas — não usar como entrada** ao prever `nivel_matriz` (vazamento). Podem servir de alvo para regressão. |")
    a("| `desenvolvimento_cognitivo` | ordinal 0–3 | Pode servir de alvo secundário (estágio cognitivo); nesse caso, retirá-lo das entradas. |\n")
    a("## Níveis da Communication Matrix\n")
    a("| Nível | Nome | Idade mínima na base (meses) | Registros |\n|---|---|---|---|")
    for n, nome in NIVEIS.items():
        a(f"| {n} | {nome} | {IDADE_MIN[n]} | {N_POR_NIVEL[n]} |")
    a("\n## Tabela de cruzamento PROC → Matriz\n")
    a("| Pontuação PROC total | Nível |\n|---|---|")
    for lo, hi, nv in FAIXAS_PROC:
        a(f"| {lo}–{hi} | {nv} |")
    a("\nFaixas originais: `dados/cruzamento_matriz_protocolo.txt` (10–150). Estendidas para cobrir 0–200 sem lacunas: 0–9 → 1 e 151–200 → 7 (o nível VII é o teto da Matriz).\n")
    a("## Variáveis de entrada\n")
    a("| Coluna (arquivo numérico) | Coluna no `marsoch.csv` original | Código → valor | Pontos PROC | Área PROC |\n|---|---|---|---|---|")
    a("| `idade_meses` | — (nova) | inteiro 12–48 | — | — |")
    a("| `sexo_f` | — (nova) | 0 = masculino, 1 = feminino | — | — |")
    for col, orig, cats, _lim, pts, area in ITENS_ORDINAIS:
        cod = "<br>".join(f"{i} = {c}" for i, c in enumerate(cats))
        p = ", ".join(str(x) for x in pts) if pts else "não pontuado (síntese qualitativa)"
        a(f"| `{col}` | `{orig}` | {cod} | {p} | {area} |")
    a("| `ambiente_*` (one-hot) | `Ambiente` | " + "<br>".join(f"`ambiente_{slug(x)}` = {x}" for x in AMBIENTES) + " | — | contexto |")
    a("| `parceiro_*` (one-hot) | `ParceiroComunicacional` | " + "<br>".join(f"`parceiro_{slug(x)}` = {x}" for x in PARCEIROS) + " | — | contexto |")
    a("| `suporte_necessario` | `SuporteNecessario` | " + "<br>".join(f"{i} = {x}" for i, x in enumerate(SUPORTES)) + " | — | contexto |")
    a("| `usa_oralidade` | — (nova) | 0 = não usa fala, 1 = usa fala | — | — |")
    a("| `meio_sem_oral_*` (one-hot) | `MeiosDeComunicaçãoSemOralidade` | " + "<br>".join(f"`meio_sem_oral_{i}` = {x}" for i, x in enumerate(MEIO_SEM_ORAL)) + " | " + ", ".join(map(str, PONTOS_MEIO_SEM_ORAL)) + " | expressiva |")
    a("| `meio_com_oralidade` | `MeiosDeComunicaçãoComOralidade` | " + "<br>".join(f"{i} = {x}" for i, x in enumerate(MEIO_COM_ORAL)) + " | " + ", ".join(map(str, PONTOS_MEIO_COM_ORAL)) + " | expressiva |")
    a("| `contextualizacao_linguagem` | `Níveis de contextualização da lingaguem` | " + "<br>".join(f"{i} = {x}" for i, x in enumerate(CONTEXTUALIZACAO)) + " | " + ", ".join(map(str, PONTOS_CONTEXTUALIZACAO)) + " | expressiva |")
    a("\n## Comportamentos comunicativos (`comportamentos` / `comp_XX`, multi-rótulo, 1 a 3 por criança)\n")
    a("| Coluna | Comportamento | Texto original | Níveis plausíveis |\n|---|---|---|---|")
    for i, (t, o, lo, hi, eo, ps) in enumerate(COMPORTAMENTOS):
        extra = " (exige fala)" if eo else (" (comum sem fala)" if ps else "")
        a(f"| `comp_{i + 1:02d}` | {t} | {o} | {lo}–{hi}{extra} |")
    a(f"\nExcluído da geração: *{COMPORTAMENTO_EXCLUIDO[0]}* ({COMPORTAMENTO_EXCLUIDO[2]}).\n")
    a("## Metadados\n")
    a("| Coluna | Descrição |\n|---|---|")
    a("| `id` | Identificador MARSOCH_0001…0200 |")
    a("| `particao` | `treino` / `teste` (teste = fold 5, cerca de 20%), estratificado por nível |")
    a("| `fold` | 1–5, estratificado por nível, para validação cruzada |")
    a("| `sintetico` | Sempre 1 (registro sintético) |")
    a(f"| `versao_base`, `semente` | {VERSAO}, {SEMENTE} |")
    a("| `status_revisao` | `pendente` até a revisão clínica |")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def escrever_revisao(registros):
    os.makedirs(REVISAO, exist_ok=True)
    # 1) Todos os registros, com campos para o parecer da especialista
    linhas = []
    for reg in sorted(registros, key=lambda r: r["id"]):
        t = para_texto(reg)
        t.update({"parecer_nivel_concorda (S/N)": "", "parecer_nivel_correto": "",
                  "parecer_colunas_incoerentes": "", "parecer_comentario": ""})
        linhas.append(t)
    escrever_csv(os.path.join(REVISAO, "01_registros_para_revisao.csv"), linhas,
                 list(linhas[0].keys()))
    # 2) Regras: cada valor de cada item, faixa de níveis em que tende a aparecer e pontos
    dist = defaultdict(Counter)
    for reg in registros:
        for c in COLUNAS_ITENS + ["meio_sem_oralidade", "meio_com_oralidade", "contextualizacao_linguagem", "suporte_necessario"]:
            dist[(c, reg[c])][reg["nivel"]] += 1
    regras = []
    def add(col, orig, cats, pts):
        for i, v in enumerate(cats):
            cnt = dist[(col, i)]
            niveis = sorted(cnt)
            regras.append({
                "coluna": col, "coluna_original": orig, "codigo": i, "valor": v,
                "pontos_proc": "" if pts is None else pts[i],
                "niveis_em_que_aparece": f"{niveis[0]}–{niveis[-1]}" if niveis else "não gerado",
                "registros_por_nivel": " ".join(f"N{n}:{cnt[n]}" for n in niveis),
                "parecer_concorda (S/N)": "", "parecer_niveis_corretos": "",
                "parecer_pontos_corretos": "", "parecer_comentario": ""})
    for col, orig, cats, _lim, pts, _a in ITENS_ORDINAIS:
        add(col, orig, cats, pts)
    add("meio_sem_oralidade", "MeiosDeComunicaçãoSemOralidade", MEIO_SEM_ORAL, PONTOS_MEIO_SEM_ORAL)
    add("meio_com_oralidade", "MeiosDeComunicaçãoComOralidade", MEIO_COM_ORAL, PONTOS_MEIO_COM_ORAL)
    add("contextualizacao_linguagem", "Níveis de contextualização da lingaguem", CONTEXTUALIZACAO, PONTOS_CONTEXTUALIZACAO)
    add("suporte_necessario", "SuporteNecessario", SUPORTES, None)
    for i, (t, o, lo, hi, eo, ps) in enumerate(COMPORTAMENTOS):
        regras.append({"coluna": f"comp_{i + 1:02d}", "coluna_original": "DescricaoComportamento",
                       "codigo": i + 1, "valor": t, "pontos_proc": "",
                       "niveis_em_que_aparece": f"{lo}–{hi}" + (" (exige fala)" if eo else ""),
                       "registros_por_nivel": "", "parecer_concorda (S/N)": "",
                       "parecer_niveis_corretos": "", "parecer_pontos_corretos": "",
                       "parecer_comentario": ""})
    escrever_csv(os.path.join(REVISAO, "02_regras_por_valor.csv"), regras, list(regras[0].keys()))
    # 3) Correções de texto feitas sobre o marsoch.csv original
    corr = []
    for col, orig, cats, *_ in ITENS_ORDINAIS:
        pass
    for t, o, *_ in COMPORTAMENTOS:
        if t != o:
            corr.append({"coluna": "DescricaoComportamento", "original": o, "corrigido": t})
    corr += [
        {"coluna": "nomes de colunas", "original": "response ao interlocutor", "corrigido": "responde_interlocutor"},
        {"coluna": "nomes de colunas", "original": "Níveis de contextualização da lingaguem", "corrigido": "contextualizacao_linguagem"},
        {"coluna": "nomes de colunas", "original": " CompreensãoDaLinguagemVerbal (espaço inicial)", "corrigido": "compreensao_linguagem_verbal"},
        {"coluna": "Níveis de contextualização", "original": "lingaugem refere-se somente situações imediata e concreta", "corrigido": CONTEXTUALIZACAO[1]},
        {"coluna": "Níveis de contextualização", "original": "linguagem vai além da situação imediata referindo-se a eventos mais distantes no tempo", "corrigido": CONTEXTUALIZACAO[3]},
        {"coluna": "MeiosDeComunicaçãoSemOralidade", "original": "vocalizações não articuladas e articuladas com entonação da lingua (jargão)", "corrigido": MEIO_SEM_ORAL[4]},
        {"coluna": "Nível do desenvolvimento do simbolismo", "original": "não apresenta conduta simbólica somente sensóreo motora", "corrigido": ITEM["simbolismo"][2][0]},
        {"coluna": "Nível do desenvolvimento do simbolismo", "original": "faz convencional dos objetos", "corrigido": ITEM["simbolismo"][2][1] + " [CONFIRMAR]"},
        {"coluna": "Nível do desenvolvimento do simbolismo", "original": "usa bonecos ou outro parceiros no brinquedo simbólico", "corrigido": ITEM["simbolismo"][2][3]},
        {"coluna": "Compreensão verbal", "original": "não apresenta respostas a linguagem", "corrigido": ITEM["compreensao_verbal"][2][0]},
        {"coluna": "Compreensão verbal", "original": "compreende ordens com três ou mais ações, solicitações e comentários somente quando se refere a objetos, pessoas ou situações presentes", "corrigido": ITEM["compreensao_verbal"][2][5]},
        {"coluna": "Compreensão verbal", "original": "compreende ordens de três ou mais ações solicitação ruins e comentários que se refere a objetos, pessoas ou situações ausentes", "corrigido": ITEM["compreensao_verbal"][2][6]},
        {"coluna": "HabilidadesComunicativasExpressivas", "original": "comunicação intencional plurifuncional, ampla participação em atividade dialógica por meios verbais, não ligados ao contexto imediato por meios não verbais, mas simbólicos", "corrigido": ITEM["habilidades_expressivas"][2][4] + " [CONFIRMAR: trecho final parecia duplicado]"},
        {"coluna": " CompreensãoDaLinguagemVerbal", "original": "não demostra compreensão da linguagem oral", "corrigido": ITEM["compreensao_linguagem_verbal"][2][0]},
        {"coluna": "AspectosDoDesenvolvimentoCognitivo", "original": "sensório motor – fases iniciais / fases  avançadas / transição entre sensório motor e representativo", "corrigido": "sensório-motor (hífen; espaços duplos removidos)"},
        {"coluna": "DescricaoComportamento", "original": "balança a cabeça negativamente (aparece 2 vezes)", "corrigido": "mantido uma única vez"},
        {"coluna": "DescricaoComportamento", "original": "palavra em braile", "corrigido": "palavra em braille — excluído da geração (escopo sem deficiência visual) [CONFIRMAR]"},
        {"coluna": "todas", "original": "espaços sobrando no início/fim e maiúsculas inconsistentes", "corrigido": "removidos; inicial minúscula nos valores descritivos"},
    ]
    for c in corr:
        c.update({"parecer_aprova (S/N)": "", "parecer_texto_correto": ""})
    escrever_csv(os.path.join(REVISAO, "03_correcoes_de_texto.csv"), corr, list(corr[0].keys()))


def main():
    os.makedirs(SAIDA, exist_ok=True)
    registros, rejeitados = gerar()
    ordenados = sorted(registros, key=lambda r: r["id"])
    escrever_csv(os.path.join(SAIDA, "marsoch_v1.csv"), [para_texto(r) for r in ordenados], ORDEM_LEGIVEL)
    escrever_csv(os.path.join(SAIDA, "marsoch_v1_ml.csv"), [para_ml(r) for r in ordenados], colunas_ml())
    escrever_codebook(os.path.join(SAIDA, "codebook.md"))
    escrever_revisao(registros)
    resumo = {
        "versao": VERSAO, "semente": SEMENTE, "registros": len(registros),
        "por_nivel": dict(sorted(Counter(r["nivel"] for r in registros).items())),
        "sexo": dict(Counter(r["sexo"] for r in registros)),
        "candidatos_rejeitados_por_nivel": dict(sorted(rejeitados.items())),
        "concordancia_exata_nivel_vs_regra": round(sum(r["nivel"] == r["nivel_matriz_regra"] for r in registros) / len(registros), 4),
    }
    with open(os.path.join(SAIDA, "resumo_geracao.json"), "w", encoding="utf-8") as f:
        json.dump(resumo, f, ensure_ascii=False, indent=2)
    print(json.dumps(resumo, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
