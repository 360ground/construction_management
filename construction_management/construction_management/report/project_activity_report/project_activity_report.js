// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */
frappe.query_reports["Project Activity Report"] = {
		"filters": [
			{
				"fieldname":"project",
				"label":__("Project"),
				"fieldtype": "Link",
				"options": "Construction Project",
				"default": frappe.defaults.get_user_default("project")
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
			},
			{
				"fieldname":"series",
				"label":__("Activity Series"),
				"fieldtype": "Link",
				"options": "Activity Series"
			},
			{
				"fieldname":"activity_group",
				"label":__("Activity Group"),
				"fieldtype": "Link",
				"options": "Activity Group"
			},
			{
				"fieldname":"show_dates",
				"label":__("Show Dates"),
				"fieldtype": "Check"
			},
		],
		"formatter": function(value, row, column, data, default_formatter) {
			if (data && column.fieldname=="planning") {
				column.is_tree = true;
			}

			value = default_formatter(value, row, column, data);


			return value;
		},
		"tree": true,
		"initial_depth":100
	}
