// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Equipment Log', {
	refresh:function(frm){
		frm.toggle_display("machine_entry_planned", false);
		frm.toggle_display("machine_planned_activity", false);
		frm.toggle_display("machine_entry_unplanned", false);
		frm.toggle_display("machine_unplanned_activity", false);
	}
})

frappe.ui.form.on('Equipment Log', {
	equipment:function(frm){
		frappe.call({
			method: "frappe.client.get_value",
			args:{
				doctype: "Equipment Movement",
				filters: {
					plate: frm.doc.equipment
				},
				fieldname: ["driver"]
			},
			callback: function(r){
				console.log(r);
				frm.set_value("driver", r.message.driver);
			}
		})
	}
})

frappe.ui.form.on('Equipment Log', {
	type: function(frm) {
			if(frm.doc.type === "Machine"){
				frm.toggle_display("equipment_entry_planned", false);
				frm.toggle_display("equipment_planned_activity", false);
				frm.toggle_display("equipment_entry_unplanned", false);
				frm.toggle_display("equipment_unplanned_activity", false);
				frm.toggle_display("equipment_status", false);
				frm.toggle_display("status_break", false);

				// Machine display toggle_display

				frm.toggle_display("machine_entry_planned", true);
				frm.toggle_display("machine_planned_activity", true);
				frm.toggle_display("machine_entry_unplanned", true);
				frm.toggle_display("machine_unplanned_activity", true);

			}else{
				frm.toggle_display("equipment_entry_planned", true);
				frm.toggle_display("equipment_planned_activity", true);
				frm.toggle_display("equipment_entry_unplanned", true);
				frm.toggle_display("equipment_unplanned_activity", true);
				frm.toggle_display("equipment_status", true);
				frm.toggle_display("status_break", true);

				// Machine display toggle_display

				frm.toggle_display("machine_entry_planned", false);
				frm.toggle_display("machine_planned_activity", false);
				frm.toggle_display("machine_entry_unplanned", false);
				frm.toggle_display("machine_unplanned_activity", false);
			}
	}
});
