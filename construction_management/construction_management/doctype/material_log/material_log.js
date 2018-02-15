// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Material Log', {
	validate: function(frm) {
		console.log(frm.doc.fuel_log_table[0].qty);
	}
});
