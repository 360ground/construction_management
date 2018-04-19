// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt
populate_activites = function(frm, callback) {
	var activities = frm.doc.activities || [];
	if( typeof activities !== 'undefined' && activities !== null && activities.length > 0 ) {
		return false;
	}
	frappe.call({
		method: 'frappe.client.get_list',
		args: {
			'doctype': 'Financial Evaluation Activity Task',
			'fields': [ 'name' ] 
		},
		callback: function(r) {
			var activityTaskEntries = r.message;
			for(var iii = 0; iii < activityTaskEntries.length; iii++) {
				var _activity = frm.add_child("activities");
				_activity.task = activityTaskEntries[iii].name;
			}
			callback();
		}
	});
};

frappe.ui.form.on('Financial Evaluation Checklist', {
	refresh: function(frm) {
		populate_activites(frm, function() {
			refresh_field('activities');
		});
	}
});
