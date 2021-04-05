// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Overall Equipment Report"] = {
	"filters": [
        /*{
            "fieldname":"project",
            "label": __("Project"),
            "fieldtype": "Link",
            "options": "Construction Project"
		},*/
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
            "options": "Equipment Profile"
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
            "default": new Date(new Date().getTime()+1000*60*60*24*7)
		},

		{
            "fieldname":"fuel_type",
            "label": __("Fuel Type"),
            "fieldtype": "Link",
            "options": "Fuel Type"
		}



	]
}
