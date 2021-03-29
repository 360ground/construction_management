// Copyright (c) 2021, Zoorya Technologies and contributors
// For license information, please see license.txt

function setFullName(frm) {
	if ((frm.doc.first_name || "").length > 0) {
		if ((frm.doc.last_name || "").length > 0) {
			frm.set_value("employee_name", frm.doc.first_name + " " + frm.doc.last_name)
		}
	}
}

frappe.ui.form.on('CMEmployee', {
	first_name: function (frm) {
		setFullName(frm)
	},
	last_name: function (frm) {
		setFullName(frm)
	}
});
