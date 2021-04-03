// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Maintenance Report"] = {
	"filters": [
		{
			"fieldname":"project",
			"label":__("Project"),
			"fieldtype": "Link",
			"options": "Construction Project",
			"default": frappe.defaults.get_user_default("project")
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
		},
		{
			"fieldname":"from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.add_months(frappe.datetime.get_today(), -2),
			"reqd": 1
		},
		{
			"fieldname":"to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.add_months(frappe.datetime.get_today(),2),
			"reqd": 1
		}
	]
}
