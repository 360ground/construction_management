// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Material Direct Cost Report"] = {
	"filters": [
		{
			"fieldname":"project",
			"label":__("Project"),
			"fieldtype": "Link",
			"options": "Construction Project",
			"default": frappe.defaults.get_user_default("project")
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
		{
			"fieldname":"activity_planning",
			"label":__("Activity"),
			"fieldtype": "Link",
			"options": "Activity Planning"
		},
		{
			"fieldname":"material",
			"label":__("Material Type"),
			"fieldtype": "Link",
			"options": "Item"
		},
	]
}
