# Escalera en Gris Claro — Catálogo Comex ColorLife 2.0

Este repositorio contiene las propuestas visuales de cambio de color para las tres vistas de la escalera, pasando del tono ocre/crema original a **Gris Claro** del catálogo **Comex ColorLife 2.0**, junto con el formato editable (máscaras por peldaño, catálogo JSON y script de ajuste) por si se requiere aclarar, oscurecer o cambiar el subtono.

## Tono Principal Aplicado

- **Nombre y código Comex:** **Almeja `315-02`** (equivalente neutro directo: **Espátula `312-02`**)
- **Familia:** Grises (Taco de Color Comex ColorLife 2.0, tira `315` / `312`)
- **Referencia digital:** HEX `#BBC3C7` (RGB `187, 195, 199`) / Neutro puro `#C0BFC1` (RGB `192, 191, 193`)
- **Por qué funciona en este espacio:** Ofrece un contraste limpio frente a los muros blancos texturizados, armoniza con el zoclo gris oscuro en la base de la rampa y el mueble de TV gris, y evita que los peldaños se ensucien tan rápido como un blanco o gris extra pálido.

## Comparativa de Tonos Grises Claros (Catálogo Comex ColorLife 2.0)

| Clave | Nombre Comex | Código | HEX | RGB | Descripción / Subtono |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `platino` | **Platino** | `315-01` | `#DADEDE` | `218, 222, 222` | Gris extra claro frío (un paso más claro que `Almeja`) |
| `limosh` | **Limosh** | `312-01` | `#DDDCDC` | `221, 220, 220` | Gris extra claro neutro (humo muy suave) |
| `almeja` | **Almeja** *(Principal)* | `315-02` | `#BBC3C7` | `187, 195, 199` | Gris claro equilibrado con ligero subtono fresco |
| `espatula` | **Espátula** | `312-02` | `#C0BFC1` | `192, 191, 193` | Gris claro neutro puro (sin subtono azul ni beige) |
| `sombras` | **Sombras** | `313-02` | `#BFC3C5` | `191, 195, 197` | Gris claro perla / nube |
| `alpacci` | **Alpacci** | `K5-06` | `#D2CDC6` | `210, 205, 198` | Gris claro cálido (*greige*), integra el tono beige del piso |
| `alambre` | **Alambre** | `315-03` | `#9BA5AA` | `155, 165, 170` | Gris claro-medio (un paso más intenso; disimula mejor pisadas) |
| `clavo` | **Clavo** | `314-03` | `#9EA4A8` | `158, 164, 168` | Gris claro-medio neutro tipo cemento pulido claro |
| `cemento` | **Cemento / Relámpago** | `313-04` | `#878D92` | `135, 141, 146` | Gris medio arquitectónico de mayor contraste |

## Estructura del Formato Editable

- `imagenes/originales/`: Las 3 fotografías originales (`vista1_original.jpg`, `vista2_original.jpg`, `vista3_original.jpg`).
- `imagenes/mascaras/`: Máscaras en escala de grises de alta precisión (`vista1_mascara_escalones.png`, `vista2_mascara_escalones.png`, `vista3_mascara_escalones.png`) que aíslan únicamente las huellas y peraltes de la escalera respetando paredes, cuadros y piso.
- `imagenes/editadas/`: Vistas renderizadas en:
  - **Almeja `315-02`** (`vista*_gris_claro_almeja_315-02.jpg`) — *tono gris claro principal*
  - **Platino `315-01`** (`vista*_platino_315-01.jpg`) — *variante más clara*
  - **Alambre `315-03`** (`vista*_alambre_315-03.jpg`) — *variante un tono más intensa*
- `catalogo_comex_grises.json`: Archivo de configuración con los nombres, códigos oficiales de Comex y valores HEX/RGB.
- `ajustar_tono_escaleras.py`: Script para regenerar las 3 vistas al instante con cualquier otro tono del catálogo o ajuste de brillo.

## Cómo Ajustar el Tono

Para ver todos los tonos Comex disponibles:

```bash
python3 ajustar_tono_escaleras.py --listar
```

Para cambiar las 3 imágenes a otro tono del catálogo Comex (por ejemplo, `espatula`, `platino`, `alpacci`, `alambre` o `cemento`):

```bash
python3 ajustar_tono_escaleras.py --tono espatula
```

Para aclarar u oscurecer ligeramente un tono existente (por ejemplo `+8` para aclarar o `-8` para oscurecer):

```bash
python3 ajustar_tono_escaleras.py --tono almeja --brillo 8
```

Para probar cualquier otro código HEX personalizado:

```bash
python3 ajustar_tono_escaleras.py --hex "#C5C8CC" --nombre-salida "mi_gris"
```
