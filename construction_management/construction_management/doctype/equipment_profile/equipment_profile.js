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
					"method": ".client.get",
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
					frm.docname, "equipment_type",
					data.message.equipment_type
				)

				frappe.model.set_value(
					frm.doctype,
					frm.docname, "engine",
					data.message.engine_description
				)


				frappe.model.set_value(
					frm.doctype,
					frm.docname, "model_name",
					data.message.model_name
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
					frm.docname, "rim_tyres",
					data.message.tyres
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

				frappe.model.set_value(
					frm.doctype,
					frm.docname, "steel_thickness_of_carriage",
					data.message.steel_thickness_of_carriage
				)

				frappe.model.set_value(
					frm.doctype,
					frm.docname, "hydraulic_lift_of_carriage",
					data.message.hydraulic_lift_of_carriage
				)

				frappe.model.set_value(
					frm.doctype,
					frm.docname, "fuel_tank",
					data.message.fuel_tank
				)

				
			}
		})
	});

// frappe.ui.form.on("DocTypeB", "Trigger", function(frm) {
//     frappe.model.with_doc("DocTypeA", frm.doc.trigger, function() {
//         var tabletransfer= frappe.model.get_doc("DocTypeA", frm.doc.Trigger)
//         $.each(qmtable.ChildTableA, function(index, row){
//             d = frm.add_child("ChildTableB");
//             d.field1 = row.fielda;
//             d.field2 = row.fieldb;
//             cur_frm.refresh_field("ChildTableB");
//         });
//     })
// });

// frappe.ui.form.on("Equipment Profile", reload {
//     "onload": function(frm) {
//         frappe.model.with_doc("Repair Request", frm.doc.plate, function() {
// 			var tabletransfer= frappe.model.get_doc("Repair Request", frm.doc.plate);
// 			console.log(tabletransfer);
// 			console.log("i am");
//             $.each(tabletransfer.table_9, function(index, row){
				
//                 d = frm.add_child("items");
//                 d.code = row.item_code;
//                 d.name1 = row.item_name;
// 		    d.uom = row.stock_uom;
//                 d.qty = row.qty;
//                 frm.refresh_field("maintenance_history");
//             });
//         });
//     }
// });