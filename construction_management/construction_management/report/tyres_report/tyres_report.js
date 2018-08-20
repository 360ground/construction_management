// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Tyres Report"] = {
	"filters": [
		{
			"fieldname":"model",
			"label":__("Model"),
			"fieldtype": "Link",
			"options": "Model"
		},
		{
			"fieldname":"driver",
			"label":__("Driver"),
			"fieldtype": "Link",
			"options": "Employee",
			"default": frappe.defaults.get_user_default("Employee")
		},
	

		{
			"fieldname":"plate_number",
			"label":__("Plate"),
			"fieldtype": "Data",
			"options": "Equipment Profile"
		}
	]
}
