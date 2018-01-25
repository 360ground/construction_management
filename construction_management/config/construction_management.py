
from __future__ import unicode_literals
from frappe import _

def get_data():
	return [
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
					"label":_("Technical Evaluation Checklist"),
					"hide_count": True
				},
				{
					"type": "doctype",
					"name": "Financial Evaluation Checklist",
					"label":_("Financial Evaluation Checklist"),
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
			"label": _("Equipment"),
			"items": [
				{
					"type": "doctype",
					"name": "Equipment Profile",
					"label": _("Equipment Profile"),
				},
				{
					"type": "doctype",
					"name": "Model",
					"label": _("Model"),
				},
				{
					"type": "doctype",
					"name": "New Equipment Request",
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
                                        "label": _("Brake"),
                                },
				{
                                        "type": "doctype",
                                        "name": "Contract",
                                        "label": _("Contract"),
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
			"label": _("Operation"),
			"items": [
				{
					"type": "doctype",
					"name": "Equipment Report",
					"label": _("Equipment Report"),
				},
				{
					"type": "doctype",
					"name": "Daily Purchase Report",
					"label": _("Daily Purchase Report"),
				},
			]
		},
	]

