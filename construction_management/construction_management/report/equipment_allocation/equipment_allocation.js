// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Equipment Allocation"] = {
	"filters": [{
				"fieldname":"equipment_type",
				"label": __("Equipment Type"),
				"fieldtype": "Link",
				"options": "Type",
			},
			{
	       "fieldname":"date",
	       "label": __("Date"),
	       "fieldtype": "Date",
	       "default": new Date()
			},
			{
				"fieldname":"project",
				"label":__("Project"),
				"fieldtype": "Link",
				"options": "Construction Project"
			}
	]
}
