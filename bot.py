import pyautogui
import time

# POSIÇÕES
POS_VISAO_GERAL = (183, 254)
POS_TREINO_ICONE = (1104, 684)
POS_COMECAR_TREINO = (1370, 821)

# IMAGENS
IMG_OCIOSO = "ocioso.png"
IMG_TREINANDO = "treinando.png"
IMG_ARIETE = "ariete.png"


def abrir_visao_geral():
    print("Abrindo visão geral da fila...")
    pyautogui.click(POS_VISAO_GERAL)
    time.sleep(2)


def detectar_ocioso():
    try:
        pos = pyautogui.locateOnScreen(IMG_OCIOSO, confidence=0.6)

        if pos:
            print("Personagem OCIOSO detectado")

            centro = pyautogui.center(pos)
            pyautogui.click(centro)

            time.sleep(1)
            return True

    except:
        pass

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

    # VERIFICA ARIETE NO FINAL DO LOOP
    verificar_ariete()

    time.sleep(5)