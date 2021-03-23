// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Contractual Matter', {
	refresh: function(frm) {
		frm.toggle_display("client", true);
		frm.toggle_display("consultant", true);
	
	}
});

frappe.ui.form.on('Contractual Matter',{
	source: function(frm){
		if(frm.doc.source === "Source Client"){
			frm.toggle_display("client", true);
			frm.toggle_display("consultant", false);
		}  else{
			frm.toggle_display("client", false);
			frm.toggle_display("consultant", true);
		}
	}
});



// if (cur_frm.doc.docstatus === "0"){
// 	table_fetch_mov(frm);
// 	table_fetch_maintenanace(frm);
// 	table_fetch_log(frm);
	
// }