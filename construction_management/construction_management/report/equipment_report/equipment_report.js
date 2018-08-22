// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Equipment Report"] = {
	"filters": [
    {
            "fieldname":"project",
            "label": __("Project"),
            "fieldtype": "Link",
            "options": "Construction Project"
		},
		{
            "fieldname":"activity",
            "label": __("Activity"),
            "fieldtype": "Link",
            "options": "Activity Planning"
		},
		{
            "fieldname":"equipment",
            "label": __("Equipment"),
            "fieldtype": "Link",
            "options": "Equipment Contract Table"
		}
	]
}

