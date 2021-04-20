// Copyright (c) 2016, Zoorya Technologies and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Progress Report"] = {
	"filters": [

	],
	"formatter": function (value, row, column, data, default_formatter) {
		if (data && column.fieldname == "planning") {
			column.is_tree = true;
		}
		value = default_formatter(value, row, column, data);

		if (data && data.is_group) {
			value = $(`<span>${value}</span>`);

			var $value = $(value).css("font-weight", "bold");
			if (data.warn_if_negative && data[column.fieldname] < 0) {
				$value.addClass("text-danger");
			}

			value = $value.wrap("<p></p>").parent().html();
		}

		return value;
	},
	"tree": true,
	"name_field": "planning",
	"initial_depth": 100
};
