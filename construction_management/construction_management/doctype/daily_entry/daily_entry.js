// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Daily Entry', {
	refresh: function (frm) {
		var total = 0;
		frm.doc.activities.map(v=>{
			total += v.amount||0;
		})
		frm.set_value("total",total)
	}
});

frappe.ui.form.on('Activity Entry', {
	amount: function (frm) {
		var total = 0;
		frm.doc.activities.map(v=>{
			total += v.amount||0;
		})
		frm.set_value("total",total)
		frm.refresh_field("total")
	}
});


frappe.ui.form.on('Daily Entry', 'onload', function (frm) {
	frm.set_value("date", frappe.datetime.add_days(frappe.datetime.nowdate(), 0));
})
cur_frm.set_query("activity", "activities", function (cur_frm, cdt, cdn) {
	var d = locals[cdt][cdn];
	// console.log( cur_frm.project)
	return {
		filters: {
			'project': cur_frm.project,
		}
	}
})