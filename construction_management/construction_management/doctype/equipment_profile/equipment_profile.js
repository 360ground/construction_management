// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Equipment Profile', 'model', 
	function(frm) {
		frappe.call({
            "method": "frappe.client.get",
            args: {
                doctype: "Model",
                name: frm.doc.model
            },
            callback: function (data) {

				frappe.call({
					"method": "frappe.client.get",
					args: {
						doctype: "Maker",
						name: data.message.maker
					},
					callback: function (data1) {
						frappe.model.set_value(
							frm.doctype,
							frm.docname, "maker",
							data1.message.brand
						)
					}
				})

				frappe.call({
					"method": "frappe.client.get",
					args: {
						doctype: "Type",
						name: data.message.equipment_type
					},
					callback: function (data2) {
						frappe.model.set_value(
							frm.doctype,
							frm.docname, "equipment_type",
							data2.message.type
						)
					}
				})

				frappe.call({
					"method": "frappe.client.get",
					args: {
						doctype: "Steering",
						name: data.message.steering
					},
					callback: function (data2) {
						frappe.model.set_value(
							frm.doctype,
							frm.docname, "steering",
							data2.message.steering
						)
					}
				})
					
				frappe.model.set_value(
					frm.doctype,
                    frm.docname, "engine",
					data.message.model_name
				)
				frappe.model.set_value(
					frm.doctype,
                    frm.docname, "steering",
					data.message.steering.steering
				)
				frappe.model.set_value(
					frm.doctype,
                    frm.docname, "cab",
					data.message.cab
				)
				frappe.model.set_value(
					frm.doctype,
                    frm.docname, "brake",
					data.message.brake
				)
				frappe.model.set_value(
					frm.doctype,
                    frm.docname, "transmission",
					data.message.transmission
				)
			}
	})
});
