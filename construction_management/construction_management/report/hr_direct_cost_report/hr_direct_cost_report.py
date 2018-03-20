# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):


	project = ""
	activity_planning = ""

	if(filters.get("project")):
		project = filters.get("project");
	
	if(filters.get("activty")):
		activity_planning = filters.get("activity_planning");


	
	data = []

	data = frappe.db.sql("""
		SELECT `tabActivity Planning`.`name` AS `plan`, `tabHR Log`.`date` AS report_date ,`tabDesignation`.`name` AS `des`, `tabHR Log Entry`.`qty`,
		(SELECT IFNULL(SUM(
			CASE 
				WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
					(`tabHuman Resource Request`.`monthly_salary`/30)
				ELSE 
					`tabHuman Resource Request`.`daily_payment`
			END), 0) AS hr_count
		FROM `tabHR Log Entry`
		INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
		INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
		INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`name`
		WHERE `tabHR Log`.`date` = report_date AND `tabHR Log`.`project` = IFNULL(%(project)s,  `tabHR Log`.`project` LIKE '')) ,

		(SELECT COUNT( DISTINCT `tabHR Log`.`date`)
		FROM `tabHR Log Entry`
		INNER JOIN `tabHR Log` ON `tabHR Log`.`name` = `tabHR Log Entry`.`parent`
		WHERE `tabHR Log`.`project` = IFNULL(%(project)s,  `tabHR Log`.`project` LIKE '') AND `tabHR Log Entry`.`activity` = `plan`),

		(SELECT IFNULL(SUM( 
			CASE 
				WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
					(`tabHuman Resource Request`.`monthly_salary`/30) * `tabHR Log Entry`.`qty`
				ELSE 
					`tabHuman Resource Request`.`daily_payment` * `tabHR Log Entry`.`qty`
			END), 0) AS hr_cost
		FROM `tabHR Log Entry`
		INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
		INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
		INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`name`
		WHERE `tabHR Log`.`date` = report_date AND `tabHR Log`.`project` = IFNULL(%(project)s,  `tabHR Log`.`project` LIKE ''))
			
		FROM `tabHR Log Entry`
		INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
		INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
		INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`name`
		INNER JOIN `tabDesignation` ON `tabHuman Resource Request`.`designation` = `tabDesignation`.`name`
		WHERE `tabHR Log`.`project` = IFNULL(%(project)s,  `tabHR Log`.`project` LIKE '')
		""", {"project" : filters.project, "activity_planning": filters.activity_planning})

	col = ["Plan", "Date", "Title", "Qty", "Daily Cost Perperson", "Work Days", "Total Cost" ]

	return col, data