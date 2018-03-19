// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Daily Entry', {
	refresh: function(frm) {

	}
});


frappe.ui.form.on("Daily Entry",{
	date: function(frm) {
		// var date = frm.doc.date;

  //   	value = frappe.db.get_value("Activity Entry");
  //   	console.log(value);
  //   	$.each(value || [], function(i, v) {
  //   		frm.add_child("activities");
		// 	frappe.model.set_value(v.doctype, v.name, "activity", r.activity)
		// 	frappe.model.set_value(v.doctype, v.name, "activity_description", ractivity_description)
		// 	frappe.model.set_value(v.doctype, v.name, "amount", r.amount)
		// 	frappe.model.set_value(v.doctype, v.name, "unit", r.unit)
  //   		refresh_field("activities");
		// });

		
  //   	value =  frappe.call({
		// 	method: "frappe.db.sql",
		// 	doc: frm.doc,
		// 	args:{
		// 		query: "SELECT * FROM `tabActivity Planning`"
		// 	},
		// 	callback: function(r, rt) {
		// 		colnsole.log("Here");
		// 		frm.add_child("activities");
		// 		frm.refresh_field("activities");
		// 		frm.refresh_fields();

		// 		$(frm.fields_dict.payment_entries.wrapper).find("[data-fieldname=amount]").each(function(i,v){
		// 			if (i !=0){
		// 				$(v).addClass("text-right")
		// 			}
		// 		})
		// 	}
		// });
		
	
	}
});


// function add_child_position(doc,table_name,doctype,position){
//     if(position>doc[table_name].length){
//         var row = frappe.model.add_child(doc, doctype, table_name);
//         return row;
//     }
//     else if(position < doc[table_name][0].idx){
//         var row = frappe.model.add_child(doc, doctype, table_name);
//         row.idx = position;
//        return row;
//     }
//     else{
//         for(var curr_pos= position; curr_pos<doc[table_name].length; curr_pos++){
//             doc[table_name][curr_pos].idx+=1;
//         }
//         var row = frappe.model.add_child(doc, doctype, table_name);
//         row.idx = position;
//         return row;
//     }
// }