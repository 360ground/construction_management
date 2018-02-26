// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Repair Request', {
	refresh: function(frm) {

	}
});




calculate_total_cost = function(doc) {
	var measurements = doc.table_9 || [];
	console.log(measurements);
	doc.cost_total_13 = 0.0;
	for(var i=0;i<measurements.length;i++) {
		cost_total_13 = measurements[i].cost;
		doc.cost_total_13 += cost_total_13;
		console.log("hello");
	}
	refresh_field('cost_total_13');
}

cur_frm.cscript.validate = function(doc, dt, dn) {
	calculate_total_cost(doc);
}


