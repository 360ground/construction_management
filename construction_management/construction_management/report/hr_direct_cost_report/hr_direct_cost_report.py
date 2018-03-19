# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):


	project = ""
	activity = ""

	if(filters.get("start_date")):
		start_date = filters.get("start_date");
	
	if(filters.get("activty")):
		start_date = filters.get("activity");


	
	data = []

	if(project!=""):
		data = frappe.db.sql("""
			SELECT `tabActivity Planning`.`name` AS `plan`, `tabDesignation`.`name` AS `des`, `tabManpower Activity Planning`.`qty`,
			(SELECT IFNULL(SUM( 
				CASE 
					WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
						(`tabHuman Resource Request`.`monthly_salary`/30)
					ELSE 
						`tabHuman Resource Request`.`daily_payment`
				END), 0) AS hr_cost
			FROM `tabManpower Activity Planning`
			INNER JOIN `tabActivity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabHuman Resource Request` ON `tabActivity Planning`.`project` = `tabHuman Resource Request`.`parent`
			WHERE `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')) ,

			(SELECT IFNULL(SUM( 
				CASE 
					WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
						(`tabHuman Resource Request`.`monthly_salary`/30) * `tabManpower Activity Planning`.`qty`
					ELSE 
						`tabHuman Resource Request`.`daily_payment` * `tabManpower Activity Planning`.`qty`
				END), 0) AS hr_cost
			FROM `tabManpower Activity Planning`
			INNER JOIN `tabActivity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabHuman Resource Request` ON `tabActivity Planning`.`project` = `tabHuman Resource Request`.`parent`
			WHERE `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')) ,

			(SELECT COUNT(*) 
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`project` = %(project)s AND `tabActivity Planning`.`name` = `plan`),

			((SELECT IFNULL(SUM( 
				CASE 
					WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
						(`tabHuman Resource Request`.`monthly_salary`/30) * `tabManpower Activity Planning`.`qty`
					ELSE 
						`tabHuman Resource Request`.`daily_payment` * `tabManpower Activity Planning`.`qty`
				END), 0) AS hr_cost
			FROM `tabManpower Activity Planning`
			INNER JOIN `tabActivity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabHuman Resource Request` ON `tabActivity Planning`.`project` = `tabHuman Resource Request`.`parent`
			WHERE `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')) *
			(SELECT COUNT(*) 
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`project` = %(project)s AND `tabActivity Planning`.`name` = `plan` AND `tabDesignation`.`name` = `des`))
				
			FROM `tabActivity Planning` 
			INNER JOIN `tabManpower Activity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
			INNER JOIN `tabHuman Resource Request` ON `tabManpower Activity Planning`.`role` = `tabHuman Resource Request`.`name`
			INNER JOIN `tabDesignation` ON `tabDesignation`.`name` = `tabHuman Resource Request`.`designation` 
			WHERE `tabActivity Planning`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '') AND `tabActivity Planning`.`name` = IFNULL(%(activity_planning)s,  `tabDaily Entry`.`project` LIKE ''))
			""", {"project" : filters.project, "activity_planning": filters.activity_planning})

		col = ["Plan", "Title", "Qty", "Cost Perperson", "Daily Rate", "Work Days", "Total Cost" ]

	else :
		data = frappe.db.sql("""
			SELECT `tabActivity Planning`.`name` AS `plan`, `tabActivity Planning`.`project`, SUM(`tabManpower Activity Planning`.`qty`),
			AVG(SELECT IFNULL(SUM( 
				CASE 
					WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
						(`tabHuman Resource Request`.`monthly_salary`/30)
					ELSE 
						`tabHuman Resource Request`.`daily_payment`
				END), 0) AS hr_cost
			FROM `tabManpower Activity Planning`
			INNER JOIN `tabActivity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabHuman Resource Request` ON `tabActivity Planning`.`project` = `tabHuman Resource Request`.`parent`
			WHERE `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')) ,

			AVG(SELECT IFNULL(SUM( 
				CASE 
					WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
						(`tabHuman Resource Request`.`monthly_salary`/30) * `tabManpower Activity Planning`.`qty`
					ELSE 
						`tabHuman Resource Request`.`daily_payment` * `tabManpower Activity Planning`.`qty`
				END), 0) AS hr_cost
			FROM `tabManpower Activity Planning`
			INNER JOIN `tabActivity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabHuman Resource Request` ON `tabActivity Planning`.`project` = `tabHuman Resource Request`.`parent`
			WHERE `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')) ,

			COUNT((SELECT COUNT(*) 
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`project` = %(project)s AND `tabActivity Planning`.`name` = `plan`),

			SUM((SELECT IFNULL(SUM( 
				CASE 
					WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
						(`tabHuman Resource Request`.`monthly_salary`/30) * `tabManpower Activity Planning`.`qty`
					ELSE 
						`tabHuman Resource Request`.`daily_payment` * `tabManpower Activity Planning`.`qty`
				END), 0) AS hr_cost
			FROM `tabManpower Activity Planning`
			INNER JOIN `tabActivity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabHuman Resource Request` ON `tabActivity Planning`.`project` = `tabHuman Resource Request`.`parent`
			WHERE `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')) *
			(SELECT COUNT(*) 
			FROM `tabDaily Entry`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
			WHERE `tabDaily Entry`.`project` = %(project)s AND `tabActivity Planning`.`name` = `plan` AND `tabDesignation`.`name` = `des`))
				
			FROM `tabActivity Planning` 
			INNER JOIN `tabManpower Activity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
			INNER JOIN `tabHuman Resource Request` ON `tabManpower Activity Planning`.`role` = `tabHuman Resource Request`.`name`
			INNER JOIN `tabDesignation` ON `tabDesignation`.`name` = `tabHuman Resource Request`.`designation` 
			WHERE `tabActivity Planning`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '') AND `tabActivity Planning`.`name` = IFNULL(%(activity_planning)s,  `tabDaily Entry`.`project` LIKE '')
			""", {"project" : filters.project, "activity_planning": filters.activity_planning})

		col = ["Plan", "Project", "Qty", "Cost Perperson", "Daily Rate", "Work Days", "Total Cost" ]
		return col, data

