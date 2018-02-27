// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Equipment Request', {
	refresh: function(frm) {

	}
});

cur_frm.add_fetch("requested_by", "employee_name","full_name_1");
cur_frm.add_fetch("checked_by", "employee_name","full_name_2");
cur_frm.add_fetch("approved_by", "employee_name","full_name_3");