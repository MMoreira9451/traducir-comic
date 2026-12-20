"""Calcula áreas de rotulación para PDF a partir de los colores de la fuente."""
from collections import deque
from math import ceil
from PIL import Image


def libre(filas, izquierda, arriba, derecha, abajo):
    """Mayor rectángulo que queda dentro del fondo plano y la caja solicitada."""
    anchos = derecha - izquierda
    alturas = [0] * (anchos + 1)
    mejor, resultado = 0, None
    for y in range(arriba, abajo):
        pila = []
        for x in range(anchos + 1):
            if x < anchos:
                alturas[x] = 0 if filas[y][x + izquierda] else alturas[x]+1
            inicio = x
            while pila and pila[-1][1] > alturas[x]:
                inicio, alto = pila.pop()
                valor = (x - inicio) * alto
                if valor > mejor:
                    mejor = valor
                    resultado = (inicio+izquierda, y+1-alto, x+izquierda, y+1)
            if not pila or pila[-1][1] < alturas[x]:
                pila.append((inicio, alturas[x]))
    return resultado


def medir(pagina, rotulo, indice):
    """Sugiere rectángulos de cobertura sin alterar la imagen fuente."""
    w, h = pagina["size"]
    x0, y0, x1, y1 = rotulo["caja"]
    a, b = int(x0*w/100), int(y0*h/100)
    r, s = ceil(x1*w/100), ceil(y1*h/100)
    pad = max(3, round(min(w, h)*.035))
    left, top = max(0, a-pad), max(0, b-pad)
    right, bottom = min(w, r+pad), min(h, s+pad)
    width, height = right-left, bottom-top
    if width * height > 4000000:
        raise ValueError("Acota la caja o indica las zonas a cubrir manualmente.")
    fondo = tuple(bytes.fromhex(rotulo["fondo"][1:]))
    if fondo == (255, 255, 255):
        def diferente(pixel):
            return min(pixel[:3]) < 239
    else:
        def diferente(pixel):
            return any(abs(u-v)>16 for u, v in zip(pixel, fondo))
    filas = []
    for archivo, offset, largo in pagina["pieces"]:
        ini, fin = max(top, offset), min(bottom, offset+largo)
        if fin <= ini:
            continue
        with Image.open(archivo) as foto:
            if foto.mode not in ("RGB", "RGBA", "L", "P"):
                raise ValueError("Para esta imagen especifica cubrir manualmente.")
            valores = foto.load()
            paleta = foto.getpalette() if foto.mode == "P" else None
            if foto.mode in ("P", "L"):
                tabla = [diferente(paleta[i:i+3]) if paleta else diferente((i//3,)*3)
                         for i in range(0, len(paleta) if paleta else 768, 3)]
                for y in range(ini-offset, fin-offset):
                    filas.append(bytearray(tabla[valores[x,y]] for x in range(left, right)))
            else:
                for y in range(ini-offset, fin-offset):
                    filas.append(bytearray(diferente(valores[x,y]) for x in range(left, right)))
    a, b, r, s = a-left, b-top, r-left, s-top
    def porcentajes(x, y, u, v):
        return [(x+left)*100/w, (y+top)*100/h, (u+left)*100/w, (v+top)*100/h]
    areas = []
    for j, fila in enumerate(filas):
        i = fila.find(b'\x01')
        while i != -1:
            # Solo se cubren componentes rodeados de fondo plano.
            cola = deque([(i, j)])
            fila[i] = 2
            x0 = x1 = i
            y0 = y1 = j
            while cola:
                x, y = cola.popleft()
                x0, x1 = min(x0,x), max(x1,x)
                y0, y1 = min(y0,y), max(y1,y)
                for u, v in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)):
                    if 0 <= u < width and 0 <= v < height and filas[v][u] == 1:
                        filas[v][u] = 2
                        cola.append((u,v))
            if (x0 > 0 and y0 > 0 and x1 < width-1 and y1 < height-1
                    and 2*a <= x0+x1 <= 2*r and 2*b <= y0+y1 <= 2*s
                    and x1-x0 < w*.45 and y1-y0 < h*.32):
                areas.append((x0,y0,x1+1,y1+1))
            i = fila.find(b'\x01', i+1)
    if not areas:
        raise ValueError("No se detectaron letras aisladas. Ajusta caja y fondo o usa cubrir.")
    for x0,y0,x1,y1 in areas:
        for y in range(y0,y1):
            filas[y][x0:x1] = bytes(x1-x0)
    rect = libre(filas,a,b,r,s)
    if not rect:
        raise ValueError("No hay espacio libre para el texto.")
    u,v,x,y = rect
    if (x-u)*(y-v) < .65*(r-a)*(s-b):
        print(f"Revisar forma del globo · página {indice} · {rotulo['texto'][:36]}")
    margen = max(1.5, min(w,h)*.003)
    return [porcentajes(max(-left, x0-margen), max(-top, y0-margen),
                        min(w-left, x1+margen), min(h-top, y1+margen))
            for x0,y0,x1,y1 in areas], porcentajes(*rect)
