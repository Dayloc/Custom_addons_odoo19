/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

class CrmCognitiveDashboard extends Component {
    static template = "crm_cognitive_intelligence.CognitiveDashboard";

    setup() {
        this.rpc = useService("rpc");
        this.action = useService("action");
        this.notification = useService("notification");
        this.state = useState({
            loading: true,
            data: {
                kpis: {},
                alerts_by_priority: {},
                risk_customers: [],
                recommended_opportunities: [],
                active_alerts: [],
                recommended_actions: [],
            },
        });
        onWillStart(() => this.loadData());
    }

    async loadData() {
        this.state.loading = true;
        this.state.data = await this.rpc("/crm_cognitive/dashboard/data", {});
        this.state.loading = false;
    }

    async recalculate(profileId) {
        await this.rpc("/crm_cognitive/profile/recalculate", { profile_id: profileId });
        this.notification.add("Perfil recalculado", { type: "success" });
        await this.loadData();
    }

    async resolveAlert(alertId) {
        await this.rpc("/crm_cognitive/alert/resolve", { alert_id: alertId });
        this.notification.add("Alerta resuelta", { type: "success" });
        await this.loadData();
    }

    async createActivity(profileId) {
        await this.rpc("/crm_cognitive/profile/create_activity", { profile_id: profileId });
        this.notification.add("Actividad creada", { type: "success" });
    }

    openProfiles() {
        this.action.doAction("crm_cognitive_intelligence.action_crm_cognitive_profile");
    }

    openAlerts() {
        this.action.doAction("crm_cognitive_intelligence.action_crm_cognitive_alert");
    }
}

registry.category("actions").add("crm_cognitive_intelligence.dashboard", CrmCognitiveDashboard);
