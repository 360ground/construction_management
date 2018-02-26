// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Driver History"] = {
	"filters": [
		{
			"fieldname":"project",
			"label":__("Project"),
			"fieldtype": "Link",
			"options": "Construction Project",
			"default": frappe.defaults.get_user_default("project")
		},
		{
			"fieldname":"status",
			"label":__("Status"),
			"fieldtype": "Select",
			"options": "Acceptance\nReturn"
		},
		{
			"fieldname":"date",
			"label":__("Date"),
			"fieldtype": "Date",
		},
	]
}
