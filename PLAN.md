# 🗺️ Plan de Impulso 20/20

> Mapa estructural en tres niveles: **módulos** → **vistas** → **tareas**.
> Las casillas `- [ ]` se marcan cambiando el espacio por una `x`.
>
> Estado verificado contra el commit `5a0912b` (26 de noviembre de 2026),
> compilando cada módulo con Python, no de memoria.
>
> 📌 Este documento es el **mapa**: qué existe y cómo encaja.
> El `pendientes.md` es la **cola de trabajo**: qué sigue y por qué.

---

# 🔴 Lo que bloquea todo ahora mismo

**La app no arranca.** `logica_facturas.py` tiene un error de sangría en la línea 110,
dentro de la función nueva `buscar_factura`:

```
def buscar_factura(factura_id):
····with SessionLocal() as db:
··········factura = db.query(...).first()
··········detalles_compras = db.query(...).all()
··········abonos = db.query(...).all()
········return factura, detalles_compras, abonos     ← 8 espacios
```

El cuerpo del `with` está a 10 espacios y el `return` a 8. Python no encuentra a qué
bloque pertenece y lanza `IndentationError`. Verificado: los otros ocho módulos compilan
bien, solo falla este. Pero `app_web.py` lo importa en su línea 34, así que
`python app_web.py` muere antes de levantar el servidor.

El `return` debe quedar a 10 espacios, **dentro** del `with`. Si lo sacas afuera, la
sesión ya estaría cerrada y al leer `factura.paciente` saldría un `DetachedInstanceError`.

---

# NIVEL 1 — Mapa de módulos

| Módulo | Qué hace | Estado |
|---|---|---|
| 👤 **Usuarios** | Login, roles y gestión de quién entra | 🟡 **En curso** — el login funciona; no hay pantalla de administración |
| 🧑‍🤝‍🧑 **Pacientes** | Ficha de cada persona: contacto y documento | 🟢 **Funcionando** — CRUD completo, con buscador y validaciones |
| 💊 **Fórmulas** | La receta óptica: graduación, controles, vencimiento | 🟢 **Funcionando** — CRUD completo más vista de detalle |
| 🧾 **Facturas** | Facturación, abonos y PDF | 🔴 **Bloqueado** — no compila. Modelos, listar y crear ya existen |
| 📅 **Citas** | Agenda de consultas y recordatorios | 🔴 **No empezado** — los archivos existen pero están vacíos |
| 📊 **Reportes** | Controles vencidos, ventas, cartera | 🔴 **No empezado** |
| 🖥️ **Facturación de escritorio** | `app.py`: facturas, PDF, WhatsApp, Sheets | 🟠 **Funciona, fuera de la web** |

### Leyenda
🟢 funciona · 🟡 usable pero incompleto · 🟠 existe en otro lado · 🔴 bloqueado o sin empezar

---

# NIVEL 2 — Las vistas de cada módulo

## 👤 Usuarios

### Login `/login` 🟢
- **Campos:** correo, contraseña, los dos obligatorios
- **Validaciones:** el correo debe existir; la contraseña se compara contra el hash
- **Pendiente:** límite de intentos, "olvidé mi contraseña"

### Panel principal `/applayout` 🟡
- **Muestra:** "Bienvenida, {nombre}" y una tarjeta de relleno
- **Pendiente:** contenido útil. Controles vencidos y citas del día son los candidatos

### Administración de usuarios ❌ no existe
> Las funciones ya están en `logica_usuario.py`. Ninguna ruta las llama.
- **Pendiente:** pantalla, rutas, y que solo el rol `admin` entre

---

## 🧑‍🤝‍🧑 Pacientes

### Lista `/pacientes` 🟢
- **Muestra:** nombre, apellido, documento, celular, correo, fecha de nacimiento, dirección
- **Acciones:** agregar (modal), ver, editar, eliminar
- **Buscador:** ✅ funciona, por nombre o documento, con `ilike` y el término en la URL
- **Pendiente:** paginación, y `.desc()` en el `order_by` (hoy trae los 20 más antiguos)
- **Pendiente:** filtro por fecha de creación, y mostrar quién creó el registro

### Crear (modal) 🟢
- **Campos:** los siete, todos obligatorios
- **Validaciones:** ✅ documento duplicado, más las del navegador
- **Pendiente:** celular solo números, fecha de nacimiento no futura

### Editar `/pacientes/editar/<id>` 🟢
- **Validaciones:** ✅ duplicado excluyéndose a sí mismo; ✅ avisa si el paciente no existe

### Ver `/pacientes/ver/<id>` 🟢
- **Muestra:** datos del paciente más sus fórmulas
- **Acciones:** agregar fórmula desde aquí (modal)
- **Pendiente:** `</div>` y `</form>` cruzados en el bloque de Eliminar
- **Pendiente:** mostrar también sus facturas

### Eliminar 🟡
- **Validaciones:** ✅ avisa si no existe
- **Pendiente:** **borrado lógico**. Hoy `db.delete()` deja fórmulas huérfanas, y las
  historias clínicas tienen plazos legales de conservación
- **Pendiente:** impedir borrar un paciente con fórmulas o facturas

---

## 💊 Fórmulas

### Lista `/formulas` 🟢
- **Muestra:** paciente, fecha, vencimiento, próximo control, observaciones
- **Acciones:** agregar (modal), ver, editar, eliminar
- **Pendiente:** `.desc()` en el `order_by`; buscador y filtro por paciente

### Crear (modal) 🟢
- **Generales:** paciente (buscador), fecha, vencimiento, próximo control (3/6/12/24 meses), observaciones
- **Por ojo (OD/OI):** esfera, cilindro, eje, adición, altura bifocal, distancia interpupilar, color
- **✅ Hecho:** el próximo control se calcula sumando meses con `relativedelta`
- **✅ Hecho:** buscador de paciente por nombre o documento, vía `/formulas/buscar-pacientes`
- **Pendiente:** `{{ today }}` que la plantilla espera y ningún blueprint pasa
- **Pendiente:** validar el formato de la graduación; selects para los colores

### Editar `/formulas/editar/<id>` 🟢
- **Pendiente:** el campo de paciente sigue siendo un input de número editable;
  debería ser el campo doble, visible más oculto
- **Pendiente:** bloquear la edición si la fórmula ya tiene factura

### Ver `/formulas/ver/<id>` 🟢

### Imprimir ❌ no existe
- **Pendiente:** PDF de la receta. `app.py` ya tiene código de ReportLab reaprovechable

---

## 🧾 Facturas 🔴

### Lista `/facturas` 🟡
- **Muestra:** número, paciente (vía `joinedload`), fecha, estado, observación
- **Pendiente:** columna **Total** (hoy muestra `#`)
- **Pendiente:** formato de miles con punto
- **Pendiente:** `.desc()` en el `order_by`

### Crear (modal) 🔴
- **Generales:** paciente (buscador), fecha, forma de pago, medio de pago
- **Fórmula asociada:** opcional, porque las microventas no la llevan
- **Detalle:** filas dinámicas con cantidad, detalle, valor unitario
- **Abono:** monto y medio de pago

**Bugs verificados en este formulario:**

| Qué | Detalle |
|---|---|
| 🔴 El abono nunca se guarda | El campo se llama `name="abono"` y la ruta lee `get("pago")`. Siempre llega `None`. Es el mismo error que acabas de arreglar con `observaciones`/`observacion` |
| 🟠 Forma de pago guarda valores de otro select | Los `value` son `efectivo` y `nequi_daviplata`, pero las etiquetas dicen Contado y Credito. Quedaron copiados del select de medio de pago. Deberían ser `contado` y `credito` |
| 🟡 `grid-template-columns:2fr` | Con una sola columna, `2fr` equivale a `1fr`. Funciona, pero confunde al leerlo |

### Ver factura ❌ no existe
> `buscar_factura` ya está escrita y devuelve la factura, sus detalles y sus abonos.
> Falta la ruta y la plantilla `ver_factura.html`.

### Editar, eliminar, abonos ❌ no existen

---

## 📅 Citas 🔴
`logica_citas.py` y `rutas/bp_citas.py` existen con 0 bytes. Falta todo: modelo
(fecha, paciente, profesional, estado), rutas y plantilla.

## 📊 Reportes 🔴
Ni archivos ni enlace en el menú. El de **controles vencidos** es el más fácil y el
más rentable: el dato ya está en `prox_control`, es una consulta filtrando por fecha.

---

# NIVEL 3 — Checklist

## 🔴 Desbloquear (en este orden)

- [ ] Sangría del `return` en `buscar_factura`, línea 110. **Sin esto la app no arranca**
- [ ] `name="abono"` en el HTML, o `get("abono")` en la ruta. Elige un nombre y úsalo en los dos lados
- [ ] Valores del select `forma_pago`: `contado` y `credito`
- [ ] Pasar `today` a las plantillas de fórmulas, facturas y ver_paciente
- [ ] `.desc()` en los tres `order_by` de `listar_pacientes`, `listar_formulas` y `listar_facturas`

## 🧾 Facturas

- [x] Modelos `facturas`, `detalles_compras`, `abonos`
- [x] Relación con paciente vía `relationship` y `joinedload`
- [x] Ruta y plantilla de listar
- [x] Modal de crear con buscador de paciente y filas dinámicas
- [x] Ruta de crear factura
- [x] `crear_detalles_compras` guardando una fila por línea
- [x] `buscar_factura` devolviendo factura, detalles y abonos
- [ ] Arreglar la sangría para que el módulo cargue
- [ ] Guardar el abono con el nombre correcto
- [ ] Convertir cantidad y valor a `int` antes de guardar (hoy llegan como texto)
- [ ] **Recalcular los totales en el servidor**, nunca confiar en el navegador
- [ ] **Validar que venga paciente**: el `required` en un `type="hidden"` se ignora
- [ ] Calcular el `estado` según los abonos, no fijarlo en "Sin monto"
- [ ] No crear abono cuando no hay pago
- [ ] Consecutivo de `numero_factura` sin usar `count()`, ligado a los rangos DIAN
- [ ] Función de total (suma de detalles) y de saldo (total menos abonos)
- [ ] Columna Total en la lista, con formato de miles
- [ ] Bloquear el campo de paciente al elegir, con botón ✕ para deshacer
- [ ] Ruta y plantilla de ver factura
- [ ] Editar y eliminar factura
- [ ] Pantalla de abonos: registrar y ver historial
- [ ] PDF de la factura

## 🧑‍🤝‍🧑 Pacientes

- [x] Modelo, crear, listar, editar, eliminar, ver
- [x] Buscador por nombre o documento
- [x] Validar documento duplicado, al crear y al editar
- [x] Avisar cuando el paciente no existe
- [ ] Borrado lógico con columna `activo`
- [ ] Impedir borrar si tiene fórmulas o facturas
- [ ] Paginación y orden descendente
- [ ] Mensaje propio cuando la búsqueda no encuentra nada
- [ ] Flash con categorías: verde éxito, rojo error
- [ ] Validar celular numérico y fecha de nacimiento no futura
- [ ] Arreglar `</div>` y `</form>` cruzados en `ver_paciente.html`
- [ ] Mostrar las facturas del paciente en su ficha

## 💊 Fórmulas

- [x] Modelo con OD y OI, y relación con paciente
- [x] Crear, listar, editar, ver, eliminar
- [x] Próximo control calculado con `relativedelta`
- [x] Buscador de paciente en JSON
- [ ] Campo doble de paciente en `editar_formula.html`
- [ ] Profesional que prescribe, usando `tipo_formula` propia o EPS
- [ ] `registro_profesional` en la tabla `usuarios`
- [ ] Bloquear edición de fórmulas ya facturadas
- [ ] Guardar quién creó la fórmula
- [ ] Selects para los colores
- [ ] Validar formato de la graduación
- [ ] PDF de la receta

## 👤 Usuarios

- [x] Modelo con contraseña hasheada, login, logout, `@login_required`
- [x] Funciones CRUD en la lógica
- [ ] Pantalla y rutas de administración
- [ ] Restringir por rol
- [ ] Cambiar la propia contraseña

## 📅 Citas

- [ ] Modelo `Cita`
- [ ] Vista de agenda
- [ ] Agendar, editar, cancelar
- [ ] Estados: agendada, atendida, cancelada, no asistió
- [ ] Enlazar con la fórmula resultante
- [ ] Recordatorio por WhatsApp

## 📊 Reportes

- [ ] Agregar al menú
- [ ] Controles vencidos ⭐ el más rentable
- [ ] Fórmulas por vencer en 30 días
- [ ] Pacientes atendidos por mes
- [ ] Ventas del mes y cartera pendiente
- [ ] Exportar a Excel

## 🏗️ Arquitectura

- [x] Separar rutas de lógica
- [x] Blueprints
- [x] Plantilla base con herencia
- [x] Una sola `Base` en `infraestructura_db.py`
- [x] Imports explícitos de los modelos en `app_web.py`
- [x] `.gitignore`
- [ ] Buscador de paciente como fragmento reutilizable con `{% include %}`
- [ ] Unificar `.tabla-pacientes` y `.tabla`
- [ ] Quitar imports sobrantes de `logica_usuario.py`
- [ ] `cargar_usuario` con `with`
- [ ] `datetime.utcnow` por `datetime.now(timezone.utc)`
- [ ] **Alembic**, antes de instalar en la primera óptica
- [ ] Primeras pruebas automáticas
- [ ] `README.md` de verdad
- [ ] Páginas 404 y 500

## 🔒 Seguridad

- [x] `.gitignore` y base fuera del rastreo
- [ ] Cambiar la contraseña cuyo hash quedó en el historial público
- [ ] `secret_key` real en un `.env`
- [ ] Usar la columna `rol`
- [ ] HTTPS, `debug=False`, respaldos, sesiones que expiren

---

# 🎯 Siguiente paso

1. **La sangría.** Un renglón, y la app vuelve a arrancar
2. **El abono.** Hoy se pierde el monto que paga el cliente
3. **Los valores de forma de pago.** Datos mal guardados que después toca limpiar
4. **Recalcular totales en el servidor.** Es la línea entre un prototipo y algo facturable
5. **Ver factura.** La función ya existe, solo falta la ruta y la plantilla

> Una rama por cosa: `git checkout -b arreglar-buscar-factura`

---

*Actualizado el 27 de noviembre de 2026, sobre el commit `5a0912b`.*
