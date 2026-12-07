# Protocolo de continuidad entre IA

Versión: **2026-12-01** (anterior: `work\auditoria-multi-ia-20261130\PROTOCOLO-IA-v20261130.md`)

Vale para cualquier herramienta (Claude Code, Codex, Antigravity, OpenCode, DSH, ChatGPT)
y para cualquier proyecto de `~/work/proyectos/`. Copia en cada repo: `docs/PROTOCOLO-IA.md`
(para las IA remotas, que no ven `~/work`). Si las dos copias difieren, manda la de `~/work`;
`ia-estado` avisa cuando la copia del repo quedó vieja.

## Reglas fijas
- **Una carpeta por proyecto:** `C:\Users\fcapello\work\proyectos\<proyecto>`. Las copias en Drive,
  Descargas, `Documents\Codex` o `~/.local/share/opencode/worktree` no son fuente.
- **GitHub es la fuente de verdad.** La rama de trabajo es la que figura en `ESTADO.md`
  ("Rama de trabajo"). La rama que publica figura en "Publicado". No hay otra fuente.
- **Instrucciones:** `AGENTS.md` es la única fuente de reglas. `CLAUDE.md` solo la importa.
- **Estado:** `ESTADO.md` es el único estado de traspaso. El bloque "Continuidad" se reescribe en
  cada sesión; el resto del archivo es historial. "Commit base" = último commit con trabajo real
  (un archivo no puede contener su propio hash: los commits que solo tocan `ESTADO.md`,
  `AGENTS.md`, `CLAUDE.md` o este protocolo no cuentan).
- **El chat no es memoria.** Todo lo que la próxima IA necesita está en Git + `ESTADO.md`.

## 1. Antes de tocar nada
1. **En la PC:** correr `ia-estado` en la carpeta del proyecto y mostrarle a Facundo el resultado.
   Hace el `git fetch` y compara Git real contra `ESTADO.md`: rama, commits sin integrar, cambios
   sin commitear, checkpoint automático, ramas de la nube, copia del protocolo, tag de rollback y
   posibles secretos. Termina en `VEREDICTO: OK` o `ATENCION`.
   **En la nube** (no hay `ia-estado`): `git fetch --all --tags --prune`, `git status -sb`,
   `git rev-list --left-right --count HEAD...origin/<rama>`, `git branch -r --no-merged origin/<rama>`.
2. Leer `AGENTS.md` y el bloque "Continuidad" de `ESTADO.md`.
3. **`git fetch` NO integra nada:** solo baja. Si `ia-estado` dice "commits remotos SIN INTEGRAR"
   y la carpeta está limpia: `git merge --ff-only origin/<rama>`. Si dice "DIVERGEN": detenerse y
   preguntar.
4. Si hay cambios sin commitear, un checkpoint con "trabajo perdido" o "En curso" no está vacío:
   **no tocarlos**. Decirle a Facundo de quién parecen y preguntar si se commitean (mensaje
   `rescate: ...`), se guardan en una rama `rescate/AAAAMMDD` o se descartan.
5. Ramas remotas sin integrar (trabajo de la nube): mencionarlas; integrarlas solo si Facundo lo pide.
6. Si un pedido contradice "Decisiones cerradas" o lo publicado: detenerse y preguntar.
7. Si estás en una rama distinta de la de `ESTADO.md`: detenerse y preguntar.

## 2. Mientras trabajás (pensado para que un corte de créditos no pierda nada)
- **Commit local después de cada paso que funcione**, sin esperar al final (`WIP: ...` si está a
  medias). Es el checkpoint principal: no depende de que Facundo se acuerde de cerrar.
- Primer commit de la sesión: completar "En curso" en `ESTADO.md` (herramienta, tarea, rama).
- En la PC, además, el checkpoint automático (`ia-checkpoint`, cada 10 min) guarda una foto de lo
  no commiteado en `refs/ia/checkpoint/<rama>`, sin tocar la rama ni los archivos.
- Conservar lo que funciona; no reconstruir; no revertir decisiones cerradas; no reimplementar
  lo que figure como eliminado; no tocar otros proyectos.
- Recursos gratis cuando se pueda. Pruebas proporcionales al cambio, con comando y resultado real.

## 3. Secretos y archivos ajenos
- Nunca commitear `.env`, claves, tokens, `*.pem`, credenciales, datos de clientes (SAP), ZIPs,
  `node_modules`, builds ni archivos de otro proyecto. Antes de commitear: `git status` y
  `git diff --cached --stat`; agregar archivos por nombre, no `git add -A` a ciegas.
- Si `ia-estado` avisa "Posible clave/token": no commitear y avisar a Facundo.
- GitHub bloquea secretos conocidos al hacer push en los repos públicos (push protection activa);
  en repos privados (Living) no hay ese control: revisar a mano.

## 4. Traspaso PC ↔ nube
- **PC → nube:** la nube solo ve lo que está en GitHub. Antes de pasar a la nube: commit + push
  (con OK de Facundo). Lo no pusheado, y los checkpoints automáticos, no existen para la nube.
- **En la nube:** trabajar en rama propia (`claude/...`, `codex/...`), commit + push después de cada
  paso que funcione (si se cortan los créditos, lo pusheado sobrevive), y anotar la rama en
  "En curso" de `ESTADO.md`. Nada de push directo a la rama que publica sin OK de Facundo.
- **Nube → PC:** `ia-estado` lista la rama de la nube como "sin integrar". Integrarla (merge o PR)
  solo cuando Facundo lo pida; después correr `ia-estado` de nuevo.

## 5. Al terminar (si se puede)
1. Si quedó a medias: commit `WIP: <qué falta>` — nunca dejar cambios sin commitear.
2. Actualizar el bloque "Continuidad" de `ESTADO.md`: fecha, herramienta, rama, commit base,
   "Sin commitear: nada", qué se hizo, pruebas reales, errores pendientes, próxima tarea; vaciar
   "En curso".
3. Push solo con autorización. Si se publica: tag `estable-AAAAMMDD` del commit anterior, esperar
   el deploy, verificar la URL HTTPS (HTTP 200, consola sin errores) y anotar el commit desplegado.
4. Si no hubo tiempo de cerrar: no pasa nada grave. La próxima IA lo detecta con `ia-estado`
   (cambios sin commitear + checkpoint) y pregunta.

## Rollback
- Código: `git revert <sha>` o volver al tag `estable-*` más reciente (`ia-estado` muestra cuál).
- Cambios sin commitear perdidos: `git diff HEAD refs/ia/checkpoint/<rama>` para ver, y
  `git restore --source=refs/ia/checkpoint/<rama> --worktree -- .` para traerlos. Fotos anteriores:
  `ia-checkpoint -Listar` (`refs/ia/checkpoint/<rama>@{1}`, `@{2}`...).
- Ramas borradas: quedan como tags `archivo/<rama>`; restaurar con
  `git push origin archivo/<rama>^{commit}:refs/heads/<rama>`.
- Log de todo lo hecho el 30/11 y cómo deshacerlo: `work\auditoria-multi-ia-20261130\rollback-log.txt`
  (copia en Drive: `G:\Mi unidad\GPT WORK\Estado compartido OpenCode-ChatGPT\`).
