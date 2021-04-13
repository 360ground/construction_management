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
	],
	"formatter": function (value, row, columnDef, dataContext, default_formatter) {
		if (columnDef.df.fieldname == "group_name") {
			value = dataContext.group_name;
			columnDef.df.is_tree = true;
		}

		value = default_formatter(value, row, columnDef, dataContext, default_formatter);
		if (!dataContext.parent_account) {
			var $value = $(value).css("font-weight", "bold");
			if (dataContext.warn_if_negative && dataContext[columnDef.df.fieldname] < 0) {
				$value.addClass("text-danger");
			}

			value = $value.wrap("<p></p>").parent().html();
		}
		return value
	},
	"tree": true,
	"name_field": "name",
	"parent_field": "activity_group",
	"initial_depth": 1
}
