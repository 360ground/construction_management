// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Repair Request', {
	refresh: function (frm) {

	}
});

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

function calculate_total_cost (doc) {
	doc.cost_total = Number(Number(doc.activity_cost) + Number(doc.sparepart_cost) + Number(doc.tyre_cost));
	refresh_field('cost_total');
}
function calculate_activity_cost (doc) {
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
function calculate_sparepart_cost (doc) {
	var measurements = doc.table_9 || [];
	//	console.log(measurements);
	doc.sparepart_cost = 0.0;
	for (var i = 0; i < measurements.length; i++) {
		var sparepart_cost = measurements[i].cost * measurements[i].qty;
		doc.sparepart_cost += sparepart_cost;
		//console.log("hello");
	}
	refresh_field('sparepart_cost');
}

function tyre_replacement_cost(doc) {
	var measurements = doc.tyre_replacement_table || [];
	//	console.log(measurements);
	doc.tyre_cost = 0.0;
	for (var i = 0; i < measurements.length; i++) {
		var tyre_cost = Number(measurements[i].cost);
		doc.tyre_cost += tyre_cost;
		//console.log("hello");
	}
	refresh_field('tyre_cost');
}

function updateprice(doc) {
	console.log(doc)
	calculate_sparepart_cost(doc);
	calculate_activity_cost(doc);
	tyre_replacement_cost(doc);
	calculate_total_cost(doc);
}


frappe.ui.form.on("Tyre Replacement", "cost", function (frm, cdt, cdn) {
	updateprice(cur_frm.doc)
})

frappe.ui.form.on("Spare part and Lubricant Used", "qty", function (frm, cdt, cdn) {
	updateprice(cur_frm.doc)
})

frappe.ui.form.on("Spare part and Lubricant Used", "cost", function (frm, cdt, cdn) {
	updateprice(cur_frm.doc)
})

frappe.ui.form.on("Maintenance Activity", "maintenance_cost", function (frm, cdt, cdn) {
	updateprice(cur_frm.doc)
})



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
