# Impulso 20/20 — Mapa de pendientes

**Última actualización:** 26 de noviembre de 2026
**Estado verificado contra el commit** `1d4cbde` (24 de noviembre)

> Las secciones de *Decisiones* e *Investigación* se conservan tal como las escribiste.
> Lo demás se revisó leyendo el código, no de memoria.

---

## ✅ Cerrado desde la versión anterior (3 de noviembre)

Verificado en el código:

- **Buscador de pacientes funciona** — `consultar_pordatos` con `ilike` + `or_`, y el término viaja por la URL como decidiste
- **Documento duplicado validado** — al crear (`validar_duplicado`) y al editar (`validar_duplicado_editar`)
- **Paciente inexistente ya no tumba la app** — `buscar_por_id_editar` devuelve `False` y la ruta lo atrapa
- **Eliminar paciente valida** antes de borrar
- **Código muerto borrado** — `consultar_paciente` ya no existe
- **Rutas separadas por método** — listar en GET, crear en POST. Esto arregló de raíz los `url_for` de los botones Cancelar
- **`editar_formula.html` existe**
- **Vistas de detalle creadas** — `ver_paciente.html` y `ver_formula.html`
- **Facturas arrancó** — los tres modelos, el blueprint, la plantilla, y la ruta de crear
- **`python-dateutil` ya está** en `requerimientos.txt`
- **`.gitignore` creado** y los archivos basura sacados del rastreo

### Un punto de tu lista que NO era un bug

Apuntaste que `ver_paciente.html` línea 227 apunta a `crear_formula_route` y debería ser
`ver_formula_route`. Lo revisé: ese formulario es el **modal de agregar fórmula**, con
`method="POST"`, apuntando a una ruta que es POST-only. Está correcto tal como está.

---

## 🔴 Bugs verificados que siguen vivos

### Facturas — el detalle de compra no se guarda bien

En `logica_facturas.py`, la función `crear_detalles_compras` tiene tres problemas encadenados:

```python
nuevo_detalle = Detalles_compras(          # 1. se crea UNA sola vez, fuera del for
    cantidad=cantidad,                     #    y recibe la LISTA completa, no un número
    ...
)
for fila in zip(cantidad, detalle, valor_unidad):
    Detalles_compras.cantidad = fila[0]    # 2. le asigna a la CLASE, no al objeto
    db.add(nuevo_detalle)                  # 3. agrega el MISMO objeto cada vuelta
```

Qué pasa en la práctica: una factura con tres líneas guarda **una sola fila**, con listas
metidas dentro de columnas que esperan números.

El punto 2 es el más delicado y vale entenderlo bien: `Detalles_compras.cantidad` es la
**columna** de la tabla (la definición del molde). `nuevo_detalle.cantidad` es el **dato**
de esa galleta en particular. Al escribirle a la clase, se está pisando la definición de
la tabla en memoria.

La forma correcta es crear un objeto nuevo **dentro** del `for`:

```python
for cant, det, valor in zip(cantidad, detalle, valor_unidad):
    db.add(Detalles_compras(
        factura_id=factura_id,
        formula_id=formula_id,
        cantidad=int(cant),
        detalle=det,
        valor_unidad=int(valor),
    ))
db.flush()
```

### Los demás

| Dónde | Qué pasa |
|---|---|
| `formulas.html`, `facturas.html`, `ver_paciente.html` | Esperan `{{ today }}` pero **ningún blueprint lo pasa**. El campo de fecha sale vacío |
| `listar_pacientes`, `listar_formulas`, `listar_facturas` | `order_by(...)` sin `.desc()` → traen los **20 más antiguos**, no los más recientes. Las tres variables se llaman "últimos 20" y hacen lo contrario |
| `logica_facturas.py` — `crear_factura` | `numero_factura = count() + 1`. Si se borra una factura, el siguiente número se repite. Y dos usuarios a la vez pueden sacar el mismo |
| `logica_facturas.py` — `crear_factura` | `estado="Sin monto"` siempre, incluso cuando viene un abono |
| `logica_facturas.py` — `crear_abono` | Se ejecuta aunque no haya pago → crea abonos con `pago=None` |
| `logica_facturas.py` — modelo `Factura` | `fecha_vencimiento = Column(..., default=datetime)` pasa la **clase** `datetime`, no una función. Hoy no estalla porque la ruta manda `None` explícito, pero es una bomba de tiempo |
| `logica_usuario.py` | Imports sobrantes: `Path`, `create_engine`, `DeclarativeBase`, `sessionmaker` |
| `app_web.py` — `cargar_usuario` | Sigue con `db = SessionLocal()` / `db.close()` a mano. Si algo falla en medio, la sesión queda abierta. Con `with` se cierra siempre |
| `ver_paciente.html` | `</div>` y `</form>` cruzados en el bloque de Eliminar |
| `editar_formula.html` | El campo de paciente sigue siendo un input de número editable; debería ser el campo doble (visible + oculto) |

---

## 💰 Módulo de Facturas

**Lo que ya existe:** los tres modelos (`facturas`, `detalles_compras`, `abonos`), la relación
con paciente vía `relationship` + `joinedload`, `bp_facturas` con listar y crear, `facturas.html`
con la tabla, el modal, el buscador de paciente y las filas dinámicas.

### Backend
- [ ] Arreglar `crear_detalles_compras` (ver arriba) — **esto primero, lo demás depende**
- [ ] **Recalcular los totales en el servidor** — nunca confiar en el número que manda el navegador
- [ ] **Validar que venga paciente** — el `required` en un `type="hidden"` los navegadores lo ignoran
- [ ] Convertir cantidad y valor a `int` antes de guardar (hoy llegan como texto)
- [ ] `numero_factura` — decidir quién genera el consecutivo (ligado a los rangos DIAN)
- [ ] Calcular el `estado` según los abonos, no fijarlo en "Sin monto"
- [ ] No crear abono cuando no hay pago
- [ ] `paciente_id` a `nullable=True` si las microventas pueden no tener paciente
- [ ] Función para calcular el total de una factura (suma de sus detalles)
- [ ] Función para calcular el saldo (total − suma de abonos)

### Frontend
- [ ] Columna **Total** en la lista (hoy muestra `#`)
- [ ] Formato de miles con punto: filtro `| pesos` en Jinja + `toLocaleString("es-CO")` en JS
- [ ] Quitarle el `name="total"` al campo — es solo visual, Flask lo recalcula
- [ ] **Bloquear el campo de paciente al elegir** + botón ✕ que deshaga la selección
- [ ] Ver factura / editar / eliminar
- [ ] Pantalla de abonos (registrar uno nuevo, ver historial)
- [ ] Generar el PDF (reutilizar el conocimiento de ReportLab de `app.py`)

---

## 💊 Módulo de Fórmulas

- [ ] **Profesional que prescribe** + usar `tipo_formula` (propia / EPS)
  - Propia → `optometra_id` (FK a usuarios, filtrando por rol)
  - EPS → nombre y registro profesional como texto
  - Agregar `registro_profesional` a la tabla `usuarios`
- [ ] **Bloquear la edición** de una fórmula que ya tiene factura asociada
- [ ] Guardar **quién creó** la fórmula (`usuario_id`)
- [ ] Selects para los campos de color (hoy son texto libre)
- [ ] Pasar `today` a la plantilla

---

## 🧑‍🤝‍🧑 Módulo de Pacientes

- [ ] **Borrado lógico** — columna `activo` en vez de `db.delete()`. Las historias clínicas tienen plazos de conservación y hoy quedan fórmulas huérfanas
- [ ] No permitir eliminar un paciente que tenga fórmulas o facturas
- [ ] Mensaje distinto cuando una búsqueda no encuentra nada (hoy dice "no hay pacientes registrados", que confunde)
- [ ] **Flash con categorías** — verde para éxito, rojo para error. Hoy todos salen verdes
- [ ] Filtro de búsqueda por fecha de creación *(de tu nota en `bp_pacientes.py`)*
- [ ] Mostrar fecha de creación y quién lo creó, en el listado y en `ver_paciente` *(ídem)*

---

## 🏗️ Arquitectura y limpieza

- [ ] Unificar `.tabla-pacientes` y `.tabla` en `base.html` — hoy son dos clases con el mismo estilo
- [ ] Sacar el **buscador de paciente** a un fragmento reutilizable (`{% include %}`) — ya está copiado dos veces y en Citas serían tres
- [ ] Imports **explícitos** de los modelos en `app_web.py`, para que el `create_all` no dependa de la cadena de blueprints
- [ ] Quitar imports sobrantes en `logica_usuario.py`
- [ ] `cargar_usuario` en `app_web.py` sigue con el estilo viejo sin `with`
- [ ] Cambiar `datetime.utcnow` por `datetime.now(timezone.utc)` — está deprecado en Python 3.12+
- [ ] **Alembic** (migraciones) — antes de instalar en la primera óptica. Hoy agregar una columna obliga a borrar el `.db`

---

## 🔒 Seguridad

### Hecho
- [x] **`.gitignore`** con `__pycache__/`, `*.pyc`, `*.db`, `.env`, `.vscode/` y las credenciales de Google
- [x] **Base de datos fuera del rastreo** — `git rm --cached base-opticaprueba.db`

### Lo que el `.gitignore` no arregla

El repositorio es **público**, y el historial de git conserva lo que ya se subió. La base
está en commits viejos y se puede recuperar de ahí.

Revisado qué contenía: **1 paciente y 1 usuario**, los dos con datos que parecen tuyos de
prueba. No hay historias clínicas de terceros. Pero sí quedaron públicos tu documento, tu
celular, tu correo y el **hash de tu contraseña**.

- [ ] **Cambiar tu contraseña** — el hash viejo es público. Es lo único urgente de verdad
- [ ] Decidir si vale limpiar el historial. Opciones: dejarlo así (son datos de prueba tuyos),
      o volver el repositorio privado, que es un clic en Settings de GitHub
- [ ] **Antes de instalar en la primera óptica**, confirmar que ningún `.db` con datos reales
      llegue a subirse. El `.gitignore` ya lo cubre, pero conviene revisarlo ese día

### Pendiente
- [ ] `secret_key` real, generada con `secrets.token_hex(32)`, guardada en un `.env`
- [ ] **Roles** (admin / recepcionista / optómetra) — la columna existe pero nadie la usa
- [ ] HTTPS
- [ ] `debug=False`
- [ ] Respaldos automáticos de la base *(ahora más importante: ya no está en GitHub)*
- [ ] Sesiones que expiren
- [ ] `pip-audit` y versiones fijas en `requerimientos.txt`

---

## 📋 Módulos que no existen

- **Citas** — `logica_citas.py` y `rutas/bp_citas.py` ya existen pero están **vacíos** (0 bytes).
  Falta todo: modelo (fecha, paciente, profesional, estado), rutas y plantilla
- **Inventario** — productos, stock, descuento automático al facturar
- **Microventas** — ventas pequeñas (tornillo, pañito, líquido). Decidido: misma tabla `facturas`, sin paciente ni fórmula
- **Mantenimiento de equipos** — hojas de vida, cronograma, alertas. Probablemente requisito de habilitación
- **Datos de la óptica** — tabla de configuración (NIT, dirección, logo, firma). Hoy no existe; en el sistema viejo estaban quemados en el código
- **Reportes** — ninguno. El de **controles vencidos** es el más fácil y el más útil: el dato
  ya está en `prox_control`, es una consulta filtrando por fecha

---

## 🚀 Producto / futuro

- Recordatorios automáticos de próximo control (el dato ya está en `prox_control`)
- Recordatorio de cumpleaños (`fecha_nacimiento` ya existe)
- Casilla de **autorización de tratamiento de datos** en el formulario de paciente — necesaria para cualquier mensaje comercial (Ley 1581)
- Factura electrónica vía **Factus** (ver notas abajo)
- Multi-tenencia — decisión aplazada hasta tener clientes reales
- Dos tipos de óptica: con optómetra (presta servicios de salud) vs. solo despacho. Funcionalidad y precio distintos

---

## 🔎 Investigación pendiente

### Normativa
- [ ] Buscar la **norma nacional** (Ministerio de Salud) de habilitación de ópticas y de RIPS — la fuente primaria, antes de ir a la Secretaría
- [ ] **Derecho de petición** a la Secretaría Distrital de Salud de Bogotá, citando la norma:
  - ¿Las ópticas deben reportar RIPS? ¿Y las que solo despachan fórmulas externas?
  - ¿Qué documentación exigen en una visita de inspección?
  - ¿Se aceptan registros digitales o los piden impresos? ¿Con qué requisitos (trazabilidad, firma)?
  - ¿Qué exigen sobre mantenimiento de equipos?
  - ¿Qué identificación del profesional debe llevar una fórmula? ¿Registro profesional obligatorio?
  - ¿Hay que conservar la fórmula de origen al despachar una externa?
- [ ] Documento soporte para microventas — preguntar a un contador, no a la Secretaría

### Factus (factura electrónica)
- [ ] **Pedir credenciales de sandbox** — es gratis y no compromete a nada
- [ ] Armar la tabla comparativa: campos que pide Factus vs. campos que tengo
  - Agrupar por: cliente / óptica / venta / administración DIAN / respuesta de la DIAN
- [ ] Campos que habrá que guardar de la respuesta: CUFE, estado DIAN, fecha de validación
- [ ] Calcular volumen para pedir cotización (ej.: 5 ópticas × 200 facturas/mes = 12.000/año)
- [ ] Decidir: ¿el costo lo paga la óptica o va incluido en la mensualidad?

**Lo que ya se sabe de Factus:**
- El modelo de aliado/casa de software sí existe; se crea una cuenta por cada cliente con su NIT
- Las facturas salen a nombre de cada óptica, no del aliado ni de Factus
- Sandbox gratuito, sin pago hasta pasar a producción
- Activación: 3 días hábiles. Requiere Cámara de Comercio (< 30 días), cédula del rep. legal, RUT y rango de numeración DIAN
- Dos modalidades: paquete por NIT (certificado incluido) o bolsa dividida (certificado aparte, $130.000/año por NIT)
- Token vence cada 60 min; rate limit de 80 peticiones/min por NIT; no tienen webhooks
- Validar una factura tarda ~2,5 segundos → hay que mostrar algo en la interfaz mientras tanto
- **RIPS:** ellos generan el XML de factura; la parte de RIPS la hace uno

---

## ✅ Decisiones ya tomadas (para no volver a discutirlas)

- **Los datos calculados no se guardan.** Total, saldo y valor por línea se calculan al momento. Guardar hechos, calcular conclusiones
- **Precios en `Integer`** (pesos enteros), nunca `Float`
- **El `valor_unitario` sí se guarda** — es un hecho histórico, no un cálculo
- **Abonos en tabla aparte**, no duplicando la factura como en el sistema viejo
- **Detalles de compra en tabla aparte**, sin límite de 4 líneas (el PDF se adapta)
- **La factura apunta a la fórmula con `formula_id`**, no copia la graduación. Para que no mienta, se bloquea la edición de fórmulas ya facturadas
- **Una sola base de datos** para todo; multi-tenencia se decide después
- **Buscar = GET, modificar = POST.** El término de búsqueda va en la URL
- **Formatear es la última capa** — el número vive como entero en todas partes y solo se convierte a texto al pintarlo
- **Lo que el usuario ve ≠ lo que viaja a Flask** — nombre visible, id oculto

---

## 🎯 Siguiente paso sugerido

En orden de lo que más desbloquea:

1. **Cambiar tu contraseña** — dos minutos, y el hash público deja de importar
2. **`crear_detalles_compras`** — hasta que esto funcione, las facturas guardan mal
3. **Pasar `today` a las plantillas** — tres campos de fecha vacíos en tres pantallas
4. **El `.desc()` en los tres `listar`** — tres caracteres por función, y las listas dejan de mentir
5. **Recalcular totales en el servidor** — es la línea entre un prototipo y algo facturable
6. **Citas** — los archivos ya están creados y vacíos, esperando

> Regla: una rama por cosa. `git checkout -b arreglar-detalles-factura`
