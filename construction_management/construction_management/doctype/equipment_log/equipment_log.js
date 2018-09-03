// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt


 frappe.ui.form.on('Equipment Status Entry', 'equipment_status_add', function(frm,cdt,cdn){
   var d = locals[cdt][cdn];
    /// var cur_start_time = d["start_time"];
  // console.log(cur_start_time);
   frappe.model.set_value(d.doctype, d.name, "duration", "0");
  // frappe.model.set_value(d.doctype, d.name, "end_time", "");
});

frappe.ui.form.on("Equipment Status Entry", "end_time", function(frm,cdt,cdn) {
    var d = locals[cdt][cdn];
	var cur_start_time = d["start_time"];
	var cur_end_time=d["end_time"];
	console.log(cur_start_time);
	console.log(cur_end_time);
	if((typeof cur_start_time !== 'undefined') && (typeof cur_end_time !== 'undefined')) {
	var time_diff = Math.abs(parseFloat(cur_end_time) - parseFloat(cur_start_time));
	console.log(time_diff)
	var durationC = Math.ceil(time_diff / (1000 * 3600 * 24));
	frappe.model.set_value(d.doctype, d.name, "duration", time_diff);
	}

});






frappe.ui.form.on('Equipment Log', {
	refresh:function(frm){
		frm.toggle_display("machine_entry_unplanned", false);
		frm.toggle_display("machine_unplanned_activity", false);
	
		frm.toggle_display("machine_entry_planned", false);
		frm.toggle_display("machine_planned_activity", false);
		frm.toggle_display("section_break2", false);
		frm.toggle_display("machine_status", false);
	}
})
frappe.ui.form.on("Equipment Log", "equipment_contract",
    function(frm) {

        frappe.call({
            "method": "frappe.client.get_list",
            args: {
                doctype: "Equipment Contract Table",
                fields :["equipment_profile"],
                filters :{
                  name: frm.doc.equipment_contract
                 }


            },
            callback: function (data) {
           // console.log(data.message[0].equipment_profile)
            frappe.model.set_value(frm.doctype,frm.docname, "equipment",data.message[0].equipment_profile);
            }
        })
    });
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
});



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
				frm.toggle_display("machine_total_planned", true);
				frm.toggle_display("machine_total_unplanned", true);
				frm.toggle_display("section_break2", true);
				frm.toggle_display("machine_status", true);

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
				frm.toggle_display("machine_total_planned", false);
				frm.toggle_display("machine_total_unplanned", false);
				frm.toggle_display("section_break2", false);
				frm.toggle_display("machine_status", false);
			}
	}
});

frappe.ui.form.on('Machine Log Entry Planned', {
	done_amount: function(frm) {
		var total = 0
		frm.doc.machine_entry_planned.forEach(function (m){
			total += parseInt(m.done_amount)
		})
		frm.set_value("machine_total_planned", total)
	}
});

frappe.ui.form.on('Machine Log Entry Unplanned', {
	done_amount: function(frm) {
		var total = 0
		frm.doc.machine_entry_unplanned.forEach(function (m){
			total += parseInt(m.done_amount)
		})
		frm.set_value("machine_total_unplanned", total)
	}
});
