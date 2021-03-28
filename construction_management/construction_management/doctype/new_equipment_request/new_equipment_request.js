// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('New Equipment Request', 'equipment_type',
	function (frm) {
		if ((frm.doc.equipment_type || "").length > 0) {
			frappe.call({
			"method": "frappe.client.get",
			args: {
				doctype: "Equipment Profile",
				name: frm.doc.equipment_type
			},
			callback: function (data) {

				frappe.model.set_value(
					frm.doctype,
					frm.docname, "eq_engine",
					data.message.engine
				)
				frappe.model.set_value(
					frm.doctype,
					frm.docname, "eq_brand",
					data.message.maker
				)
				frappe.model.set_value(
					frm.doctype,
					frm.docname, "pro_year",
					data.message.production_year
				)
				frappe.model.set_value(
					frm.doctype,
					frm.docname, "eq_image2",
					data.message.photo
				)
			   }
		    })
		}

		
		
	});

