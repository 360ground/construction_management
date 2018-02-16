// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Model', 'maker',
	function(frm) {
		frappe.call({
            "method": "frappe.client.get",
            args: {
                doctype: "Maker",
                name: frm.doc.maker
            },
            callback: function (data) {
                frappe.model.set_value(
					frm.doctype,
                    frm.docname, "photo",
					data.message.logo
				)
            }
	})
});
