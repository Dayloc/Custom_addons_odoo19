# CRM Cognitive Intelligence

Base funcional instalable para Odoo 18 Enterprise.

## Instalar y probar

1. Verifica que el modulo esta en `C:\odoo19\server\custom_addons\crm_cognitive_intelligence`.
2. Confirma que `C:\odoo19\server\custom_addons` esta en el `addons_path`.
3. Reinicia Odoo.
4. Activa modo desarrollador y actualiza la lista de aplicaciones.
5. Instala `CRM Cognitive Intelligence`.
6. Abre `CRM Cognitivo > Dashboard`.
7. Crea un perfil desde `Perfiles Cognitivos` o desde el smart button de una oportunidad/cliente.
8. Pulsa `Recalcular` para generar scores y alertas iniciales.

## Alcance de esta base

Incluye modelos principales, permisos, vistas basicas, menu, dashboard OWL,
controller JSON y cron diario. Las reglas avanzadas y plantillas de correo
quedan preparadas para la siguiente fase.
