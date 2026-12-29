# Cambios

## 3.2.0 (2026-12-29)

### Visual
- Paleta de neón sobre fondo oscuro: cian, violeta y magenta.
- Todas las tarjetas llevan borde, y las métricas un halo de neón alrededor.
- La puntuación de salud pasa a ser un anillo de progreso con brillo.
- Gráficas con trazo de neón (tres capas) en lugar de línea plana.
- Menú lateral, tablas, botones y títulos de sección con el mismo acento.

## 3.1.0 (2026-12-29)

### Nuevo
- **Archivos duplicados**: busca copias idénticas comparando tamaño, los primeros 64 KB y el archivo entero, así que no marca como repetidos dos archivos que solo se parecen. Agrupados por espacio malgastado, con la copia más antigua señalada. Lo que marques va a la Papelera y siempre se conserva una copia. No entra en Windows, Program Files, ProgramData ni AppData.
- **Antigüedad configurable** en los temporales: 24 horas, 7 días o todo.

### Cambiado
- Retirada la línea de temperatura del Monitor: la librería que usamos no lee sensores en Windows, así que nunca mostraba nada.

## 3.0.0 (2026-12-29)

### Nuevo
- Interfaz rediseñada y menú agrupado.
- Resumen con «Analizar PC» y lista de avisos con botón para solucionarlos.
- Limpieza con análisis previo, casillas y confirmación.
- Memoria RAM: gráfica, consumo por aplicación, cierre sin teclear PID y optimización automática opcional.
- Programas: buscador, activar/desactivar el arranque sin borrar la entrada.
- Restaurar telemetría y volver a DNS automático.
- Historial de acciones en `reports/historial.log`.
- Código dividido en módulos; la versión se define en `avizor/__init__.py`.

### Corregido
- El perfil Batería activaba el plan de alto rendimiento.
- Las cifras de RAM se quedaban en `--%` al cambiar de sección.
- La limpieza de Descargas borraba para siempre; ahora va a la Papelera.
- La limpieza de temporales respeta los archivos de menos de 24 horas y no sigue enlaces.
- DISM ya no usa `/resetbase` (permitirá desinstalar actualizaciones).
- El ping incluía el tiempo de abrir el proceso.
- El estado de inicio de los servicios no se leía.
- El modelo «auto» de Gemini no se resolvía al usar la IA.
- `app.py` contenía marcas de conflicto de Git.
