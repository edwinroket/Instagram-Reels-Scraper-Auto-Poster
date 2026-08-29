# -*- coding: utf-8 -*-
import os
from datetime import datetime

import pandas as pd

def guardar_reel(excel_file, perfil, media_id, url, caption, **kwargs):
    """
    Guarda un reel en el archivo Excel, si no esta registrado aun.
    Version compatible con parametros adicionales como likes.
    Fuerza el guardado fisico e inmediato en el disco usando ExcelWriter.
    """
    excel_file = os.fspath(excel_file)
    media_id = str(media_id)
    likes = kwargs.get("likes", 0)

    if os.path.exists(excel_file):
        df = pd.read_excel(excel_file, dtype={"media_id": str, "publicado": int}, engine="openpyxl")
        if "likes" not in df.columns:
            df["likes"] = 0
    else:
        df = pd.DataFrame(columns=["perfil", "media_id", "url", "caption", "likes", "publicado", "fecha_descarga"])

    if media_id in df["media_id"].values:
        return False

    nuevo = pd.DataFrame([{
        "perfil": perfil,
        "media_id": media_id,
        "url": url,
        "caption": caption,
        "likes": likes,
        "publicado": 0,
        "fecha_descarga": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }])
    df = pd.concat([df, nuevo], ignore_index=True)

    with pd.ExcelWriter(excel_file, engine="openpyxl", mode="w") as writer:
        df.to_excel(writer, index=False)

    print(f"[OK] Cambios guardados en: {excel_file}")
    return True


def leer_excel(excel_file):
    """Lee el Excel asegurando que media_id se lee como string."""
    excel_file = os.fspath(excel_file)
    if os.path.exists(excel_file):
        df = pd.read_excel(excel_file, dtype={"media_id": str, "publicado": int}, engine="openpyxl")
        if "likes" not in df.columns:
            df["likes"] = 0
        return df
    return pd.DataFrame(columns=["perfil", "media_id", "url", "caption", "likes", "publicado", "fecha_descarga"])


def marcar_publicado(excel_file, media_id, bloqueado=False):
    """Marca un reel como publicado en el Excel."""
    del bloqueado
    excel_file = os.fspath(excel_file)
    media_id = str(media_id)

    if not os.path.exists(excel_file):
        return

    df = leer_excel(excel_file)
    df.loc[df["media_id"] == media_id, "publicado"] = 1
    
    with pd.ExcelWriter(excel_file, engine="openpyxl", mode="w") as writer:
        df.to_excel(writer, index=False)


def obtener_reels_no_publicados(excel_file, ordenar_por_likes=True):
    """Obtiene reels no publicados, opcionalmente ordenados por likes."""
    df = leer_excel(excel_file)
    no_publicados = df[df["publicado"] == 0]
    
    if ordenar_por_likes and not no_publicados.empty:
        no_publicados = no_publicados.sort_values("likes", ascending=False)
    
    return no_publicados
