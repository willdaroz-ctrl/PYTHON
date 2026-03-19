import pyautogui
import pytesseract
import cv2
import numpy as np
import time
import re

pyautogui.FAILSAFE = True

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

POS_VISAO_GERAL = (183,254)
POS_TREINO_ICONE = (1104,684)
POS_COMECAR_TREINO = (1370,821)

POS_COLETAR_CENTRO = (882,660)
POS_CONFIRMAR_COLETA = (950,534)

REGIAO_TREINAMENTO = (155,312,366,329)

MARGEM_TIMER = 30


# ================= CORE =================

def abrir_visao_geral():
    pyautogui.click(POS_VISAO_GERAL)
    time.sleep(1.5)


def capturar():
    img = pyautogui.screenshot(region=REGIAO_TREINAMENTO)
    img = np.array(img)

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)[1]

    return gray


def ler_ocr():

    img = capturar()

    dados = pytesseract.image_to_data(
        img,
        output_type=pytesseract.Output.DICT,
        config="--psm 6"
    )

    # limpeza de texto
    dados["text"] = [t.strip().lower() for t in dados["text"]]

    return dados


def clicar(dados, i):

    x = dados["left"][i]
    y = dados["top"][i]
    w = dados["width"][i]
    h = dados["height"][i]

    px = REGIAO_TREINAMENTO[0] + x + w//2
    py = REGIAO_TREINAMENTO[1] + y + h//2

    pyautogui.click(px, py)


# ================= AÇÕES =================

def coletar_concluidos():

    coletou = False

    while True:

        dados = ler_ocr()
        encontrou = False

        for i, texto in enumerate(dados["text"]):

            if "conclu" in texto:

                print("✔ Coletando concluído")

                clicar(dados, i)
                time.sleep(0.8)

                pyautogui.click(POS_COLETAR_CENTRO)
                time.sleep(0.8)

                pyautogui.click(POS_CONFIRMAR_COLETA)
                time.sleep(1.5)

                coletou = True
                encontrou = True
                break

        if not encontrou:
            break

        abrir_visao_geral()

    return coletou


def treinar_ociosos():

    treinou = False

    while True:

        dados = ler_ocr()
        encontrou = False

        for i, texto in enumerate(dados["text"]):

            if texto == "ocioso":

                print("✔ Treinando ocioso")

                clicar(dados, i)
                time.sleep(0.8)

                pyautogui.click(POS_TREINO_ICONE)
                time.sleep(0.8)

                pyautogui.click(POS_COMECAR_TREINO)
                time.sleep(1.5)

                treinou = True
                encontrou = True
                break

        if not encontrou:
            break

        abrir_visao_geral()

    return treinou


def obter_timers():

    dados = ler_ocr()
    timers = []

    for texto in dados["text"]:

        if re.match(r"\d{2}:\d{2}:\d{2}", texto):

            try:
                h, m, s = map(int, texto.split(":"))
                total = h*3600 + m*60 + s
                timers.append(total)
            except:
                pass

    return timers


# ================= LOOP =================

print("BOT V4 INICIANDO...")
time.sleep(3)

while True:

    print("\n===== NOVO CICLO =====")

    abrir_visao_geral()

    # 1 PRIORIDADE
    if coletar_concluidos():
        print("↻ Reiniciando (coletou)")
        continue

    # 2 PRIORIDADE
    if treinar_ociosos():
        print("↻ Reiniciando (treinou)")
        continue

    # 3 TIMERS
    timers = obter_timers()

    if timers:

        menor = min(timers)
        espera = menor + MARGEM_TIMER

        print(f"⏱ Menor timer: {menor}s")
        print(f"💤 Dormindo: {round(espera/60,2)} min")

        time.sleep(espera)

    else:

        print("⚠ Nenhum timer detectado")
        time.sleep(20)