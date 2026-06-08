import logging

from odoo import _, api, fields, models
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class CrmCognitiveProfile(models.Model):
    _name = "crm.cognitive.profile"
    _description = "Perfil Cognitivo CRM"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "risk_score desc, purchase_score desc, id desc"

    name = fields.Char(required=True, tracking=True)
    partner_id = fields.Many2one("res.partner", string="Cliente", tracking=True, index=True)
    lead_id = fields.Many2one("crm.lead", string="Oportunidad", tracking=True, index=True)
    user_id = fields.Many2one("res.users", string="Comercial", tracking=True, index=True)
    team_id = fields.Many2one("crm.team", string="Equipo de ventas", tracking=True, index=True)
    risk_score = fields.Integer(default=0, tracking=True)
    purchase_score = fields.Integer(default=0, tracking=True)
    engagement_score = fields.Integer(default=0, tracking=True)
    fatigue_score = fields.Integer(default=0, tracking=True)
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
    ], default="cold_lead", tracking=True)
    risk_level = fields.Selection([
        ("low", "Bajo"),
        ("medium", "Medio"),
        ("high", "Alto"),
        ("critical", "Critico"),
    ], default="low", tracking=True)
    last_interaction_date = fields.Datetime(tracking=True)
    last_order_date = fields.Datetime(tracking=True)
    last_email_date = fields.Datetime(tracking=True)
    next_best_action = fields.Char(tracking=True)
    explanation = fields.Text()
    active = fields.Boolean(default=True)
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company, required=True)
    alert_ids = fields.One2many("crm.cognitive.alert", "profile_id", string="Alertas")
    history_ids = fields.One2many("crm.cognitive.history", "profile_id", string="Historial")

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("name"):
                partner = self.env["res.partner"].browse(vals.get("partner_id")) if vals.get("partner_id") else False
                lead = self.env["crm.lead"].browse(vals.get("lead_id")) if vals.get("lead_id") else False
                vals["name"] = partner.display_name or lead.display_name or _("Perfil cognitivo")
        return super().create(vals_list)

    def _compute_scores(self):
        for profile in self:
            old_risk = profile.risk_score
            old_category = profile.commercial_category
            fatigue = profile._compute_fatigue_score()
            risk = profile._compute_risk_score(fatigue)
            purchase = profile._compute_purchase_score()
            values = {
                "risk_score": risk,
                "purchase_score": purchase,
                "fatigue_score": fatigue,
                "engagement_score": max(0, min(100, purchase - fatigue + 20)),
                "risk_level": profile._get_risk_level(risk),
            }
            values.update(profile._compute_commercial_category(risk, purchase, fatigue))
            profile.write(values)
            if old_risk != profile.risk_score or old_category != profile.commercial_category:
                self.env["crm.cognitive.history"].create({
                    "profile_id": profile.id,
                    "old_risk_score": old_risk,
                    "new_risk_score": profile.risk_score,
                    "old_category": old_category,
                    "new_category": profile.commercial_category,
                    "change_reason": _("Recalculo de inteligencia comercial."),
                })

    def _compute_risk_score(self, fatigue=0):
        self.ensure_one()
        score = 0
        last = self.last_interaction_date or self._get_last_message_date()
        if not last or (fields.Datetime.now() - last).days > 30:
            score += 30
        if self.lead_id and self.lead_id.date_deadline and self.lead_id.date_deadline < fields.Date.today():
            score += 20
        if fatigue >= 40:
            score += 15
        if self.lead_id and self.lead_id.expected_revenue >= 10000:
            score += 15
        return min(score, 100)

    def _compute_purchase_score(self):
        self.ensure_one()
        score = 0
        last = self.last_interaction_date or self._get_last_message_date()
        if last and (fields.Datetime.now() - last).days <= 14:
            score += 25
        if self.lead_id and self.lead_id.expected_revenue >= 5000:
            score += 20
        if self.lead_id and self.lead_id.probability >= 60:
            score += 20
        if self.partner_id and self.partner_id.customer_rank > 0:
            score += 20
        return min(score, 100)

    def _compute_fatigue_score(self):
        self.ensure_one()
        target = self.lead_id or self.partner_id
        if not target:
            return 0
        recent_limit = fields.Datetime.subtract(fields.Datetime.now(), days=14)
        count = self.env["mail.activity"].search_count([
            ("res_model", "=", target._name),
            ("res_id", "=", target.id),
            ("create_date", ">=", recent_limit),
        ])
        return min(count * 10, 100)

    def _compute_commercial_category(self, risk, purchase, fatigue):
        if risk >= 80:
            return {
                "commercial_category": "at_risk",
                "next_best_action": _("Contactar hoy y revisar historial."),
                "explanation": _("Riesgo critico detectado por baja actividad o fatiga."),
            }
        if fatigue >= 60:
            return {
                "commercial_category": "lost_interest",
                "next_best_action": _("Reducir impactos y replantear propuesta."),
                "explanation": _("Fatiga comercial elevada."),
            }
        if purchase >= 70:
            return {
                "commercial_category": "high_potential",
                "next_best_action": _("Priorizar seguimiento personalizado."),
                "explanation": _("Alta probabilidad de compra."),
            }
        if risk >= 50:
            return {
                "commercial_category": "sleeping_client",
                "next_best_action": _("Crear actividad de reactivacion."),
                "explanation": _("Actividad insuficiente reciente."),
            }
        if purchase >= 40:
            return {
                "commercial_category": "warm_lead",
                "next_best_action": _("Preparar siguiente paso comercial."),
                "explanation": _("Interes comercial medio."),
            }
        return {
            "commercial_category": "cold_lead",
            "next_best_action": _("Nutrir con comunicacion ligera."),
            "explanation": _("Scoring inicial bajo."),
        }

    def _get_last_message_date(self):
        self.ensure_one()
        target = self.lead_id or self.partner_id
        if not target:
            return False
        message = self.env["mail.message"].search([
            ("model", "=", target._name),
            ("res_id", "=", target.id),
        ], order="date desc", limit=1)
        return message.date

    def _get_risk_level(self, score):
        if score >= 80:
            return "critical"
        if score >= 60:
            return "high"
        if score >= 35:
            return "medium"
        return "low"

    def action_recalculate_profile(self):
        self._compute_scores()
        return True

    def action_create_alert(self):
        self.ensure_one()
        alert = self.env["crm.cognitive.alert"].search([
            ("profile_id", "=", self.id),
            ("alert_type", "=", "churn_risk"),
            ("state", "not in", ["resolved", "ignored"]),
        ], limit=1)
        if not alert:
            alert = self.env["crm.cognitive.alert"].create({
                "name": _("Riesgo comercial: %s") % self.name,
                "profile_id": self.id,
                "partner_id": self.partner_id.id,
                "lead_id": self.lead_id.id,
                "user_id": self.user_id.id or self.env.user.id,
                "alert_type": "churn_risk",
                "priority": "high" if self.risk_score >= 60 else "medium",
                "description": self.explanation,
                "recommended_action": self.next_best_action,
                "company_id": self.company_id.id,
            })
        return alert.action_open()

    def action_create_activity(self):
        self.ensure_one()
        target = self.lead_id or self.partner_id
        if not target:
            raise UserError(_("Asigna un cliente u oportunidad antes de crear una actividad."))
        return target.activity_schedule(
            "mail.mail_activity_data_todo",
            summary=_("Seguimiento CRM Cognitivo"),
            note=self.next_best_action or _("Revisar perfil cognitivo."),
            user_id=self.user_id.id or self.env.user.id,
        )

    def action_send_email_to_customer(self):
        raise UserError(_("El envio revisable de correos se ampliara en la siguiente fase."))

    @api.model
    def cron_recalculate_cognitive_profiles(self):
        profiles = self.search([("active", "=", True)])
        _logger.info("Recalculando %s perfiles cognitivos", len(profiles))
        profiles._compute_scores()
        for profile in profiles.filtered(lambda item: item.risk_score >= 60):
            profile.action_create_alert()
        return True
