import pyautogui
import pytesseract
import cv2
import numpy as np
import time
import re

# FAILSAFE
pyautogui.FAILSAFE = True

# CAMINHO TESSERACT
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# POSIÇÕES
POS_VISAO_GERAL = (183,254)
POS_TREINO_ICONE = (1104,684)
POS_COMECAR_TREINO = (1370,821)

POS_COLETAR_CENTRO = (882,660)
POS_CONFIRMAR_COLETA = (950,534)

# REGIÃO DO TREINAMENTO
REGIAO_TREINAMENTO = (155,312,366,329)

# TIMER
MARGEM_TIMER = 30


def abrir_visao_geral():
    pyautogui.click(POS_VISAO_GERAL)
    time.sleep(2)


def capturar_regiao():

    screenshot = pyautogui.screenshot(region=REGIAO_TREINAMENTO)
    img = np.array(screenshot)

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.threshold(gray,150,255,cv2.THRESH_BINARY)[1]

    return gray


def ler_ocr():

    img = capturar_regiao()

    dados = pytesseract.image_to_data(
        img,
        output_type=pytesseract.Output.DICT,
        config="--psm 6"
    )

    return dados


def clicar_texto(dados, i):

    x = dados["left"][i]
    y = dados["top"][i]
    w = dados["width"][i]
    h = dados["height"][i]

    click_x = REGIAO_TREINAMENTO[0] + x + w//2
    click_y = REGIAO_TREINAMENTO[1] + y + h//2

    pyautogui.click(click_x, click_y)


def coletar_concluidos():

    coletou = False

    while True:

        dados = ler_ocr()
        encontrou = False

        for i, texto in enumerate(dados["text"]):

            if "conclu" in texto.lower():

                print("Coletando treino concluído")

                clicar_texto(dados, i)

                time.sleep(1)

                pyautogui.click(POS_COLETAR_CENTRO)

                time.sleep(1)

                pyautogui.click(POS_CONFIRMAR_COLETA)

                time.sleep(2)

                encontrou = True
                coletou = True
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

            if texto.strip().lower() == "ocioso":

                print("Treinando fila ociosa")

                clicar_texto(dados, i)

                time.sleep(1)

                pyautogui.click(POS_TREINO_ICONE)

                time.sleep(1)

                pyautogui.click(POS_COMECAR_TREINO)

                time.sleep(2)

                encontrou = True
                treinou = True
                break

        if not encontrou:
            break

        abrir_visao_geral()

    return treinou


def ler_timers():

    dados = ler_ocr()

    timers = []

    for texto in dados["text"]:

        texto = texto.strip()

        if re.match(r"\d{2}:\d{2}:\d{2}", texto):

            h,m,s = map(int,texto.split(":"))

            segundos = h*3600 + m*60 + s

            timers.append(segundos)

    return timers


print("BOT V3 INICIANDO EM 3 SEGUNDOS")
time.sleep(3)


while True:

    print("\n==============================")
    print("NOVO CICLO")
    print("==============================")

    abrir_visao_geral()

    # 1 PRIORIDADE — COLETAR CONCLUÍDOS
    if coletar_concluidos():
        print("Concluídos coletados, reiniciando loop")
        continue


    # 2 PRIORIDADE — TREINAR OCIOSOS
    if treinar_ociosos():
        print("Treinos iniciados, reiniciando loop")
        continue


    # 3 PRIORIDADE — TIMERS
    timers = ler_timers()

    if timers:

        menor = min(timers)

        espera = menor + MARGEM_TIMER

        print(f"Menor timer detectado: {menor}s")
        print(f"Aguardando {round(espera/60,2)} minutos")

        time.sleep(espera)

    else:

        print("Nenhum timer detectado, aguardando 30s")

        time.sleep(30)