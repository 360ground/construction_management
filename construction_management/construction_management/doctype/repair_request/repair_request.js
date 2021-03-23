// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Repair Request', {
	refresh: function (frm) {

	}
});

cur_frm.set_query("data_1", "tyre_replacement_table", function (cur_frm, cdt, cdn) {
	var d = locals[cdt][cdn];
	// console.log(cur_frm.tyre_replacement_table)
	return {
		filters: {
			'item_group': 'Tyres',
		}
	}
})

cur_frm.set_query("activity", "tyre_replacement_table", function (cur_frm, cdt, cdn) {
	var d = locals[cdt][cdn];
	console.log( cur_frm)
	return {
		filters: {
			'project': cur_frm.project_name,
		}
	}
})

cur_frm.set_query("previous_serial_number", "tyre_replacement_table", function (cur_frm, cdt, cdn) {
	var d = locals[cdt][cdn];
	var obj = cur_frm.tyre_replacement_table;
	var result = Object.keys(obj).map(function (key) {
		return [Number(key), obj[key]];
	});
	for (var i = 0; i < result.length - 1; i++) {

		console.log(result[i][1].parent)
	}
	return {
		// int = cur_frm.tyre_replacement_table.length()
		// for (int i = 0; i < cur_frm.tyre_replacement_table.length();)

		filters: {
			'parent': result[i][1].parent,
		}
	}

})

calculate_total_cost = function (doc) {
	doc.cost_total_13 = Number(Number(doc.activity_cost) + Number(doc.sparepart_cost));
}
calculate_activity_cost = function (doc) {
	doc.activity_cost = Number(doc.activity_cost);
	console.log("Calculating Activity cost")
	var activites = doc.table_7 || [];
	console.log(activites);
	doc.activity_cost = 0.0;
	for (var i = 0; i < activites.length; i++) {
		var activity_cost = Number(activites[i].maintenance_cost);
		doc.activity_cost += activity_cost;
		console.log("hello");
	}
	doc.activity_cost = Number(doc.activity_cost);
	refresh_field('activity_cost');
}
calculate_sparepart_cost = function (doc) {
	var measurements = doc.table_9 || [];
	//	console.log(measurements);
	doc.sparepart_cost = 0.0;
	for (var i = 0; i < measurements.length; i++) {
		sparepart_cost = measurements[i].cost * measurements[i].qty;
		doc.sparepart_cost += sparepart_cost;
		//console.log("hello");
	}
	refresh_field('sparepart_cost');
}

cur_frm.cscript.validate = function (doc, dt, dn) {
	calculate_sparepart_cost(doc);
	calculate_activity_cost(doc);
	calculate_total_cost(doc);

}


frappe.ui.form.on("Repair Request", {
	refresh: function (frm) {

		frm.add_custom_button(__("Open"), function () {
			document_status = "open";
			cur_frm.set_df_property("field_name", "read_only", 1);
			cur_frm.set_value('document_status', document_status);
			console.log(cur_frm.doc.document_status);



		}, __("Status"));


		frm.add_custom_button(__("on repair"), function () {
			document_status = "on repair";
			cur_frm.set_df_property("field_name", "read_only", 1);
			cur_frm.set_value('document_status', document_status);
			console.log(cur_frm.doc.document_status);




		}, __("Status"));

		frm.add_custom_button(__("Repaired"), function () {
			document_status = "repaired";
			cur_frm.set_df_property("field_name", "read_only", 1);
			cur_frm.set_value('document_status', document_status);
			console.log(cur_frm.doc.document_status);




		}, __("Status"));

		frm.add_custom_button(__("Pending"), function () {
			document_status = "pending";
			cur_frm.set_df_property("field_name", "read_only", 1);
			cur_frm.set_value('document_status', document_status);
			console.log(cur_frm.doc.document_status);




		}, __("Status"));

		frm.add_custom_button(__("Stuck"), function () {
			document_status = "stuck";
			cur_frm.set_df_property("field_name", "read_only", 1);
			cur_frm.set_value('document_status', document_status);
			console.log(cur_frm.doc.document_status);




		}, __("Status"));



	}


});

frappe.ui.form.on("Tyre Replacement", "odometer_engine_reading", function (frm, cdt, cdn) {
	var d = locals[cdt][cdn];
	var cur_reading = d["odometer_engine_reading"];
	var pre_reading = d["previous_reading"];
	console.log(cur_reading);
	console.log(pre_reading);
	if (d["tyre_type"] == "Replacement Tyre") {
		var duration = cur_reading - pre_reading;
		frappe.model.set_value(d.doctype, d.name, "previous_tyre_used_for", duration);
	}
});
