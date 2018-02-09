// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Equipment Allocation Project"] = {
	"filters": [
		{
			"fieldname":"project",
			"label":__("Project"),
			"fieldtype": "Link",
			"options": "Construction Project",
			"default": frappe.defaults.get_user_default("project")
		},
		{
			 "fieldname":"equipment_type",
			 "label": __("Equipment Type"),
			 "fieldtype": "Link",
			 "options": "Type",
		},
	]
}
