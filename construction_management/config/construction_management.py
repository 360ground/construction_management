
from __future__ import unicode_literals
from frappe import _


def get_data():
	return [
		{
			"label": _("Operation"),
			"items": [
				{
					"type": "doctype",
					"name": "Construction Project",
					"label": _("Project")
				},
				{
					"type": "doctype",
					"name": "Activity Series",
					"label": _("Series")
				},
				{
					"type": "doctype",
					"name": "Activity Item Group",
					"label": _("Activity Group")
				},
				{
					"type": "doctype",
					"name": "Activity Item",
					"label": _("Activity")
				}
			]
		},
		{
			"label": _("Report Section"),
			"items": [
				{
					"type": "report",
					"name": "Equipment Allocation",
					"doctype": "Equipment Movement",
					"is_query_report": True,
					"label": _("Equipment Allocation")
				},
				{
					"type": "report",
					"name": "Equipment Allocation Project",
					"doctype": "Equipment Movement",
					"is_query_report": True,
					"label": _("Equipment Allocation Project")
				},
				{
					"type": "report",
					"name": "Equipment Report",
					"doctype": "Equipment Movement",
					"is_query_report": True,
					"label": _("Equipment Report")
				},
				{
					"type": "report",
					"name": "Overall Equipment Report",
					"doctype": "Equipment Movement",
					"is_query_report": True,
					"label": _("Overall Equipment Report")
				},
				{
					"type": "report",
					"name": "Fuel Report",
					"doctype": "Material Log",
					"is_query_report": True,
					"label": _("Fuel Report")
				},
				{
					"type": "report",
					"name": "Project Activity Report",
					"doctype": "Dailly Entry",
					"is_query_report": True,
					"label": _("Project Activity Report")
				},
				{
					"type": "report",
					"name": "Maintenance Report",
					"doctype": "Activity Planning",
					"is_query_report": True,
					"label": _("Maintenance Report")
				},
				{
					"type": "report",
					"name": "Expense and Income Report",
					"doctype": "Dailly Entry",
					"is_query_report": True,
					"label": _("Expense and Income Report")
				},
				{
					"type": "report",
					"name": "Tyres Report",
					"doctype": "Dailly Entry",
					"is_query_report": True,
					"label": _("Tyres Report")
				},
				{
					"type": "report",
					"name": "Driver History",
					"doctype": "Equipment Movement",
					"is_query_report": True,
					"label": _("Driver History")
				},
				{
					"type": "report",
					"name": "HR Report",
					"doctype": "HR Log",
					"is_query_report": True,
					"label": _("HR Report")
				},
				{
					"type": "report",
					"name": "Activity Vs Resource",
					"doctype": "Dailly Entry",
					"is_query_report": True,
					"label": _("Activity Vs Resource")
				},
				{
					"type": "report",
					"name": "Material Direct Cost Report",
					"doctype": "Activity Planning",
					"is_query_report": True,
					"label": _("Material Direct Cost Report")
				},
				{
					"type": "report",
					"name": "HR Direct Cost Report",
					"doctype": "Activity Planning",
					"is_query_report": True,
					"label": _("HR Direct Cost Report")
				},
				{
					"type": "report",
					"name": "Project Financial Information",
					"doctype": "Construction Project",
					"is_query_report": True,
					"label": _("Project Financial Information")
				},

			]
		},
		{
			"label": _("Human Resource"),
			"items": [
				{
					"type": "doctype",
					"name": "Manpower",
					"label": _("Manpower Request"),
				},
				{
					"type": "doctype",
					"name": "Man Power Transfer",
					"label": _("Man Power Transfer"),
				},
			]
		},
		{
			"label": _("Equipment Profile"),
			"items": [
				{
					"type": "doctype",
					"name": "Equipment Profile",
					"label": _("Equipment Profile"),
				},
				{
					"type": "doctype",
					"name": "Fuel",
					"label": _("Fuel"),
				},
				{
					"type": "doctype",
					"name": "Fuel Type",
					"label": _("Fuel Type"),
				},

				{
					"type": "doctype",
					"name": "Model",
					"label": _("Model"),
				},
				{
					"type": "doctype",
					"name": "Type",
					"label": _("Type"),
				},
				{
					"type": "doctype",
					"name": "Maker",
					"label": _("Maker"),
				},
				{
					"type": "doctype",
					"name": "Steering",
					"label": _("Steering"),
				},
				{
					"type": "doctype",
					"name": "Tyres",
					"label": _("Tyres"),
				},
				{
					"type": "doctype",
					"name": "Brake",
					"label": _("Horse Power"),
				}



				# {
				# 	"type": "doctype",
				# 	"name": "Equipment Request",
				# 	"label": _("Equipment Request"),
				# },
				# {
				# 	"type": "doctype",
				# 	"name": "Equipment Lease",
				# 	"label": _("Equipment Lease"),
				# },
				# {
				# 	"type": "doctype",
				# 	"name": "Equipment Transportation",
				# 	"label": _("Transportation Request"),
				# },
				# {
				# 	"type": "doctype",
				# 	"name": "Construction Delivery Note",
				# 	"label": _("Construction Delivery Note"),
				# },
				# {
				# 	"type": "doctype",
				# 	"name": "Contract",
				# 	"label": _("Contract"),
				# },
				# {
				# 	"type": "doctype",
				# 	"name": "Equipment Acceptance",
				# 	"label": _("Equipment Acceptance"),
				# }

			]
		},

		{
			"label": _("Equipment "),
			"items": [
				{
					"type": "doctype",
					"name": "Equipment Request",
					"label": _("Equipment Request"),
				},
				{
					"type": "doctype",
					"name": "Equipment Lease",
					"label": _("Equipment Lease"),
				},
				{
					"type": "doctype",
					"name": "Equipment Transportation",
					"label": _("Transportation Request"),
				},
				{
					"type": "doctype",
					"name": "Construction Delivery Note",
					"label": _("Construction Delivery Note"),
				},
				{
					"type": "doctype",
					"name": "Contract",
					"label": _("Contract"),
				},
				{
					"type": "doctype",
					"name": "Equipment Acceptance",
					"label": _("Equipment Acceptance"),
				},
				{
					"type": "doctype",
					"name": "Equipment Contract",
					"label": _("Equipment Contract"),
				},
				{
					"type": "doctype",
					"name": "Equipment Movement",
					"label": _("Equipment Movement"),
				}
			]
		},

		{
			"label": _("Maintenance"),
			"items": [
				{
					"type": "doctype",
					"name": "Repair Request",
					"label": _("Repair Request"),
				},
				{
					"type": "doctype",
					"name": "Sparepart Request",
					"label": _("Sparepart Request"),
				},
			]
		},
		{
			"label": _("Material & Stock"),
			"items": []
		},

		{
			"label": _("Bidding"),
			"items": [
				{
					"type": "doctype",
					"name": "Bid Opportunity",
					"label": _("Bid Opportunity"),
				},
				{
					"type": "doctype",
					"name": "Site Visit Guide",
					"label": _("Site Visit Guide"),
					"hide_count": True
				},
				{
					"type": "doctype",
					"name": "Bid Preparation Activities",
					"label": _("Bid Preparation Activities"),
				},
				{
					"type": "doctype",
					"name": "Technical Evaluation Checklist",
					"label": _("Technical Evaluation Checklist"),
					"hide_count": True
				},
				{
					"type": "doctype",
					"name": "Financial Evaluation Checklist",
					"label": _("Financial Evaluation Checklist"),
					"hide_count": True
				},
			]
		},
		{
			"label": _("Contract & Claim"),
			"items": [
				{
					"type": "doctype",
					"name": "Claim",
					"label": _("Claim"),
				},
				{
					"type": "doctype",
					"name": "Contractual Matter",
					"label": _("Contractual Matter"),
				},
			]
		},


	]
