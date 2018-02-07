# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	
	data = []

	daily_entry = frappe.db.get("Daily Entry", {"date": filters.start_date, "project": filters.project}, as_dict=True)

	# daily_entry = frappe.db.sql("SELECT * FROM `Daily Entry` WHERE 'date'  between 'filters.start_date' and 'filters.end_date'  and 'project' =  'filters.project'", as_dict=True )
	# `daily_load`*`daily_load`/(DATEDIFF(%(end_date)s, %(start_date)s))
	# columns = ["Date", "Activity",	"Unit",	"Rate", "Contract Qty", "Planned Qty", "Done Qty", "Planned Amount", "Done Amount", "Daily Load Average",	"Remaining Amount", "Evalutaion"]

	data = frappe.db.sql("""
		SELECT `tabDaily Entry`.`date` as report_date, `tabActivity Planning`.`name` as plan, `tabActivity Item`.`activity`, `tabActivity Item`.`unit`, 
		`tabActivity Item`.`unit_rate`, `contract_amount`, `contract_quantity`,
			((SELECT COUNT(*) 
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date AND `tabDaily Entry`.`project` = %(project)s 
			AND `tabActivity Planning`.`name` = plan) * `daily_load`), 
			`tabActivity Entry`.`amout`,
			(SELECT SUM(`tabActivity Entry`.`amout`)
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date AND `tabDaily Entry`.`project` = %(project)s 
			AND `tabActivity Planning`.`name` = plan) / (SELECT COUNT(*) 
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date AND `tabDaily Entry`.`project` = %(project)s 
			AND `tabActivity Planning`.`name` = plan) ,
			`daily_load`
		FROM `tabActivity Entry` 
		INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
		INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
		INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
		WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s AND `tabDaily Entry`.`project` = %(project)s
		""", {"start_date" : filters.start_date, "end_date" : filters.end_date, "project" : filters.project})


	income_data  = frappe.db.sql("""
		SELECT `contract_amount` - 
			((SELECT COUNT(*) 
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date AND `tabDaily Entry`.`project` = %(project)s 
			AND `tabActivity Planning`.`name` = plan) * `daily_load`), 
			`tabActivity Entry`.`amout`,
			(SELECT SUM(`tabActivity Entry`.`amout`)
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date AND `tabDaily Entry`.`project` = %(project)s 
			AND `tabActivity Planning`.`name` = plan) / (SELECT COUNT(*) 
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date AND `tabDaily Entry`.`project` = %(project)s 
			AND `tabActivity Planning`.`name` = plan) ,
			`daily_load`
		FROM `tabActivity Entry` 
		INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
		INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
		INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
		WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s AND `tabDaily Entry`.`project` = %(project)s
		""", {"start_date" : filters.start_date, "end_date" : filters.end_date, "project" : filters.project})

	newcol = ["Date", "Planning", "Activity", "Unit", "Rate", "Contract Amount", "Contract Quantity", "Planned Ammount", "Done Amount", "Daily Load Average", "Planned Load", ]
	return newcol, data
