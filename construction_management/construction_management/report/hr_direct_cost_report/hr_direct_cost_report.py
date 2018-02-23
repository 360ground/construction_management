# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	
	data = []

	data = frappe.db.sql("""
		SELECT `tabActivity Planning`.`name` AS `plan`, `tabDesignation`.`name` AS `des`, `tabManpower Activity Planning`.`qty`,
		(SELECT SUM(`tabDesignation`.`salary`/30)
		FROM `tabManpower Activity Planning`
		INNER JOIN `tabDesignation` ON `tabDesignation`.`name` = `tabManpower Activity Planning`.`role`
		INNER JOIN `tabActivity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
		INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
		WHERE `tabDaily Entry`.`project` = %(project)s AND `tabDesignation`.`name` = `des`) ,

		(SELECT SUM((`tabDesignation`.`salary`/30) * `tabManpower Activity Planning`.`qty`)
		FROM `tabManpower Activity Planning`
		INNER JOIN `tabDesignation` ON `tabDesignation`.`name` = `tabManpower Activity Planning`.`role`
		INNER JOIN `tabActivity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
		INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
		WHERE `tabDaily Entry`.`project` = %(project)s AND `tabDesignation`.`name` = `des`) ,

		(SELECT COUNT(*) 
		FROM `tabDaily Entry`
		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
		INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
		INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
		WHERE `tabDaily Entry`.`project` = %(project)s AND `tabActivity Planning`.`name` = `plan`),

		((SELECT SUM((`tabDesignation`.`salary`/30) * `tabManpower Activity Planning`.`qty`)
		FROM `tabManpower Activity Planning`
		INNER JOIN `tabDesignation` ON `tabDesignation`.`name` = `tabManpower Activity Planning`.`role`
		INNER JOIN `tabActivity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
		INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
		WHERE `tabDaily Entry`.`project` = %(project)s AND `tabDesignation`.`name` = `des`) *
		(SELECT COUNT(*) 
		FROM `tabDaily Entry`
		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
		INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
		INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
		WHERE `tabDaily Entry`.`project` = %(project)s AND `tabActivity Planning`.`name` = `plan` AND `tabDesignation`.`name` = `des`))


		FROM `tabActivity Planning` 
		INNER JOIN `tabManpower Activity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
		INNER JOIN `tabDesignation` ON `tabDesignation`.`name` = `tabManpower Activity Planning`.`role` 
		WHERE `tabActivity Planning`.`project` = %(project)s AND `tabActivity Planning`.`name` = %(activity_planning)s
		""", {"project" : filters.project, "activity_planning": filters.activity_planning})

	col = ["Plan", "Title", "Qty", "Cost Perperson", "Daily Rate", "Work Days", "Total Cost" ]

	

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