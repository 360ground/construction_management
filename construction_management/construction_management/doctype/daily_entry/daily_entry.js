// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Daily Entry', {
	refresh: function(frm) {

	}
});

	cur_frm.set_query("activity", "activities", function(cur_frm, cdt, cdn) {
		var d = locals[cdt][cdn];
		// console.log( cur_frm.project)
		return {
		  filters: {
			'project': cur_frm.project,
		  }
		}
	  })

