# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	
	data = []
	data = frappe.db.sql("""
		SELECT `tabItem`.`item_name`, `tabItem`.`stock_uom`, 
		FORMAT(`tabMaterial Activity Planning`.`qty`, 0), FORMAT(`tabItem`.`standard_rate`, 2), 
		FORMAT(`tabMaterial Activity Planning`.`qty` * `tabItem`.`standard_rate`, 2)

		FROM `tabActivity Planning` 
		INNER JOIN `tabMaterial Activity Planning` ON `tabMaterial Activity Planning`.`parent` = `tabActivity Planning`.`name`
		INNER JOIN `tabItem` ON `tabItem`.`name` = `tabMaterial Activity Planning`.`type`
		WHERE `tabActivity Planning`.`project` = %(project)s AND `tabActivity Planning`.`name` = %(activity_planning)s
		""", {"project" : filters.project, "activity_planning": filters.activity_planning})

	col = ["Type", "Unit", "Qty",  "Rate", "Cost" ]

	add_total_row(data, col)
	return col, data



def add_total_row(result, columns, meta = None):
	total_row = [""]*len(columns)
	has_percent = []
	for i, col in enumerate(columns):
		fieldtype, options = None, None
		if isinstance(col, basestring):
			if meta:
				field = meta.get_field(col)
				if field:
					fieldtype = meta.get_field(col).fieldtype
			else:
				col = col.split(":")
				if len(col) > 1:
					fieldtype = col[1]
					if "/" in fieldtype:
						fieldtype, options = fieldtype.split("/")
		else:
			fieldtype = col.get("fieldtype")
			options = col.get("options")