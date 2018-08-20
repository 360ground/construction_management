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
            "fieldtype": "Select",
            "options": "\nNaftha\nBenzene"
		},
		{
            "fieldname":"plate",
            "label": __("Plate"),
            "fieldtype": "Data"
		},
	]
}
