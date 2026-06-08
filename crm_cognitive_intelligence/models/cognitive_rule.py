from odoo import fields, models


class CrmCognitiveRule(models.Model):
    _name = "crm.cognitive.rule"
    _description = "Regla Cognitiva CRM"
    _order = "active desc, priority desc, name"

    name = fields.Char(required=True)
    active = fields.Boolean(default=True)
    rule_type = fields.Selection([
        ("risk", "Riesgo"),
        ("purchase", "Compra"),
        ("fatigue", "Fatiga"),
        ("engagement", "Interes"),
    ], required=True, default="risk")
    risk_threshold = fields.Integer(default=60)
    purchase_threshold = fields.Integer(default=70)
    days_without_activity = fields.Integer(default=30)
    min_expected_revenue = fields.Monetary(currency_field="company_currency_id")
    commercial_category = fields.Selection([
        ("vip_active", "VIP activo"),
        ("vip_silent", "VIP silencioso"),
        ("sleeping_client", "Cliente dormido"),
        ("at_risk", "En riesgo"),
        ("high_potential", "Alto potencial"),
        ("cold_lead", "Lead frio"),
        ("warm_lead", "Lead templado"),
        ("lost_interest", "Interes perdido"),
        ("loyal_client", "Cliente fiel"),
    ])
    action_type = fields.Selection([
        ("create_activity", "Crear actividad"),
        ("send_email", "Enviar email"),
        ("notify_salesperson", "Notificar comercial"),
        ("create_alert", "Crear alerta"),
    ], required=True, default="create_alert")
    email_template_id = fields.Many2one("mail.template", string="Plantilla de email")
    activity_type_id = fields.Many2one("mail.activity.type", string="Tipo de actividad")
    assigned_user_id = fields.Many2one("res.users", string="Usuario asignado")
    priority = fields.Selection([
        ("low", "Baja"),
        ("medium", "Media"),
        ("high", "Alta"),
        ("critical", "Critica"),
    ], default="medium")
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company, required=True)
    company_currency_id = fields.Many2one(related="company_id.currency_id")
