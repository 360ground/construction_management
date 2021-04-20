frappe.listview_settings['Activity Planning'] = {
	add_fields: ["project", "start_date",
		"end_date", "activity", "activity_description"],
	gantt_custom_popup_html: function(ganttobj, activity_planning) {
		var html = `<h5>${ganttobj.name}</h5>`;
		if(activity_planning.project) html += `<p>Project: ${activity_planning.project}</p>`;
		html += `<p>Progress: ${ganttobj.progress}</p>`;

		if(activity_planning._assign_list) {
			html += activity_planning._assign_list.reduce(
				(html, user) => html + frappe.avatar(user)
			, '');
		}

		return html;
	}

};

frappe.listview_settings['doctype_name'] = {
	refresh: function (frm) {
		frm.add_custom_button("Do", function(){
			frappe.confirm("Are you sure you know what you're doing?", function (){
				frappe.msgprint("Congradulations you're a developer now")
			}, function () {

			})
		}, "Okay");
	}
}