// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

function calculateTotal(frm){
	if((frm.doc.unit_rate||"")!=""){
		if((frm.doc.ttl_qty||"")!=""){
			frm.set_value("amount", frm.doc.ttl_qty * frm.doc.unit_rate)
			refresh_field("amount");
		}
	}
}


frappe.ui.form.on('Activity Item', {
	validate: function(frm){
		calculateTotal(frm)
		frappe.validated = true;
	},
	refresh: function(frm) {
		calculateTotal(frm)
	},
	ttl_qty: function(frm){
		calculateTotal(frm)
	},
	unit_rate: function(frm){
		calculateTotal(frm)
	},
});
