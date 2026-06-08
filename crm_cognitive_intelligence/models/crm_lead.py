from odoo import _, fields, models


class CrmLead(models.Model):
    _inherit = "crm.lead"

    cognitive_profile_ids = fields.One2many("crm.cognitive.profile", "lead_id", string="Perfiles cognitivos")
    cognitive_profile_count = fields.Integer(compute="_compute_cognitive_profile_count")

    def _compute_cognitive_profile_count(self):
        for lead in self:
            lead.cognitive_profile_count = len(lead.cognitive_profile_ids)

    def action_view_cognitive_profile(self):
        self.ensure_one()
        profile = self.env["crm.cognitive.profile"].search([("lead_id", "=", self.id)], limit=1)
        if not profile:
            profile = self.env["crm.cognitive.profile"].create({
                "name": self.display_name,
                "lead_id": self.id,
                "partner_id": self.partner_id.id,
                "user_id": self.user_id.id,
                "team_id": self.team_id.id,
                "company_id": self.company_id.id or self.env.company.id,
            })
        return {
            "type": "ir.actions.act_window",
            "name": _("Perfil cognitivo"),
            "res_model": "crm.cognitive.profile",
            "view_mode": "form",
            "res_id": profile.id,
        }

    def action_recalculate_cognitive_profile(self):
        action = self.action_view_cognitive_profile()
        self.env["crm.cognitive.profile"].browse(action["res_id"]).action_recalculate_profile()
        return action
