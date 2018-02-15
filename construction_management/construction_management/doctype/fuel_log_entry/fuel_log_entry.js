// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Fuel Log Entry', {
	validate: function(frm) {
			alert("validate method called");
	}
});


frappe.ui.form.on("Fuel Log Entry", "on_submit", function(frm, cdt, cdn) {
   alert("On submit");
})
