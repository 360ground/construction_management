// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Equipment Profile', 'model',
	function (frm) {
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

                frappe.call({
                    "method": "frappe.client.get",
                    args: {
                        doctype: "Tyres",
                        name: data.message.tyres
                    },
                    callback: function (data3) {
                        frappe.model.set_value(
                            frm.doctype,
                            frm.docname, "tyres",
                            data3.message.tyres
                        )
                    }
                })

				frappe.model.set_value(
					frm.doctype,
					frm.docname, "engine",
					data.message.engine_description
				)

				frappe.model.set_value(
					frm.doctype,
					frm.docname, "maker",
					data.message.maker
				)

				frappe.model.set_value(
					frm.doctype,
					frm.docname, "transmission",
					data.message.transmission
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
					frm.docname, "carriage_internal_dimensions",
					data.message.carriage_internal_dimensions
				)
                //
				// frappe.model.set_value(
				// 	frm.doctype,
				// 	frm.docname, "steel_thickness_of_carriage",
				// 	data.message.steel_thickness_of_carriage
				// )
                //
				// frappe.model.set_value(
				// 	frm.doctype,
				// 	frm.docname, "hydraulic_lift_of_carriage",
				// 	data.message.hydraulic_lift_of_carriage
				// )
                //
				// frappe.model.set_value(
				// 	frm.doctype,
				// 	frm.docname, "fuel_tank",
				// 	data.message.fuel_tank
				// )


			}
		})
	});

frappe.ui.form.on('Equipment Profile', {
        refresh: function (frm) {
        	console.log(frm.doc.plate)
            cur_frm.call({
				method: "get_all_equipment_log",
				doc: cur_frm.doc,
				args: {
					plate: frm.doc.plate
				},
                callback: function (data) {
					console.log(data.message)
                }
            })
		}
    }
);
