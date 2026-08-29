from instagrapi import Client
from src import config

def challenge_code_handler(username, choice):
    """
    Se ejecuta de forma automatica si Instagram intercepta el login
    y solicita un codigo de verificacion (SMS o Correo).
    """
    print(f"\n[DESAFIO DETECTADO] Instagram solicita verificacion para: {username}")
    print(f"[INFO] Metodo de envio seleccionado por Instagram: {choice}")
    
    # Captura el codigo directamente en la terminal de comandos
    codigo = input("Por favor, ingresa el codigo de verificacion de 6 digitos: ").strip()
    return codigo

def generar_archivo_sesion():
    cl = Client()
    
    cl.challenge_code_handler = challenge_code_handler

    if config.SESSION_FILE.exists():
        try:
            config.SESSION_FILE.unlink()
            print("[INFO] Archivo session.json antiguo eliminado para generar uno limpio.")
        except Exception as e:
            print(f"[WARN] No se pudo eliminar el archivo existente: {e}")

    print(f"[INFO] Intentando iniciar sesion en Meta para el usuario: {config.USERNAME}")
    print("[INFO] Esperando respuesta de la API... No cierres la terminal.")
    
    try:
        cl.login(config.USERNAME, config.PASSWORD)
        cl.dump_settings(str(config.SESSION_FILE))
        
        print("\n" + "="*65)
        print(f"[OK] ¡SESION GENERADA CON EXITO (MODO INDEPENDIENTE)!")
        print(f"[OK] Archivo guardado fisicamente en: {config.SESSION_FILE}")
        print("[INFO] Ya puedes iniciar tu bot. El entorno detectara las cookies.")
        print("="*65 + "\n")
        
    except Exception as e:
        print(f"\n[ERROR CRITICO] No se pudo generar la sesion: {e}")
        print("[INFO] Si Instagram bloquea el login, valida el aviso de seguridad y reintenta.")

if __name__ == "__main__":
    generar_archivo_sesion()
