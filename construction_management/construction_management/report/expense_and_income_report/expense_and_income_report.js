// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Expense and Income Report"] = {
	"filters": [
		{
			"fieldname":"project",
			"label":__("Project"),
			"fieldtype": "Link",
			"options": "Construction Project",
			"default": frappe.defaults.get_user_default("project")
		},
		{
			"fieldname":"name",
			"label":__("Activity Planning"),
			"fieldtype": "Link",
			"options": "Activity Planning",
			"default": frappe.defaults.get_user_default("CMEmployee")
		},
	

		// {
		// 	"fieldname":"plate_number",
		// 	"label":__("Plate"),
		// 	"fieldtype": "Data",
		// 	"options": "Equipment Profile"
		// }
	]
}
