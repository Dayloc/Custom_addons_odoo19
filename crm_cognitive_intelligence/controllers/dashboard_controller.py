from odoo import http
from odoo.http import request


class CrmCognitiveDashboardController(http.Controller):
    @http.route("/crm_cognitive/dashboard/data", type="json", auth="user")
    def dashboard_data(self, **kwargs):
        profiles = request.env["crm.cognitive.profile"].search([])
        alerts = request.env["crm.cognitive.alert"].search([("state", "not in", ["resolved", "ignored"])])
        return {
            "kpis": {
                "profiles": len(profiles),
                "active_alerts": len(alerts),
                "high_risk": len(profiles.filtered(lambda p: p.risk_level in ["high", "critical"])),
                "high_potential": len(profiles.filtered(lambda p: p.commercial_category == "high_potential")),
            },
            "alerts_by_priority": {
                key: len(alerts.filtered(lambda a: a.priority == key))
                for key in ["low", "medium", "high", "critical"]
            },
            "risk_customers": [self._profile_payload(p) for p in profiles.filtered(lambda p: p.risk_score >= 60)[:8]],
            "recommended_opportunities": [
                self._profile_payload(p) for p in profiles.filtered(lambda p: p.purchase_score >= 60)[:8]
            ],
            "active_alerts": [self._alert_payload(a) for a in alerts[:10]],
            "score_evolution": [
                {"label": p.name, "risk": p.risk_score, "purchase": p.purchase_score}
                for p in profiles[:8]
            ],
            "salespeople_alerts": [],
            "recommended_actions": [
                {"label": p.name, "action": p.next_best_action}
                for p in profiles.filtered(lambda p: p.next_best_action)[:8]
            ],
        }

    @http.route("/crm_cognitive/profile/recalculate", type="json", auth="user")
    def recalculate_profile(self, profile_id, **kwargs):
        profile = request.env["crm.cognitive.profile"].browse(int(profile_id)).exists()
        if profile:
            profile.action_recalculate_profile()
        return {"ok": bool(profile)}

    @http.route("/crm_cognitive/alert/resolve", type="json", auth="user")
    def resolve_alert(self, alert_id, **kwargs):
        alert = request.env["crm.cognitive.alert"].browse(int(alert_id)).exists()
        if alert:
            alert.action_resolve()
        return {"ok": bool(alert)}

    @http.route("/crm_cognitive/profile/create_activity", type="json", auth="user")
    def create_activity(self, profile_id, **kwargs):
        profile = request.env["crm.cognitive.profile"].browse(int(profile_id)).exists()
        if profile:
            profile.action_create_activity()
        return {"ok": bool(profile)}

    @http.route("/crm_cognitive/profile/send_email", type="json", auth="user")
    def send_email(self, profile_id, **kwargs):
        profile = request.env["crm.cognitive.profile"].browse(int(profile_id)).exists()
        if profile:
            profile.action_send_email_to_customer()
        return {"ok": bool(profile)}

    @http.route("/crm_cognitive/profile/detail", type="json", auth="user")
    def profile_detail(self, profile_id, **kwargs):
        profile = request.env["crm.cognitive.profile"].browse(int(profile_id)).exists()
        return self._profile_payload(profile) if profile else {}

    def _profile_payload(self, profile):
        return {
            "id": profile.id,
            "name": profile.name,
            "partner": profile.partner_id.display_name,
            "lead": profile.lead_id.display_name,
            "salesperson": profile.user_id.display_name,
            "team": profile.team_id.display_name,
            "risk_score": profile.risk_score,
            "purchase_score": profile.purchase_score,
            "engagement_score": profile.engagement_score,
            "fatigue_score": profile.fatigue_score,
            "risk_level": profile.risk_level,
            "category": profile.commercial_category,
            "next_best_action": profile.next_best_action,
        }

    def _alert_payload(self, alert):
        return {
            "id": alert.id,
            "name": alert.name,
            "priority": alert.priority,
            "state": alert.state,
            "profile_id": alert.profile_id.id,
            "recommended_action": alert.recommended_action,
            "salesperson": alert.user_id.display_name,
        }
