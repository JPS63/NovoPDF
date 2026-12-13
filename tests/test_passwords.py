# NovoPDF - aplicación sencilla para trabajar con documentos PDF
# Copyright (C) 2026 Jesús Punzón Suero
#
# Este programa es software libre: puede redistribuirlo y/o modificarlo bajo
# los términos de la Licencia Pública General Affero de GNU publicada por la
# Free Software Foundation, ya sea la versión 3 de la Licencia o (a su
# elección) cualquier versión posterior.
#
# Este programa se distribuye con la esperanza de que sea útil, pero SIN
# NINGUNA GARANTÍA; ni siquiera la garantía implícita de COMERCIABILIDAD o
# IDONEIDAD PARA UN PROPÓSITO PARTICULAR. Consulte la Licencia Pública
# General Affero de GNU (archivo LICENSE) para más detalles.
#
# Código fuente: https://github.com/JPS63/NovoPDF
# SPDX-License-Identifier: AGPL-3.0-or-later

"""1.7.1: al guardar se conservan las contraseñas originales (apertura y permisos),
se haya abierto el documento con cualquiera de las dos. Se ejecuta en una carpeta temporal."""
import os, sys, tempfile
import pymupdf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from novopdf.core.document import PdfDocument

U, O = "abrir1234", "permisos99"
PERM = pymupdf.PDF_PERM_PRINT | pymupdf.PDF_PERM_ACCESSIBILITY
METODOS = {"RC4-40": pymupdf.PDF_ENCRYPT_RC4_40, "RC4-128": pymupdf.PDF_ENCRYPT_RC4_128,
           "AES-128": pymupdf.PDF_ENCRYPT_AES_128, "AES-256": pymupdf.PDF_ENCRYPT_AES_256}
fallos = 0


def ok(cond, msg):
    global fallos
    fallos += not cond
    print("OK  " if cond else "FAIL", msg)


def estado(path):
    r = {}
    d = pymupdf.open(path)
    r["pide"] = bool(d.needs_pass)
    d.close()
    for nombre, pw in (("apertura", U), ("permisos", O)):
        d = pymupdf.open(path)
        r[nombre] = d.authenticate(pw) if r["pide"] or nombre == "permisos" else 0
        d.close()
    return r


os.chdir(tempfile.mkdtemp())
for mn, m in METODOS.items():
    for user in (U, ""):
        src = f"{mn}_{'ap' if user else 'sin'}.pdf"
        d = pymupdf.open()
        d.new_page().insert_text((72, 72), "Informe")
        d.save(src, encryption=m, owner_pw=O, user_pw=user, permissions=PERM)
        d.close()
        for con in ((O, U) if user else (O,)):
            doc = PdfDocument.open(src, con)
            doc.checkpoint()
            doc.doc[0].insert_text((72, 120), "Cambio")
            doc.modified = True
            doc.save("out.pdf")
            x = pymupdf.open("out.pdf")
            if x.needs_pass:
                x.authenticate(U)
            texto = "Cambio" in x[0].get_text()
            x.close()
            ok(estado("out.pdf") == estado(src) and texto,
               f"{mn} {'apertura+permisos' if user else 'solo permisos'}, abierto con "
               f"{'permisos' if con == O else 'apertura'}: {estado('out.pdf')}")
sys.exit(1 if fallos else 0)
