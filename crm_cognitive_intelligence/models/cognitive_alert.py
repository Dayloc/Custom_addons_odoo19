from odoo import _, fields, models


class CrmCognitiveAlert(models.Model):
    _name = "crm.cognitive.alert"
    _description = "Alerta Cognitiva CRM"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "priority desc, deadline_date asc, id desc"

    name = fields.Char(required=True, tracking=True)
    profile_id = fields.Many2one("crm.cognitive.profile", required=True, ondelete="cascade", tracking=True)
    partner_id = fields.Many2one("res.partner", string="Cliente", tracking=True)
    lead_id = fields.Many2one("crm.lead", string="Oportunidad", tracking=True)
    user_id = fields.Many2one("res.users", string="Comercial", tracking=True)
    alert_type = fields.Selection([
        ("churn_risk", "Riesgo de fuga"),
        ("no_activity", "Sin actividad"),
        ("opportunity_detected", "Oportunidad detectada"),
        ("client_fatigue", "Fatiga comercial"),
        ("vip_silent", "VIP silencioso"),
        ("lost_interest", "Interes perdido"),
        ("followup_required", "Seguimiento requerido"),
    ], required=True, default="followup_required", tracking=True)
    priority = fields.Selection([
        ("low", "Baja"),
        ("medium", "Media"),
        ("high", "Alta"),
        ("critical", "Critica"),
    ], default="medium", tracking=True)
    state = fields.Selection([
        ("new", "Nueva"),
        ("assigned", "Asignada"),
        ("in_progress", "En curso"),
        ("resolved", "Resuelta"),
        ("ignored", "Ignorada"),
    ], default="new", tracking=True)
    description = fields.Text()
    recommended_action = fields.Char()
    deadline_date = fields.Date()
    activity_id = fields.Many2one("mail.activity", string="Actividad")
    mail_sent = fields.Boolean(default=False)
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company, required=True)

    def action_open(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Alerta cognitiva"),
            "res_model": "crm.cognitive.alert",
            "view_mode": "form",
            "res_id": self.id,
        }

    def action_mark_in_progress(self):
        self.write({"state": "in_progress"})
        return True

    def action_resolve(self):
        self.write({"state": "resolved"})
        return True

    def action_ignore(self):
        self.write({"state": "ignored"})
        return True
