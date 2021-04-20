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
frappe.listview_settings['Activity Planning'].refresh = function (frm) {

	function add_button(name, type, action, wrapper_class=".page-actions") {
		const button = document.createElement("button");
		button.classList.add("btn", "btn-" + type, "btn-sm", "ml-2");
		button.innerHTML = name;
		button.onclick = action;
		document.querySelector(wrapper_class).prepend(button);
	}
	add_button("Do", "default", function() {
		frappe.confirm("Are you sure you know what you're doing?", function (){
			frappe.call({
					method: "construction_management.construction_management.doctype.activity_planning.tempimport", // place doc here
					callback: function (data) {
						frappe.msgprint(data.message)
					}
				}
			)
		}, function () {

		})
	})
}