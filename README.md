# Calculadora de costos agrícolas y evaluación paramétrica de solicitudes

Herramienta web que sistematiza los paquetes tecnológicos de FIRA/AGROCOSTOS (ciclos P.V. 2026 y O.I. 2026/2027) para calcular costos, estructura de crédito, sensibilidad y emitir un dictamen preliminar de viabilidad de una solicitud de crédito agrícola.

- **Demo:** _(añadir URL pública del despliegue)_
- **Slides:** _(añadir URL)_
- **Vídeo:** _(añadir URL)_
- **Usuario/contraseña de prueba:** no aplica, la aplicación no tiene login.

## 1. Descripción general
El formato original de FIRA es un PDF por cultivo, estado y tecnología. El proyecto convierte esos PDF en datos estructurados y los expone en una calculadora interactiva:

1. **Identificación del cultivo:** datos generales, rendimiento y precio (mín./prob./máx.), fechas.
2. **Estructura de crédito:** indicadores, estructura de inversión (valor del proyecto, aportación del productor, crédito en monto y %), ministraciones, intereses y resumen de costos.
3. **Sensibilidad:** matriz 7×7 de utilidad variando rendimiento y precio.
4. **Paquete tecnológico:** memoria de cálculo por concepto (cantidad, unidad, veces, precio, mes).
5. **Evaluación de solicitud:** el solicitante captura estado, cultivo, tecnología, rendimiento, precio, costo y tolerancia; la herramienta emite el dictamen **VIABLE / NO VIABLE** con observaciones.
6. **Reporte:** descarga en PDF desde Evaluación de solicitud.

Actualmente incluye **94 paquetes** de más de 30 cultivos.

### Reglas del dictamen
- **Viable:** con la información del solicitante hay utilidad, el rendimiento y el precio están entre el mínimo y el máximo del cultivo y el costo no está por debajo del mínimo. Un costo mayor al máximo con utilidad también es viable.
- **No viable:** no hay utilidad, el rendimiento está por arriba del máximo, el precio está más de 10 % arriba del máximo o el costo está más de 10 % abajo del mínimo.
- **Con observaciones:** hay utilidad pero algún indicador queda fuera de rango sin llegar a esos límites.
- El rango de costo es el costo de referencia ± tolerancia (15 % por defecto). Estos criterios son de este proyecto, no una política oficial de FIRA.

## 2. Stack tecnológico
- HTML, CSS y JavaScript sin framework, en un solo archivo (`index.html`).
- Datos en `cultivos.json` (un objeto por cultivo).
- Librerías (CDN): html2canvas 1.4.1 y jsPDF 2.5.1 para PDF; SheetJS (xlsx) 0.18.5 para Excel.
- Pipeline de datos en Python: `pdftotext -layout` + expresiones regulares (los PDF de FIRA no se incluyen) (`pipeline/`).
- Tema claro/oscuro con variables CSS; diseño responsivo (probado a 400 px).

## 3. Instalación y ejecución
No requiere instalación ni build.

```bash
git clone <URL-del-repositorio>
cd <repositorio>
python3 -m http.server 8000
# abrir http://localhost:8000
```
Debe servirse por HTTP (no abrir el archivo con doble clic) porque la página carga `cultivos.json` con `fetch`.

### Regenerar datos desde PDF
```bash
cd pipeline/work
# colocar texto de los PDF en pipeline/txt (pdftotext -layout archivo.pdf archivo.txt)
python3 parse2.py && python3 build.py && python3 gen.py
```
Esto produce `data.js` y `verify.json`; `cultivos.json` se extrae de `data.js`.

## 4. Estructura del proyecto
```
index.html          Interfaz y modelo de cálculo
cultivos.json       Paquetes tecnológicos
pipeline/
  txt/              Texto extraído de los PDF
  work/parse*.py    Lectura de filas, ministraciones y parámetros
  work/build.py     Consolidación
  work/gen.py       Etiquetas, ids y generación de data.js / verify.json
README.md
```

## 5. Funcionalidades principales
- Selección guiada Estado → Ciclo → Cultivo (inician vacíos).
- Cálculo de costo total, ingreso probable, utilidad, relación beneficio-costo y punto de equilibrio.
- Ministraciones con intereses por días al vencimiento, tramos de UDIS.
- Matriz de sensibilidad.
- Dictamen de solicitud con prellenado desde la selección superior.
- Exportación a PDF y Excel; vista para imprimir.

## 6. Verificación
Cada paquete se comparó con su PDF (costo total, utilidad, B/C, punto de equilibrio): diferencias máximas de unos pesos por redondeo. Excepción documentada: Sorgo BMF Querétaro, cuyo PDF cuenta dos veces el gasto de junio.

## 7. Limitaciones
- Los datos AGROCOSTOS son informativos; no sustituyen el dictamen de crédito.
- Los subsidios se muestran, pero no se suman al ingreso.
- Algunos conceptos no financiables sin mes en el PDF se asignaron por residuo de ministración.

## 8. Autor
_(nombre, correo)_
