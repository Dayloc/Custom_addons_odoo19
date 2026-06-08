from odoo import fields, models


class CrmCognitiveHistory(models.Model):
    _name = "crm.cognitive.history"
    _description = "Historial Cognitivo CRM"
    _order = "date desc, id desc"

    profile_id = fields.Many2one("crm.cognitive.profile", required=True, ondelete="cascade")
    old_risk_score = fields.Integer()
    new_risk_score = fields.Integer()
    old_category = fields.Char()
    new_category = fields.Char()
    change_reason = fields.Text()
    date = fields.Datetime(default=fields.Datetime.now, required=True)
    company_id = fields.Many2one(related="profile_id.company_id", store=True)
