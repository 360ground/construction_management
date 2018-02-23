// Copyright (c) 2017, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Activity Planning', {
	refresh: function(frm) {

	}
});


frappe.ui.form.on("Activity Planning", {
  working_days: function(frm) {
  	var working_days = frm.doc.working_days;
  	var contract_quantity = frm.doc.contract_quantity;

  	if((typeof working_days !== 'undefined') && (typeof contract_quantity !== 'undefined')) {
		  var daily_load = Number(contract_quantity)/Number(working_days)
		  frm.set_value('daily_load',  daily_load);
		  refresh_field('daily_load');
  	}
  }
});

frappe.ui.form.on("Activity Planning", {
  contract_quantity: function(frm) {
	var working_days = frm.doc.working_days;
  var contract_quantity = frm.doc.contract_quantity;
  var unit_rate = frm.doc.unit_rate;

  	if((typeof working_days !== 'undefined') && (typeof contract_quantity !== 'undefined')) {
		  var daily_load = Number(contract_quantity)/Number(working_days)
		  frm.set_value('daily_load',  daily_load);
		  refresh_field('daily_load');
  	}

    if((typeof unit_rate !== 'undefined') && (typeof contract_quantity !== 'undefined')) {
      var contract_amount = Number(contract_quantity)*Number(unit_rate)
      frm.set_value('contract_amount',  contract_amount);
      refresh_field('contract_amount');
    }
    
  }
});


frappe.ui.form.on("Activity Planning", {
  unit_rate: function(frm) {
  var unit_rate = frm.doc.unit_rate;
  var contract_quantity = frm.doc.contract_quantity;

    if((typeof unit_rate !== 'undefined') && (typeof contract_quantity !== 'undefined')) {
      var contract_amount = Number(contract_quantity)*Number(unit_rate)
      frm.set_value('contract_amount',  contract_amount);
      refresh_field('contract_amount');
    }
  }
});

frappe.ui.form.on("Equipment Activity Planning", "hour", function(frm,cdt,cdn) {
    var d = locals[cdt][cdn];
    var hour = d["hour"];
    var working_days = frm.doc.working_days;
    var daily_work_hour = frm.doc.daily_work_hour;
    var daily_equipment_hour = hour/working_days;

    frappe.model.set_value(d.doctype, d.name, "daily_load", daily_equipment_hour);
});

// frappe.ui.form.on("Manpower Activity Planning", "onload", function(frm) {
//     console.log("Project "+frm.doc.project);
//     frm.fields_dict.items.grid.get_field('role').get_query =
//       function() {
//         return {
//           filters: {
//             "parent": "Hawassa"
//           }
//         }
//       }
// });





