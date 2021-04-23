frappe.views.calendar["Activity Planning"] = {
	field_map: {
		"start": "start_date",
		"end": "end_date",
		"id": "name",
		"title": "activity_description",
		"allDay": "allDay",
		"progress": "progress",
		"dependencies": "dependencies"
	},
	gantt: true,
	filters: [
		{
			"fieldtype": "Link",
			"fieldname": "project",
			"options": "Project",
			"label": __("Project")
		}
	],
	get_events_method: "construction_management.construction_management.doctype.activity_planning.activity_planning.get_events"
}
