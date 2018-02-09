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
			"fieldname":"activity_planning",
			"label":__("Activity"),
			"fieldtype": "Link",
			"options": "Activity Planning"
		},
	]
}
