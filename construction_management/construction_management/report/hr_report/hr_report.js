// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["HR Report"] = {
	"filters": [
		{
			"fieldname":"project",
			"label":__("Project"),
			"fieldtype": "Link",
			"options": "Construction Project",
			"default": frappe.defaults.get_user_default("project")
		},
		{
			"fieldname":"activity",
			"label":__("Activity Planning"),
			"fieldtype": "Link",
			"options": "Activity Planning",
			"default": frappe.defaults.get_user_default("Activity Planning")
		},
		{
            "fieldname":"start_date",
            "label": __("Start Date"),
            "fieldtype": "Date",
            "default": new Date(new Date().getTime()-1000*60*60*24*7)
		},
		{
            "fieldname":"end_date",
            "label": __("End Date"),
            "fieldtype": "Date",
            "default": new Date()
		},
	]
}
