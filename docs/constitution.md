# Constitución v1.0

- I. Simplicidad: monolito modular, Django nativo primero, sin arquitectura especulativa.
- II. Specification first: cada comportamiento debe tener requisito trazable y criterio observable; cambios aprobados se reflejan primero en la fuente normativa.
- III. Seguridad: denegación por defecto, autorización por objeto, CSRF, integridad, secretos fuera del repositorio. Ninguna comodidad de UI anula permisos.
- IV. Calidad: pruebas unitarias/integración prioritarias y E2E selectivo; TDD en reglas críticas, sin cuotas artificiales de cobertura.
- V. Diseño: fidelidad al diseño final (recogido en `docs/design-system.md` y en la interfaz implementada), accesibilidad, textos españoles, responsive. No copiar la lógica ni el runtime del prototipo. CSS nativo servido directamente, sin preprocesadores ni compilación frontend.
- VI. Alcance: una sola agencia, una oportunidad por cliente; terminar primero requisitos del máster. No añadir extras fuera de `product.md`.
- VII. Reproducibilidad: dependencias fijadas, migraciones versionadas, datos demo aislados, comandos verificables.
- VIII. Transparencia: no dar por completado lo que no ha sido comprobado; registrar limitaciones y no desplegar sin permiso.

**Gobernanza:** el usuario aprueba cambios de alcance. `business-rules.md`, `permissions.md`, `data-model.md`, `security.md` y `ui-specification.md` gobiernan sus dominios. Las especificaciones enlazan esas fuentes; no duplicar normas contradictorias. Ante conflicto material, informar y resolver antes de implementar el comportamiento afectado.
