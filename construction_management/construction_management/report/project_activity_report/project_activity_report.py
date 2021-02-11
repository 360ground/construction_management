# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	
	data = []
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
			AND `tabActivity Planning`.`name` = plan) / 
			(SELECT COUNT(*) 
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date AND `tabDaily Entry`.`project` = %(project)s 
			AND `tabActivity Planning`.`name` = plan) ,

			`daily_load`,

			`contract_quantity`-
			(SELECT SUM(`tabActivity Entry`.`amout`)
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date AND `tabDaily Entry`.`project` = %(project)s 
			AND `tabActivity Planning`.`name` = plan),

			`contract_amount`*
			(SELECT SUM(`tabActivity Entry`.`amout`)
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date AND `tabDaily Entry`.`project` = %(project)s 
			AND `tabActivity Planning`.`name` = plan) /
			`contract_quantity`,


			(SELECT SUM((`tabDesignation`.`salary`/30) * `tabManpower Activity Planning`.`qty`)
			FROM `tabManpower Activity Planning`
			INNER JOIN `tabDesignation` ON `tabDesignation`.`name` = `tabManpower Activity Planning`.`role`
			INNER JOIN `tabActivity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			WHERE `tabDaily Entry`.`date` = report_date AND `tabDaily Entry`.`project` = %(project)s),
			
			'0',
			'0',
			'0',
			'0'	

		FROM `tabDaily Entry` 
		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
		INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
		INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
		WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s AND `tabDaily Entry`.`project` = %(project)s
		""", {"start_date" : filters.start_date, "end_date" : filters.end_date, "project" : filters.project})



	col = ["Date", "Planning", "Activity", "Unit", "Rate", "Contract Amt", "Contract Qty", "Planned Amt", "Done Qty", "Daily Load Avg", "Daily Load", "Remaining Qty", "Income", "Expense", "Planned time & cost", "Current time & cost", "Expected(Remaining) time & cost", "Efficency rating"]
	return col, data
