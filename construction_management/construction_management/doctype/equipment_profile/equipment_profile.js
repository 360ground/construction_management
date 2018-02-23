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
					data.message.steering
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

	frappe.ui.form.on('Equipment Profile',{
		refresh: function(frm){
			table_fetch_mov(frm);
			table_fetch_maintenanace(frm);
		}
	});

	

	function table_fetch_mov(frm){
		//get all equipment movement
		frappe.call({
			method: 'frappe.client.get_list',
			args:{
				doctype: "Equipment Movement",
				"fields": "driver, project, date",
				filters:{
					plate: cur_frm.doc.plate
				},
				fieldname: ["plate","project","status", "driver","date", "location", "remark"]
			},
			callback: function(data) {
				console.log(data);

                if (data.message) {
					frm.clear_table("driver_history");

					$.each(data.message, function(i, d){
						var c = frm.add_child("driver_history");
						c.driver = data.message[i].driver;
						c.project = data.message[i].project;
						c.start_end_date = data.message[i].date;
						c.cost = 1222;  //place holder value will be changed
						c.note = "note"; //place holder value will be changed
					})
                    
				}

				refresh_field("driver_history");
				frm.layout.refresh_sections();
				

				
			}
		});
	}

	// function table_fetch_maintenanace(frm){
	// 	//get all maintenanace module
	// 	frappe.call({
	// 		method: 'frappe.client.get_list',
	// 		args:{
	// 			doctype: "Equipment Movement",
	// 			"fields": "driver, project, date",
	// 			filters:{
	// 				plate: cur_frm.doc.plate
	// 			},
	// 			fieldname: ["plate","project","status", "driver","date", "location", "remark"]
	// 		},
	// 		callback: function(data) {
	// 			console.log(data);

    //             if (data.message) {
	// 				frm.clear_table("driver_history");

	// 				$.each(data.message, function(i, d){
	// 					var c = frm.add_child("driver_history");
	// 					c.driver = data.message[i].driver;
	// 					c.project = data.message[i].project;
	// 					c.start_end_date = data.message[i].date;
	// 					c.cost = 1222;  //place holder value will be changed
	// 					c.note = "note"; //place holder value will be changed
	// 				})
                    
	// 			}

	// 			refresh_field("driver_history");
	// 			frm.layout.refresh_sections();
				

				
	// 		}
	// 	});
	// }

