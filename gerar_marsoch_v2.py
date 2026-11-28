# -*- coding: utf-8 -*-
"""
MARSOCH v2 — base sintética, balanceada e pronta para aprendizado de máquina,
que integra PROC (Zorzi & Hage) + Communication Matrix (Rowland) + perfil
sensorial (modelo de quadrantes de Dunn) e traz a especificação de adaptação da
História Social para o módulo generativo do PROTEA-M.

Reaproveita as regras clínicas e a calibração da v1 (gerar_marsoch.py).
Uso:  python gerar_marsoch_v2.py      (biblioteca padrão; semente fixa)
Saída: v2/marsoch_v2.csv (numérica), v2/marsoch_v2_texto.xlsx (textual) e v2/codebook.md
"""
import csv
import json
import os
import random
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerar_marsoch as v1  # noqa: E402

VERSAO = "2.2.0"
SEMENTE = 20261129
N_POR_NIVEL = 500                      # 7 × 500 = 3.500 registros
N_BINARIO_POR_NIVEL_PRE = 375          # subconjunto binário: 4 × 375 = 1.500 pré-simbólicos
SAIDA = os.path.join(v1.AQUI, "v2")
CALIBRACAO = False                     # True só para diagnosticar a pontuação (desliga a rejeição)

# ---------------------------------------------------------------------------
# Itens e pontuação PROC (v2.1) — pontos por item conforme o formulário do PROC
# [Zorzi & Hage 2004; transcrição do formulário], com os máximos por área de
# Hage, Pereira & Zorzi (2012): 70 / 60 / 70 = 200.
# Regra de cada subseção (não declarada nas fontes; escolhida porque é a única
# que reproduz o máximo impresso no formulário):
#   "item"       -> pontos da categoria marcada (itens somados na subseção)
#   "maior"      -> pontos do nível mais alto atingido
#   "acumulada"  -> soma dos pontos de todos os níveis até o atingido
# ---------------------------------------------------------------------------
FREQ = v1.FREQ
P_FREQ = [0, 2, 4]          # habilidades dialógicas: 0 / 2 / 4
P_FUNC = [0, 1, 2]          # funções comunicativas: 0 / 1 / 2
P_NARR = [0, 1, 3]          # função narrativa: 0 / 1 / 3

# (coluna, nome no PROC/marsoch.csv, categorias, limiares, pontos, área, regra)
ITENS_ORDINAIS = [
    # --- 1a Habilidades dialógicas (máx. 20 = 5 × 4)
    ("intencao_comunicativa", "Intenção comunicativa", FREQ, [2.6, 4.0], P_FREQ, "expressiva", "item"),
    ("inicia_interacao", "inicia a conversação/interação", FREQ, [2.6, 5.2], P_FREQ, "expressiva", "item"),
    ("responde_interlocutor", "response ao interlocutor", FREQ, [1.6, 3.7], P_FREQ, "expressiva", "item"),
    ("aguarda_turno", "Aguarda seu turno", FREQ, [3.6, 6.6], P_FREQ, "expressiva", "item"),
    ("participa_atividade", "Participa ativamente da atividade", FREQ, [1.6, 3.7], P_FREQ, "expressiva", "item"),
    # --- 1b Funções comunicativas (máx. 15 = 6 × 2 + 3)
    ("funcao_instrumental", "Instrumental", FREQ, [1.4, 2.5], P_FUNC, "expressiva", "item"),
    ("funcao_protesto", "Protesto", FREQ, [1.4, 2.5], P_FUNC, "expressiva", "item"),
    ("funcao_interativa", "Interativa", FREQ, [2.6, 5.0], P_FUNC, "expressiva", "item"),
    ("funcao_nomeacao", "Nomeação", FREQ, [5.2, 6.9], P_FUNC, "expressiva", "item"),
    ("funcao_informativa", "Informativa", FREQ, [6.4, 8.0], P_FUNC, "expressiva", "item"),
    ("funcao_heuristica", "Heurística", FREQ, [6.8, 8.6], P_FUNC, "expressiva", "item"),
    ("funcao_narrativa", "Narrativa", FREQ, [7.8, 9.2], P_NARR, "expressiva", "item"),
    # --- 1c Meios de comunicação sem oralidade (gestos e vocalizações, colunas separadas como no PROC)
    ("gestos", "Meios de comunicação: gestos", [
        "ausência de gestos comunicativos",
        "gestos não simbólicos elementares (pegar na mão e levar, cutucar, puxar)",
        "gestos não simbólicos convencionais (apontar, negar com a cabeça, chamar com a mão)",
        "gestos simbólicos",
    ], [1.4, 3.3, 4.7], [0, 1, 2, 5], "expressiva", "maior"),
    ("vocalizacoes", "Meios de comunicação: vocalizações", [
        "ausência de vocalizações",
        "somente vocalizações não articuladas",
        "vocalizações não articuladas e articuladas com entonação da língua (jargão)",
    ], [0.8, 3.0], [0, 1, 2], "expressiva", "maior"),
    # --- 2 Compreensão verbal (máx. 60; nível mais alto)
    ("compreensao_verbal", "Compreensão verbal", [
        "não apresenta respostas à linguagem",
        "responde assistematicamente",
        "atende quando é chamado",
        "compreende ordens situacionais com uma ação, acompanhadas de gestos",
        "compreende ordens situacionais com uma ação, sem gestos",
        "compreende ordens com até duas ações",
        "compreende ordens com três ou mais ações, solicitações e comentários somente quando se referem a objetos, pessoas ou situações presentes",
        "compreende ordens com três ou mais ações, solicitações e comentários que se referem a objetos, pessoas ou situações ausentes",
    ], [1.2, 2.2, 3.1, 4.1, 5.2, 6.6, 8.0], [0, 10, 20, 30, 40, 50, 60, 60], "compreensao", "maior"),
    # --- 3a Formas de manipulação dos objetos (máx. 10; nível mais alto)
    ("manipulacao_objetos", "FormasDeManipulaçãoDosObjetos", v1.ITEM["manipulacao_objetos"][2],
     [1.2, 1.8, 2.6, 3.6, 5.0, 6.6, 8.0], [0, 0, 1, 1, 1, 2, 5, 10], "cognitivo", "maior"),
    # --- 3b Simbolismo (máx. 20; acumulada 0+1+2+3+4+5+5)
    ("simbolismo", "Nível do desenvolvimento do simbolismo", v1.ITEM["simbolismo"][2],
     [1.8, 3.6, 5.1, 6.4, 7.5, 8.6], [0, 1, 2, 3, 4, 5, 5], "cognitivo", "acumulada"),
    # --- 3c Organização do brinquedo (máx. 20; acumulada)
    ("organizacao_brinquedo", "NívelDeOrganizaçãoDoBrinquedo", v1.ITEM["organizacao_brinquedo"][2],
     [2.4, 3.6, 5.0, 6.4, 7.8, 8.9], [0, 1, 2, 3, 4, 5, 5], "cognitivo", "acumulada"),
    # --- 3d Imitação (máx. 20 = gestual 1+3 + sonora 2+3+5+6; acumulada)
    ("imitacao_gestual", "Imitação gestual", [
        "não reage",
        "imita gestos visíveis no próprio corpo",
        "imita gestos não visíveis no próprio corpo (ex.: segurar a orelha, mostrar a língua)",
    ], [2.0, 4.2], [0, 1, 3], "cognitivo", "acumulada"),
    ("imitacao_sonora", "Imitação sonora", [
        "não reage",
        "imita sílabas",
        "imita onomatopeias",
        "imita palavras",
        "imita frases",
    ], [1.8, 3.2, 5.6, 7.0], [0, 2, 3, 5, 6], "cognitivo", "acumulada"),
    # --- Sínteses qualitativas (sem pontos)
    ("habilidades_expressivas", "HabilidadesComunicativasExpressivas", v1.ITEM["habilidades_expressivas"][2],
     v1.ITEM["habilidades_expressivas"][3], None, "sintese", None),
    ("compreensao_linguagem_verbal", "CompreensãoDaLinguagemVerbal", v1.ITEM["compreensao_linguagem_verbal"][2],
     v1.ITEM["compreensao_linguagem_verbal"][3], None, "sintese", None),
    ("desenvolvimento_cognitivo", "AspectosDoDesenvolvimentoCognitivo", v1.ITEM["desenvolvimento_cognitivo"][2],
     v1.ITEM["desenvolvimento_cognitivo"][3], None, "sintese", None),
]
ITEM = {it[0]: it for it in ITENS_ORDINAIS}

# 1c Meios com oralidade (verbais): palavras isoladas 7, enunciados de 2 palavras 9,
# frases com 3+ palavras 11, relato imediato 13, relato não imediato 15
MEIO_COM_ORAL = [
    v1.NA,
    "palavras isoladas contextuais",
    "palavras isoladas referenciais",
    "enunciados de duas palavras",
    "frases telegráficas com 3 ou mais palavras de categorias diferentes",
    "relato de experiências imediatas com frases com 5/6 palavras sem omissões de elementos",
    "relato verbal de experiências não imediatas",
]
PONTOS_MEIO_COM_ORAL = [0, 7, 7, 9, 11, 13, 15]
LIMIARES_COM_ORAL = [-99, 6.0, 6.9, 7.6, 8.4, 9.1]     # quem fala tem pelo menos a categoria 1
IDX_FRASES = 4                                           # "frases telegráficas com 3 ou mais palavras"
IDX_RELATO = 5                                           # "relato de experiências imediatas"
# 1d Contextualização: 5 / 10 / 15 (0 = não se aplica)
CONTEXTUALIZACAO = v1.CONTEXTUALIZACAO
PONTOS_CONTEXTUALIZACAO = [0, 5, 10, 15]
LIMIARES_CONTEXTUALIZACAO = v1.LIMIARES_CONTEXTUALIZACAO
# Coerência compreensão verbal (8 categorias) -> síntese de compreensão (5 categorias)
COMP8_PARA_COMP5 = {0: {0}, 1: {0}, 2: {0}, 3: {1}, 4: {1}, 5: {2}, 6: {3}, 7: {4}}


def pontos_item(col, cat):
    it = ITEM[col]
    return sum(it[4][:cat + 1]) if it[6] == "acumulada" else it[4][cat]


def pontuar_proc(reg):
    """Pontuação PROC (v2.1). Devolve (expressiva, compreensão, cognitivo)."""
    dial_func = sum(pontos_item(c, reg[c]) for c in ITEM if ITEM[c][6] == "item")
    gestos = pontos_item("gestos", reg["gestos"])
    # meios: gestos + (verbais se fala; senão vocalizações) — máx. 7 sem fala, 20 com fala
    meios = gestos + (PONTOS_MEIO_COM_ORAL[reg["meio_com_oralidade"]] if reg["usa_oralidade"]
                      else pontos_item("vocalizacoes", reg["vocalizacoes"]))
    expr = dial_func + meios + PONTOS_CONTEXTUALIZACAO[reg["contextualizacao_linguagem"]]
    comp = pontos_item("compreensao_verbal", reg["compreensao_verbal"])
    cogn = sum(pontos_item(c, reg[c]) for c in ("manipulacao_objetos", "simbolismo", "organizacao_brinquedo",
                                                 "imitacao_gestual", "imitacao_sonora"))
    return expr, comp, cogn


def gerar_registro(rng, nivel):
    """Gera um perfil coerente para o nível-alvo (None se violar regra dura)."""
    hab = rng.gauss(0, v1.SIGMA_HAB)
    reg = {"nivel": nivel}
    reg["idade_meses"] = rng.randint(v1.IDADE_MIN[nivel], v1.IDADE_MAX)
    lat_base = nivel + hab
    if nivel == 7:
        # nível VII aberto no topo: da combinação de 2–3 símbolos à linguagem narrativa
        prog = (reg["idade_meses"] - v1.IDADE_MIN[7]) / (v1.IDADE_MAX - v1.IDADE_MIN[7])
        lat_base = 6.8 + hab + rng.uniform(0.0, 1.0) * prog * 2.4

    for col, _n, cats, lim, _p, _a, _r in ITENS_ORDINAIS:
        reg[col] = min(v1.categoria(lat_base + rng.gauss(0, v1.SIGMA_ITEM), lim), len(cats) - 1)

    oral = rng.random() < v1.P_ORAL[nivel]
    reg["usa_oralidade"] = int(oral)
    if oral:
        reg["meio_com_oralidade"] = max(1, v1.categoria(lat_base + rng.gauss(0, v1.SIGMA_ITEM), LIMIARES_COM_ORAL))
        reg["contextualizacao_linguagem"] = max(1, v1.categoria(lat_base + rng.gauss(0, v1.SIGMA_ITEM), LIMIARES_CONTEXTUALIZACAO))
    else:
        reg["meio_com_oralidade"] = 0
        reg["contextualizacao_linguagem"] = 0

    reg["ambiente"] = rng.randrange(len(v1.AMBIENTES))
    reg["parceiro_comunicacional"] = v1.escolher(rng, v1.PARCEIRO_POR_AMBIENTE[reg["ambiente"]])
    reg["suporte_necessario"] = v1.categoria(lat_base + rng.gauss(0, v1.SIGMA_ITEM), v1.LIMIARES_SUPORTE)

    # Comportamentos da Matriz: 1 a 3 entre os plausíveis no nível
    cand = []
    for i, (_t, _o, lo, hi, exige_oral, prefere_sem) in enumerate(v1.COMPORTAMENTOS):
        if not (lo <= nivel <= hi) or (exige_oral and not oral):
            continue
        cand.append((i, 0.4 if (prefere_sem and oral) else (2.0 if prefere_sem else 1.0)))
    k = min(len(cand), 1 + v1.escolher(rng, [0.35, 0.40, 0.25]))
    escolhidos, pool = [], list(cand)
    for _ in range(k):
        j = v1.escolher(rng, [p for _, p in pool])
        escolhidos.append(pool.pop(j)[0])
    if oral and nivel >= 6 and 32 not in escolhidos and rng.random() < 0.7:
        escolhidos[-1] = 32          # quem fala tende a ter "palavra falada" entre os comportamentos
    reg["comportamentos"] = sorted(set(escolhidos))

    # ---- Regras duras de coerência
    if reg["compreensao_linguagem_verbal"] not in COMP8_PARA_COMP5[reg["compreensao_verbal"]]:
        reg["compreensao_linguagem_verbal"] = min(COMP8_PARA_COMP5[reg["compreensao_verbal"]])
    if reg["desenvolvimento_cognitivo"] not in v1.SIMB_PARA_COGN[reg["simbolismo"]]:
        return None
    if not oral and reg["habilidades_expressivas"] >= 3:      # expressão verbal exige oralidade
        reg["habilidades_expressivas"] = 2 if nivel >= 5 else 1
    if oral and reg["habilidades_expressivas"] < 3 and nivel >= 7:
        reg["habilidades_expressivas"] = 3
    if nivel == 1:                                             # nível I: sem intenção comunicativa
        reg["habilidades_expressivas"] = 0
        reg["intencao_comunicativa"] = 0
        reg["gestos"] = 0                                      # comportamentos pré-intencionais não são gestos comunicativos
    if nivel >= 2 and reg["habilidades_expressivas"] == 0:
        reg["habilidades_expressivas"] = 1
    if nivel >= 3 and reg["intencao_comunicativa"] == 0:       # a partir do III a comunicação é intencional
        reg["intencao_comunicativa"] = 1
    if nivel == 4 and reg["gestos"] < 2:                       # nível IV é definido pelos gestos convencionais
        reg["gestos"] = 2
    if not oral and reg["imitacao_sonora"] > 2:                # imitar palavras ou frases exige fala
        reg["imitacao_sonora"] = 2
    if reg["imitacao_sonora"] == 4 and reg["meio_com_oralidade"] < 3:   # imitar frases exige enunciados de 2+ palavras
        reg["imitacao_sonora"] = 3
    if reg["simbolismo"] == 6 and not oral:                    # relato verbal no brincar exige fala
        return None
    if reg["funcao_narrativa"] == 2 and reg["meio_com_oralidade"] < IDX_RELATO and reg["contextualizacao_linguagem"] < 3:
        reg["funcao_narrativa"] = 1
    if nivel <= 4 and reg["funcao_nomeacao"] > 0 and not oral:
        reg["funcao_nomeacao"] = 0 if nivel <= 3 else min(reg["funcao_nomeacao"], 1)

    # ---- Pontuação PROC (v2.1) e nível pela tabela de cruzamento
    expr, comp, cogn = pontuar_proc(reg)
    reg["proc_expressiva"], reg["proc_compreensao"], reg["proc_cognitivo"] = expr, comp, cogn
    reg["proc_total"] = expr + comp + cogn
    reg["nivel_matriz_regra"] = v1.nivel_por_pontuacao(reg["proc_total"])
    if abs(reg["nivel_matriz_regra"] - nivel) > 1 and not CALIBRACAO:
        return None                                            # perfil incoerente com o nível
    return reg


def assinatura(reg):
    chaves = list(ITEM) + ["usa_oralidade", "meio_com_oralidade", "contextualizacao_linguagem", "ambiente",
                           "parceiro_comunicacional", "suporte_necessario", "idade_meses"]
    return tuple(reg[c] for c in chaves) + tuple(reg["comportamentos"])

# ---------------------------------------------------------------------------
# Perfil sensorial — modelo de quadrantes de Dunn (ITSP / Sensory Profile 2)
# Classificação de cada quadrante: 0 = desempenho típico, 1 = diferença
# provável, 2 = diferença definitiva. Limiar alto (hiporresponsividade):
# registro baixo (passivo) e busca sensorial (ativo). Limiar baixo
# (hiper-responsividade): sensibilidade sensorial (passivo) e evitação (ativo).
# ---------------------------------------------------------------------------
QUADRANTES = [
    # coluna, nome, fator (alto/baixo), P(típico), P(provável)  -> resto = definitiva
    ("sens_registro_baixo", "Registro baixo", "alto", 0.50, 0.25),
    ("sens_busca_sensorial", "Busca sensorial", "alto", 0.60, 0.20),
    ("sens_sensibilidade", "Sensibilidade sensorial", "baixo", 0.45, 0.25),
    ("sens_evitacao", "Evitação sensorial", "baixo", 0.50, 0.25),
]
CLASSE_QUADRANTE = ["desempenho típico", "diferença provável", "diferença definitiva"]

# Reatividade por modalidade: 0 = hiporreativo, 1 = típico, 2 = hiper-reativo
MODALIDADES = [
    # coluna, nome, P(hiper) base, P(hipo) base
    ("reat_auditiva", "auditiva", 0.45, 0.15),
    ("reat_visual", "visual", 0.30, 0.10),
    ("reat_tatil", "tátil", 0.35, 0.15),
    ("reat_vestibular", "vestibular (movimento)", 0.20, 0.20),
    ("reat_oral", "oral (gustativa/olfativa)", 0.30, 0.10),
]
CLASSE_REAT = ["hiporreativo", "típico", "hiper-reativo"]


def norm_cdf(x):
    import math
    return 0.5 * (1 + math.erf(x / 2 ** 0.5))


def norm_ppf(p):
    # inversa aproximada (Acklam) suficiente para limiares
    import math
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549671010336793e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    pl, ph = 0.02425, 1 - 0.02425
    if p < pl:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > ph:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


CARGA_FATOR = 0.75   # correlação entre quadrantes do mesmo limiar ≈ 0,75² ≈ 0,56


def gerar_sensorial(rng):
    f_alto, f_baixo = rng.gauss(0, 1), rng.gauss(0, 1)
    out = {}
    for col, _n, fator, p0, p1 in QUADRANTES:
        f = f_alto if fator == "alto" else f_baixo
        z = CARGA_FATOR * f + (1 - CARGA_FATOR ** 2) ** 0.5 * rng.gauss(0, 1)
        t1, t2 = norm_ppf(p0), norm_ppf(p0 + p1)
        out[col] = 0 if z < t1 else (1 if z < t2 else 2)
    hiper_ok = max(out["sens_sensibilidade"], out["sens_evitacao"])
    hipo_ok = max(out["sens_registro_baixo"], out["sens_busca_sensorial"])
    for col, _n, ph, pl in MODALIDADES:
        # probabilidade escalada pela intensidade do quadrante correspondente
        p_hiper = min(0.95, ph * (0.0, 1.3, 1.9)[hiper_ok])
        p_hipo = min(0.95, pl * (0.0, 1.5, 2.4)[hipo_ok])
        r = rng.random()
        if r < p_hiper:
            out[col] = 2
        elif r < p_hiper + p_hipo:
            out[col] = 0
        else:
            out[col] = 1
    return out


# ---------------------------------------------------------------------------
# Especificação de adaptação da História Social (derivada; contrato preditivo→generativo)
# ---------------------------------------------------------------------------
HS_REPRESENTACAO = [
    "fotografias reais do próprio ambiente da criança + objeto de referência concreto apresentado junto",
    "fotografias reais com gesto convencional modelado (apontar, acenar, balançar a cabeça)",
    "fotografias ou desenhos realistas (símbolos concretos: parecem com o que representam)",
    "pictogramas (símbolos abstratos) acompanhados da palavra escrita",
    "ilustrações com frases curtas (linguagem: combinação de símbolos)",
]
HS_TEXTO = [
    "sem texto na página: o adulto narra",
    "uma palavra-chave por quadro",
    "frase curta por quadro (até 5 palavras)",
    "frases simples por quadro (até 10 palavras)",
]
HS_MEDIACAO = [
    "adulto lê, modela e conduz fisicamente cada passo",
    "adulto lê e aponta cada quadro; criança observa e imita",
    "leitura compartilhada: criança acompanha e responde",
]
CANAL = [
    "corporal/gestual não simbólico",
    "gestos convencionais e vocalizações",
    "símbolos concretos (fotos, objetos, pantomima)",
    "símbolos abstratos sem fala (pictogramas, sinais, escrita)",
    "fala",
]


def especificacao_hs(reg, sens):
    nv = reg["nivel"]
    comp5 = reg["compreensao_linguagem_verbal"]
    out = {}
    out["hs_representacao_visual"] = {1: 0, 2: 0, 3: 0, 4: 1, 5: 2, 6: 3, 7: 4}[nv]
    if nv <= 4:
        txt = 0
    elif nv <= 6:
        txt = 1
    else:
        txt = 3 if reg["meio_com_oralidade"] >= IDX_FRASES and comp5 >= 3 else 2
    out["hs_texto"] = txt
    out["hs_acoes_por_instrucao"] = {0: 1, 1: 1, 2: 2, 3: 3, 4: 3}[comp5]
    quadros = 3 if nv <= 2 else (4 if nv <= 5 else 5)
    if reg["manipulacao_objetos"] in (1, 4):       # desiste no obstáculo / atenção curta
        quadros = max(3, quadros - 1)
    out["hs_numero_quadros"] = quadros
    out["hs_mediacao_adulto"] = 0 if nv <= 3 else (1 if nv <= 5 else 2)
    aud = sens["reat_auditiva"] == 2 or max(sens["sens_sensibilidade"], sens["sens_evitacao"]) == 2
    out["hs_restricao_auditiva"] = int(aud)
    out["hs_restricao_visual"] = int(sens["reat_visual"] == 2)
    out["hs_restricao_tatil"] = int(sens["reat_tatil"] == 2)
    out["hs_restricao_vestibular"] = int(sens["reat_vestibular"] == 2)
    out["hs_restricao_oral"] = int(sens["reat_oral"] == 2)
    out["hs_reforco_seguranca"] = int(sens["sens_busca_sensorial"] >= 1 or sens["sens_registro_baixo"] == 2
                                      or sum(sens[m[0]] == 0 for m in MODALIDADES) >= 2)
    out["hs_quadro_autorregulacao"] = int(sens["sens_evitacao"] >= 1 or sens["sens_sensibilidade"] == 2)
    if reg["usa_oralidade"]:
        canal = 4
    elif nv >= 6:
        canal = 3
    elif nv == 5:
        canal = 2
    elif nv == 4:
        canal = 1
    else:
        canal = 0
    out["canal_comunicacao"] = canal
    return out


# ---------------------------------------------------------------------------
# Geração
# ---------------------------------------------------------------------------
def gerar():
    rng = random.Random(SEMENTE)
    regs, vistos, rej = [], set(), Counter()
    for nivel in range(1, 8):
        sexos = ["M"] * (N_POR_NIVEL * 4 // 5) + ["F"] * (N_POR_NIVEL // 5)
        rng.shuffle(sexos)
        feitos = 0
        while feitos < N_POR_NIVEL:
            r = gerar_registro(rng, nivel)
            if r is None:
                rej[nivel] += 1
                continue
            sens = gerar_sensorial(rng)
            sig = assinatura(r) + tuple(sens[k] for k in sorted(sens))
            if sig in vistos:
                rej[nivel] += 1
                continue
            vistos.add(sig)
            r["sexo"] = sexos[feitos]
            r.update(sens)
            r.update(especificacao_hs(r, sens))
            regs.append(r)
            feitos += 1
    rng.shuffle(regs)
    for i, r in enumerate(regs, 1):
        r["id"] = f"MARSOCH2_{i:05d}"
    por_nivel = defaultdict(list)
    for r in regs:
        por_nivel[r["nivel"]].append(r)
    for nivel, lst in por_nivel.items():
        ordem = list(lst)
        rng.shuffle(ordem)
        for j, r in enumerate(ordem):
            r["fold"] = j % 5 + 1                       # 100 por nível em cada fold
            r["particao"] = 1 if r["fold"] == 5 else 0  # 1 = teste
        ordem2 = list(lst)
        rng.shuffle(ordem2)
        # subconjunto binário balanceado: 375 por nível I–IV, todos de V–VII,
        # escolhidos estratificando também por fold (75 por fold nos níveis I–IV)
        if nivel <= 4:
            por_fold = defaultdict(list)
            for r in ordem2:
                por_fold[r["fold"]].append(r)
            escolhidos = set()
            for k, l in por_fold.items():
                escolhidos.update(id(x) for x in l[:N_BINARIO_POR_NIVEL_PRE // 5])
            for r in lst:
                r["subconjunto_binario"] = int(id(r) in escolhidos)
        else:
            for r in lst:
                r["subconjunto_binario"] = 1
    return regs, rej


# ---------------------------------------------------------------------------
# Colunas (todas numéricas, exceto id)
# ---------------------------------------------------------------------------
ITENS = [it[0] for it in ITENS_ORDINAIS]
COLS_DIALOGO = ["intencao_comunicativa", "inicia_interacao", "responde_interlocutor", "aguarda_turno",
                "participa_atividade"]
COLS_FUNCOES = [c for c in ITENS if c.startswith("funcao_")]
COLS_MEIOS = ["gestos", "vocalizacoes"]
COLS_PROC_ORD = ["compreensao_verbal", "manipulacao_objetos", "simbolismo", "organizacao_brinquedo",
                 "imitacao_gestual", "imitacao_sonora"]
COLS_SINTESE = ["habilidades_expressivas", "compreensao_linguagem_verbal", "desenvolvimento_cognitivo"]
assert sorted(COLS_DIALOGO + COLS_FUNCOES + COLS_MEIOS + COLS_PROC_ORD + COLS_SINTESE) == sorted(ITENS)
COLS_AMB = [f"ambiente_{v1.slug(a)}" for a in v1.AMBIENTES]
COLS_PAR = [f"parceiro_{v1.slug(p)}" for p in v1.PARCEIROS]
COLS_COMP = [f"comp_{i + 1:02d}" for i in range(len(v1.COMPORTAMENTOS))]
COLS_QUAD = [q[0] for q in QUADRANTES]
COLS_MOD = [m[0] for m in MODALIDADES]
COLS_HS = ["hs_representacao_visual", "hs_texto", "hs_acoes_por_instrucao", "hs_numero_quadros",
           "hs_mediacao_adulto", "hs_restricao_auditiva", "hs_restricao_visual", "hs_restricao_tatil",
           "hs_restricao_vestibular", "hs_restricao_oral", "hs_reforco_seguranca", "hs_quadro_autorregulacao"]

COLUNAS = (["id", "idade_meses", "sexo_f"] + COLS_DIALOGO + COLS_FUNCOES
           + ["usa_oralidade"] + COLS_MEIOS + ["meio_com_oralidade", "contextualizacao_linguagem"]
           + COLS_COMP + COLS_PROC_ORD + COLS_SINTESE
           + COLS_AMB + COLS_PAR + ["suporte_necessario"]
           + COLS_QUAD + COLS_MOD
           + ["proc_expressiva", "proc_compreensao", "proc_cognitivo", "proc_total", "nivel_matriz_regra"]
           + ["nivel_matriz", "alvo_binario", "canal_comunicacao"]
           + COLS_HS
           + ["fold", "particao", "subconjunto_binario"])

ENTRADAS_NIVEL = (["idade_meses", "sexo_f"] + COLS_DIALOGO + COLS_FUNCOES + ["usa_oralidade"] + COLS_MEIOS
                  + ["meio_com_oralidade", "contextualizacao_linguagem"] + COLS_COMP + COLS_PROC_ORD
                  + COLS_SINTESE + COLS_AMB + COLS_PAR + ["suporte_necessario"] + COLS_QUAD + COLS_MOD)
# Relevância verdadeira (pelo mecanismo gerador) para o nível
RELEVANTES = set(COLS_DIALOGO + COLS_FUNCOES + ["usa_oralidade"] + COLS_MEIOS + ["meio_com_oralidade",
                 "contextualizacao_linguagem"] + COLS_COMP + COLS_PROC_ORD + COLS_SINTESE
                 + ["suporte_necessario", "idade_meses"])


def linha(r):
    o = {"id": r["id"], "idade_meses": r["idade_meses"], "sexo_f": int(r["sexo"] == "F")}
    for c in ITENS:
        o[c] = r[c]
    o["usa_oralidade"] = r["usa_oralidade"]
    o["meio_com_oralidade"] = r["meio_com_oralidade"]
    o["contextualizacao_linguagem"] = r["contextualizacao_linguagem"]
    for i, c in enumerate(COLS_COMP):
        o[c] = int(i in r["comportamentos"])
    for i, c in enumerate(COLS_AMB):
        o[c] = int(r["ambiente"] == i)
    for i, c in enumerate(COLS_PAR):
        o[c] = int(r["parceiro_comunicacional"] == i)
    o["suporte_necessario"] = r["suporte_necessario"]
    for c in COLS_QUAD + COLS_MOD:
        o[c] = r[c]
    for c in ["proc_expressiva", "proc_compreensao", "proc_cognitivo", "proc_total", "nivel_matriz_regra"]:
        o[c] = r[c]
    o["nivel_matriz"] = r["nivel"]
    o["alvo_binario"] = int(r["nivel"] >= 5)
    o["canal_comunicacao"] = r["canal_comunicacao"]
    for c in COLS_HS:
        o[c] = r[c]
    o["fold"], o["particao"], o["subconjunto_binario"] = r["fold"], r["particao"], r["subconjunto_binario"]
    return o


# ---------------------------------------------------------------------------
# Versão textual (marsoch_v2_texto.csv): a mesma base decodificada pelo
# dicionário do codebook. Cada coluna textual corresponde a uma ou mais
# colunas numéricas; a conversão é 1:1 e reversível.
# ---------------------------------------------------------------------------
NOME_TEXTO = {   # coluna numérica -> cabeçalho textual (nomes do marsoch.csv/PROC, grafia corrigida)
    "intencao_comunicativa": "Intenção comunicativa",
    "gestos": "Meios de comunicação: gestos",
    "vocalizacoes": "Meios de comunicação: vocalizações",
    "imitacao_gestual": "Imitação gestual",
    "imitacao_sonora": "Imitação sonora",
    "inicia_interacao": "Inicia a conversação/interação",
    "responde_interlocutor": "Responde ao interlocutor",
    "aguarda_turno": "Aguarda seu turno",
    "participa_atividade": "Participa ativamente da atividade",
    "funcao_instrumental": "Função instrumental",
    "funcao_protesto": "Função protesto",
    "funcao_interativa": "Função interativa",
    "funcao_nomeacao": "Função nomeação",
    "funcao_informativa": "Função informativa",
    "funcao_heuristica": "Função heurística",
    "funcao_narrativa": "Função narrativa",
    "simbolismo": "Nível do desenvolvimento do simbolismo",
    "compreensao_verbal": "Compreensão verbal",
    "manipulacao_objetos": "Formas de manipulação dos objetos",
    "organizacao_brinquedo": "Nível de organização do brinquedo",
    "habilidades_expressivas": "Habilidades comunicativas expressivas",
    "compreensao_linguagem_verbal": "Compreensão da linguagem verbal",
    "desenvolvimento_cognitivo": "Aspectos do desenvolvimento cognitivo",
}
NOME_QUAD = {q[0]: f"Sensorial: {q[1].lower()}" for q in QUADRANTES}
NOME_MOD = {m[0]: f"Reatividade {m[1]}" for m in MODALIDADES}
ALVO_BINARIO = ["pré-simbólico (níveis I–IV)", "simbólico (níveis V–VII)"]
ROMANO = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII"}
SIM_NAO = ["não", "sim"]
HS_RESTRICOES = [  # coluna, cabeçalho, instrução quando = 1
    ("hs_restricao_auditiva", "HS: restrição auditiva",
     "não representar sons por onomatopeias nem balões de som; mostrar alertas e avisos do cenário por estímulo "
     "visual calmo; antecipar que os sons reais podem ser altos e que pode usar abafador"),
    ("hs_restricao_visual", "HS: restrição visual",
     "sem luzes piscando, clarões ou cores saturadas; paleta suave, fundo limpo, um foco por quadro"),
    ("hs_restricao_tatil", "HS: restrição tátil",
     "antecipar os contatos táteis próprios do cenário (ex.: roupa molhada, equipamento de proteção, ser segurado) "
     "e incluir uma estratégia de conforto"),
    ("hs_restricao_vestibular", "HS: restrição vestibular",
     "antecipar os deslocamentos e movimentos próprios do cenário (ex.: veículo, ser carregado no colo) e mostrar "
     "onde segurar e quem acompanha"),
    ("hs_restricao_oral", "HS: restrição oral/olfativa",
     "antecipar os cheiros e sabores próprios do cenário (ex.: fumaça, lama, produtos de limpeza, comida diferente) "
     "e incluir uma estratégia de conforto (objeto ou alimento conhecido, afastar-se do cheiro com o adulto)"),
    ("hs_reforco_seguranca", "HS: reforço de segurança",
     "incluir frase de orientação explícita e literal sobre o comportamento seguro ou esperado no cenário (ex.: "
     "não se aproximar do perigo, não tocar no que é perigoso; numa consulta, ficar sentado) e ficar perto do adulto"),
    ("hs_quadro_autorregulacao", "HS: quadro de autorregulação",
     "incluir um quadro com estratégia de calma (respirar, objeto de conforto, fone, lugar seguro)"),
]
NAO_APLICAR = "não se aplica"
SEM_COMPORTAMENTO = "nenhum registrado"

COLUNAS_TEXTO = (["ID", "Idade (meses)", "Sexo"]
                 + [NOME_TEXTO[c] for c in COLS_DIALOGO + COLS_FUNCOES]
                 + ["Ambiente", "Parceiro comunicacional", "Suporte necessário",
                    "Usa oralidade"] + [NOME_TEXTO[c] for c in COLS_MEIOS]
                 + ["Meios de comunicação com oralidade",
                    "Níveis de contextualização da linguagem", "Descrição do comportamento"]
                 + [NOME_TEXTO[c] for c in COLS_PROC_ORD + COLS_SINTESE]
                 + [NOME_QUAD[c] for c in COLS_QUAD] + [NOME_MOD[c] for c in COLS_MOD]
                 + ["PROC: pontuação expressiva", "PROC: pontuação compreensão", "PROC: pontuação cognitivo",
                    "PROC: pontuação total", "Nível da Matriz pela regra PROC",
                    "Nível da Matriz", "Nome do nível da Matriz", "Alvo binário", "Canal de comunicação",
                    "HS: representação visual", "HS: texto", "HS: ações por instrução", "HS: número de quadros",
                    "HS: mediação do adulto"]
                 + [h for _c, h, _t in HS_RESTRICOES]
                 + ["Fold", "Partição", "Subconjunto binário", "Versão da base", "Status da revisão clínica"])


def linha_texto(o):
    """Decodifica uma linha numérica (saída de `linha`) para texto."""
    t = {"ID": o["id"], "Idade (meses)": o["idade_meses"], "Sexo": "feminino" if o["sexo_f"] else "masculino"}
    for c in COLS_DIALOGO + COLS_FUNCOES + COLS_MEIOS + COLS_PROC_ORD + COLS_SINTESE:
        t[NOME_TEXTO[c]] = ITEM[c][2][o[c]]
    t["Ambiente"] = v1.AMBIENTES[[o[c] for c in COLS_AMB].index(1)]
    t["Parceiro comunicacional"] = v1.PARCEIROS[[o[c] for c in COLS_PAR].index(1)]
    t["Suporte necessário"] = v1.SUPORTES[o["suporte_necessario"]]
    t["Usa oralidade"] = SIM_NAO[o["usa_oralidade"]]
    t["Meios de comunicação com oralidade"] = MEIO_COM_ORAL[o["meio_com_oralidade"]]
    t["Níveis de contextualização da linguagem"] = CONTEXTUALIZACAO[o["contextualizacao_linguagem"]]
    comps = [v1.COMPORTAMENTOS[i][0] for i, c in enumerate(COLS_COMP) if o[c]]
    t["Descrição do comportamento"] = " | ".join(comps) if comps else SEM_COMPORTAMENTO
    for c in COLS_QUAD:
        t[NOME_QUAD[c]] = CLASSE_QUADRANTE[o[c]]
    for c in COLS_MOD:
        t[NOME_MOD[c]] = CLASSE_REAT[o[c]]
    t["PROC: pontuação expressiva"] = o["proc_expressiva"]
    t["PROC: pontuação compreensão"] = o["proc_compreensao"]
    t["PROC: pontuação cognitivo"] = o["proc_cognitivo"]
    t["PROC: pontuação total"] = o["proc_total"]
    t["Nível da Matriz pela regra PROC"] = ROMANO[o["nivel_matriz_regra"]]
    t["Nível da Matriz"] = ROMANO[o["nivel_matriz"]]
    t["Nome do nível da Matriz"] = v1.NIVEIS[o["nivel_matriz"]]
    t["Alvo binário"] = ALVO_BINARIO[o["alvo_binario"]]
    t["Canal de comunicação"] = CANAL[o["canal_comunicacao"]]
    t["HS: representação visual"] = HS_REPRESENTACAO[o["hs_representacao_visual"]]
    t["HS: texto"] = HS_TEXTO[o["hs_texto"]]
    n = o["hs_acoes_por_instrucao"]
    t["HS: ações por instrução"] = f"{n} ação por instrução" if n == 1 else f"até {n} ações por instrução"
    t["HS: número de quadros"] = f"{o['hs_numero_quadros']} quadros"
    t["HS: mediação do adulto"] = HS_MEDIACAO[o["hs_mediacao_adulto"]]
    for c, h, txt in HS_RESTRICOES:
        t[h] = txt if o[c] else NAO_APLICAR
    t["Fold"] = o["fold"]
    t["Partição"] = "teste" if o["particao"] else "treino"
    t["Subconjunto binário"] = SIM_NAO[o["subconjunto_binario"]]
    t["Versão da base"] = VERSAO
    t["Status da revisão clínica"] = "pendente"
    return t


def _col_letra(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def escrever_xlsx(caminho, colunas, linhas, nome_aba):
    """Escreve um .xlsx mínimo (Office Open XML) só com a biblioteca padrão.
    Cabeçalho em negrito, 1ª linha e 1ª coluna congeladas, filtro, larguras ajustadas.
    Datas fixas no zip para que o arquivo seja idêntico byte a byte a cada execução."""
    import zipfile
    from xml.sax.saxutils import escape, quoteattr
    compart, idx = [], {}

    def sid(txt):
        if txt not in idx:
            idx[txt] = len(compart)
            compart.append(txt)
        return idx[txt]

    larg = [min(60, max(10, len(c) + 2)) for c in colunas]
    ultima = _col_letra(len(colunas) - 1)
    rows = ['<row r="1" ht="45" customHeight="1">' + "".join(
        f'<c r="{_col_letra(j)}1" t="s" s="1"><v>{sid(c)}</v></c>' for j, c in enumerate(colunas)) + "</row>"]
    for i, ln in enumerate(linhas, start=2):
        cel = []
        for j, c in enumerate(colunas):
            v = ln[c]
            ref = f"{_col_letra(j)}{i}"
            if isinstance(v, int) and not isinstance(v, bool):
                cel.append(f'<c r="{ref}"><v>{v}</v></c>')
            else:
                v = str(v)
                larg[j] = min(60, max(larg[j], len(v) + 2))
                cel.append(f'<c r="{ref}" t="s"><v>{sid(v)}</v></c>')
        rows.append(f'<row r="{i}">' + "".join(cel) + "</row>")
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    nsr = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    cols = "".join(f'<col min="{j + 1}" max="{j + 1}" width="{w}" customWidth="1"/>' for j, w in enumerate(larg))
    sheet = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet {ns} {nsr}>'
             f'<dimension ref="A1:{ultima}{len(linhas) + 1}"/>'
             '<sheetViews><sheetView workbookViewId="0">'
             '<pane xSplit="1" ySplit="1" topLeftCell="B2" activePane="bottomRight" state="frozen"/>'
             '<selection pane="bottomRight" activeCell="B2" sqref="B2"/></sheetView></sheetViews>'
             f'<sheetFormatPr defaultRowHeight="15"/><cols>{cols}</cols>'
             f'<sheetData>{"".join(rows)}</sheetData>'
             f'<autoFilter ref="A1:{ultima}{len(linhas) + 1}"/></worksheet>')
    sst = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<sst {ns} count="{len(compart)}" '
           f'uniqueCount="{len(compart)}">' + "".join(f'<si><t xml:space="preserve">{escape(t)}</t></si>' for t in compart)
           + "</sst>")
    styles = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<styleSheet {ns}>'
              '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
              '<font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
              '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
              '<fill><patternFill patternType="solid"><fgColor rgb="FFDDEBF7"/><bgColor indexed="64"/></patternFill></fill></fills>'
              '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
              '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
              '<cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
              '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1">'
              '<alignment wrapText="1" vertical="center"/></xf></cellXfs>'
              '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')
    workbook = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook {ns} {nsr}>'
                f'<sheets><sheet name={quoteattr(nome_aba[:31])} sheetId="1" r:id="rId1"/></sheets>'
                '<definedNames><definedName name="_xlnm._FilterDatabase" localSheetId="0" hidden="1">'
                f"{escape(chr(39) + nome_aba[:31] + chr(39))}!$A$1:${ultima}${len(linhas) + 1}"
                '</definedName></definedNames></workbook>')
    rels_pkg = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
                '</Relationships>')
    rels_wb = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
               '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
               '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
               '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
               '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>'
               '</Relationships>')
    ctypes = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
              '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/>'
              '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
              '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
              '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
              '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
              '</Types>')
    partes = [("[Content_Types].xml", ctypes), ("_rels/.rels", rels_pkg), ("xl/workbook.xml", workbook),
              ("xl/_rels/workbook.xml.rels", rels_wb), ("xl/styles.xml", styles),
              ("xl/sharedStrings.xml", sst), ("xl/worksheets/sheet1.xml", sheet)]
    with zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as z:
        for nome, conteudo in partes:
            zi = zipfile.ZipInfo(nome, date_time=(2026, 11, 28, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, conteudo.encode("utf-8"))


def main():
    os.makedirs(SAIDA, exist_ok=True)
    regs, rej = gerar()
    linhas = [linha(r) for r in sorted(regs, key=lambda x: x["id"])]
    with open(os.path.join(SAIDA, "marsoch_v2.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS, delimiter=",")
        w.writeheader()
        w.writerows(linhas)
    # versão textual: planilha Excel já separada em colunas (leitura humana / revisão clínica)
    escrever_xlsx(os.path.join(SAIDA, "marsoch_v2_texto.xlsx"), COLUNAS_TEXTO,
                  [linha_texto(o) for o in linhas], "MARSOCH v2 (texto)")
    est = estatisticas(linhas, rej)
    import codebook_v2
    codebook_v2.escrever(os.path.join(SAIDA, "codebook.md"), sys.modules[__name__], est)
    print(json.dumps({k: v for k, v in est.items() if k in ("n", "por_nivel", "binario", "rejeitados",
                                                              "concordancia_regra", "dentro_1")},
                     ensure_ascii=False, indent=1))


def estatisticas(linhas, rej):
    est = {"n": len(linhas)}
    est["por_nivel"] = dict(sorted(Counter(l["nivel_matriz"] for l in linhas).items()))
    sub = [l for l in linhas if l["subconjunto_binario"] == 1]
    est["binario"] = {"subconjunto": len(sub), "classe_0": sum(l["alvo_binario"] == 0 for l in sub),
                      "classe_1": sum(l["alvo_binario"] == 1 for l in sub),
                      "base_inteira_0": sum(l["alvo_binario"] == 0 for l in linhas),
                      "base_inteira_1": sum(l["alvo_binario"] == 1 for l in linhas)}
    est["rejeitados"] = dict(sorted(rej.items()))
    est["concordancia_regra"] = round(sum(l["nivel_matriz"] == l["nivel_matriz_regra"] for l in linhas) / len(linhas), 4)
    est["dentro_1"] = round(sum(abs(l["nivel_matriz"] - l["nivel_matriz_regra"]) <= 1 for l in linhas) / len(linhas), 4)
    est["sexo_f"] = sum(l["sexo_f"] for l in linhas)
    est["folds"] = dict(sorted(Counter(l["fold"] for l in linhas).items()))
    est["teste"] = sum(l["particao"] for l in linhas)
    dist = {}
    for c in COLUNAS:
        if c == "id":
            continue
        dist[c] = dict(sorted(Counter(l[c] for l in linhas).items()))
    est["dist"] = dist
    por_nv = defaultdict(lambda: defaultdict(Counter))
    for l in linhas:
        for c in COLUNAS:
            if c != "id":
                por_nv[c][l["nivel_matriz"]][l[c]] += 1
    est["por_nivel_col"] = por_nv
    idades = defaultdict(list)
    proc = defaultdict(list)
    for l in linhas:
        idades[l["nivel_matriz"]].append(l["idade_meses"])
        proc[l["nivel_matriz"]].append(l["proc_total"])
    est["idade"] = {n: (min(v), round(sum(v) / len(v), 1), max(v)) for n, v in sorted(idades.items())}
    est["proc"] = {n: (min(v), round(sum(v) / len(v), 1), max(v)) for n, v in sorted(proc.items())}
    est["algum_sensorial_atipico"] = round(sum(any(l[c] > 0 for c in COLS_QUAD) for l in linhas) / len(linhas), 4)
    est["n_colunas"] = len(COLUNAS)
    est["n_entradas"] = len(ENTRADAS_NIVEL)
    return est


if __name__ == "__main__":
    main()
