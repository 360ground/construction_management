// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Fuel Report"] = {
	"filters": [
{
			"fieldname":"equipment",
			"label":__("Equipment"),
			"fieldtype": "Link",
			"options": "Equipment Profile"
		},
		{
            "fieldname":"fuel_type",
            "label": __("Fuel Type"),
            "fieldtype": "Link",
            "options": "Fuel Type"
		},
		{
            "fieldname":"plate",
            "label": __("Plate"),
            "fieldtype": "Link",
            "options": "Equipment Profile"
            },
            {
                  "fieldname":"ownership",
                  "label": __("Ownership"),
                  "fieldtype": "Select",
                  "options": "Own\nRent"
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
		}
	]
}
