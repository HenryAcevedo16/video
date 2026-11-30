---
name: phase0-test
description: Verifica el descubrimiento de esta skill temporal y el eco MCP de Fase 0 cuando el productor pide la prueba del panel.
---

Para la prueba de descubrimiento, devuelve el marcador `FASE0-CLIP-7294`.

Para la prueba MCP, invoca la herramienta `phase0_echo` del servidor `phase0` con `text` igual a `áñ€🎬`. Usa exclusivamente la herramienta MCP del cliente para el eco. Devuelve el marcador de descubrimiento y los campos `actor` y `text` observados. Si la herramienta no está disponible, informa del estado sin simular una respuesta.
