# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	
	data = []
	data = frappe.db.sql("""
		SELECT `tabActivity Planning`.`name` as plan, `tabActivity Item`.`activity`, `tabActivity Item`.`unit`, 
		`tabActivity Item`.`unit_rate`, `contract_quantity`,
			((SELECT COUNT(*) 
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s AND `tabDaily Entry`.`project` = %(project)s 
			AND `tabActivity Planning`.`name` = plan) * `daily_load`), 

			(SELECT SUM(`tabActivity Entry`.`amout`)
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s AND `tabDaily Entry`.`project` = %(project)s 
			AND `tabActivity Planning`.`name` = plan),

			(SELECT SUM(`qty`) 
			FROM `tabManpower Activity Planning`
			WHERE `tabManpower Activity Planning`.`parent`=plan),

			(SELECT COUNT(*) 
			FROM `tabMaterial Activity Planning`
			WHERE `tabMaterial Activity Planning`.`parent`=plan)

		FROM `tabActivity Planning` 
		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
		INNER JOIN `tabManpower Activity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
		INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
		INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
		WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s AND `tabDaily Entry`.`project` = %(project)s
		GROUP BY `tabActivity Planning`.`name`
		""", {"start_date" : filters.start_date, "end_date" : filters.end_date, "project" : filters.project})

	newcol = ["Planning", "Activity", "Unit", "Rate",  "Contract Qty", "Planned", "Done Qty", "Man Power", "Materials", "Activity Cost", ]
	return newcol, data
