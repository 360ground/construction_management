// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Equipment Movement', {
	refresh: function(frm) {

	}
});

frappe.ui.form.on('Equipment Movement', {
	plate: function(frm) {
		frappe.call({
			method: "frappe.client.get_value",
			args:{
				doctype: "Equipment Movement",
				filters: {
					plate: frm.doc.plate
				},
				fieldname: ["driver"]
			},
			callback: function(r){
				console.log(r);
				frm.set_value("driver", r.message.driver);
			}
		})
	}
});
