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
		computeOverheadCost(frm)
		calculateTotal(frm)
		frappe.validated = true;
	},
	refresh: function(frm) {
		computeOverheadCost(frm)
		calculateTotal(frm)
	},
	ttl_qty: function(frm){
		calculateTotal(frm)
	},
	unit_rate: function(frm){
		calculateTotal(frm)
	}
});


function computeOverheadCost(frm){
	console.log("checkup")
	let total = 0;
	(frm.doc.overhead_standard||[]).map(costing=>{
		total += (costing.amount||0)
	})
	frm.set_value("total_overhead_standard", total);
}


frappe.ui.form.on("Overhead Cost", {
	amount: function (frm) {
		computeOverheadCost(frm)
	},
	refresh:function (frm) {
		computeOverheadCost(frm)
	},
	onload:function (frm) {
		computeOverheadCost(frm)
	}
})
