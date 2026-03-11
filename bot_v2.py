import pyautogui
import pytesseract
import cv2
import numpy as np
import time
import re

# CAMINHO DO TESSERACT
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# POSIÇÕES
POS_VISAO_GERAL = (183,254)
POS_TREINO_ICONE = (1104,684)
POS_COMECAR_TREINO = (1370,821)

POS_COLETAR_CENTRO = (882,660)
POS_CONFIRMAR_COLETA = (943,522)

# REGIÃO DO TREINAMENTO
REGIAO_TREINAMENTO = (155,312,366,329)

# MARGEM DE SEGURANÇA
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


def extrair_dados():
    img = capturar_regiao()

    dados = pytesseract.image_to_data(
        img,
        output_type=pytesseract.Output.DICT
    )

    return dados


def clicar_texto(dados, indice):

    x = dados["left"][indice]
    y = dados["top"][indice]
    w = dados["width"][indice]
    h = dados["height"][indice]

    click_x = REGIAO_TREINAMENTO[0] + x + w//2
    click_y = REGIAO_TREINAMENTO[1] + y + h//2

    pyautogui.click(click_x,click_y)


def finalizar_concluidos():

    dados = extrair_dados()

    encontrou = False

    for i,texto in enumerate(dados["text"]):

        if "conclu" in texto.lower():

            print("Treino concluído detectado")

            clicar_texto(dados,i)

            time.sleep(1)

            pyautogui.click(POS_COLETAR_CENTRO)

            time.sleep(1)

            pyautogui.click(POS_CONFIRMAR_COLETA)

            time.sleep(2)

            encontrou = True

    return encontrou


def iniciar_treino_ocioso():

    dados = extrair_dados()

    for i,texto in enumerate(dados["text"]):

        if texto.strip().lower() == "ocioso":

            print("Treino ocioso detectado")

            clicar_texto(dados,i)

            time.sleep(1)

            pyautogui.click(POS_TREINO_ICONE)

            time.sleep(1)

            pyautogui.click(POS_COMECAR_TREINO)

            time.sleep(2)

            return True

    return False


def obter_timers():

    dados = extrair_dados()

    timers = []

    for texto in dados["text"]:

        texto = texto.strip()

        if re.match(r"\d{2}:\d{2}:\d{2}",texto):

            h,m,s = map(int,texto.split(":"))

            segundos = h*3600 + m*60 + s

            timers.append(segundos)

    return timers


print("BOT V2.5 INICIANDO EM 3 SEGUNDOS")
time.sleep(3)


while True:

    print("\n------ NOVO LOOP ------")

    abrir_visao_geral()

    # 1 FINALIZAR CONCLUÍDOS
    concluidos = finalizar_concluidos()

    if concluidos:
        print("Finalizou concluídos, reiniciando loop")
        continue


    # 2 INICIAR TREINO OCIOSO
    ocioso = iniciar_treino_ocioso()

    if ocioso:
        print("Treino iniciado, reiniciando loop")
        continue


    # 3 VERIFICAR TIMERS
    timers = obter_timers()

    if timers:

        menor = min(timers)

        espera = menor + MARGEM_TIMER

        minutos = espera/60

        print(f"Menor timer: {menor}s")
        print(f"Aguardando {round(minutos,2)} minutos")

        time.sleep(espera)

    else:

        print("Nenhum timer detectado")
        print("Esperando 30s")

        time.sleep(30)