import pyautogui
import time
import pytesseract
import cv2
import numpy as np

# CAMINHO DO TESSERACT
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# POSIÇÕES
POS_VISAO_GERAL = (183, 254)
POS_TREINO_ICONE = (1104, 684)
POS_COMECAR_TREINO = (1370, 821)

# NOVA REGIÃO DO TREINAMENTO
REGIAO_TREINAMENTO = (155, 312, 366, 329)

# IMAGENS
IMG_TREINANDO = "treinando.png"
IMG_ARIETE = "ariete.png"


def abrir_visao_geral():
    print("Abrindo visão geral da fila...")
    pyautogui.click(POS_VISAO_GERAL)
    time.sleep(2)


def detectar_ocioso():

    try:

        screenshot = pyautogui.screenshot(region=REGIAO_TREINAMENTO)
        img = np.array(screenshot)

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        dados = pytesseract.image_to_data(
            gray, output_type=pytesseract.Output.DICT
        )

        for i, texto in enumerate(dados["text"]):

            if texto.strip().lower() == "ocioso":

                x = dados["left"][i]
                y = dados["top"][i]
                w = dados["width"][i]
                h = dados["height"][i]

                click_x = REGIAO_TREINAMENTO[0] + x + w // 2
                click_y = REGIAO_TREINAMENTO[1] + y + h // 2

                print("Personagem OCIOSO detectado")

                pyautogui.click(click_x, click_y)

                time.sleep(1)

                return True

    except Exception as e:
        print("Erro OCR:", e)

    return False


def esta_treinando():

    try:
        pos = pyautogui.locateOnScreen(IMG_TREINANDO, confidence=0.6)

        if pos:
            print("Personagem TREINANDO detectado")
            return True

    except:
        pass

    return False


def iniciar_treino():

    print("Iniciando treino...")

    pyautogui.click(POS_TREINO_ICONE)
    time.sleep(1)

    pyautogui.click(POS_COMECAR_TREINO)
    time.sleep(2)


def verificar_ariete():

    try:

        pos = pyautogui.locateOnScreen(IMG_ARIETE, confidence=0.6)

        if pos:

            print("⚠️ ARIETE DETECTADO — aguardando 15s")
            time.sleep(15)
            return True

    except:
        pass

    return False


print("BOT INICIADO EM 3s")
time.sleep(3)

while True:

    abrir_visao_geral()

    if detectar_ocioso():

        iniciar_treino()

    elif esta_treinando():

        print("Já está treinando")

    else:

        print("Status não detectado")

    verificar_ariete()

    time.sleep(5)