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

		(SELECT IFNULL(SUM( 
			CASE 
				WHEN 	(`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
						(`tabHuman Resource Request`.`monthly_salary`/30) * `tabManpower Activity Planning`.`qty` *
						(SELECT COUNT(*) 
						FROM `tabDaily Entry`
						INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
						INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
						INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
						WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s AND `tabDaily Entry`.`project` = %(project)s 
						AND `tabActivity Planning`.`name` = plan)
				ELSE 
						`tabHuman Resource Request`.`daily_payment` * `tabManpower Activity Planning`.`qty` *
						(SELECT COUNT(*) 
						FROM `tabDaily Entry`
						INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
						INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
						INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
						WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s AND `tabDaily Entry`.`project` = %(project)s 
						AND `tabActivity Planning`.`name` = plan)

			END), 0) AS hr_cost
			FROM `tabManpower Activity Planning`
			INNER JOIN `tabActivity Planning` ON `tabManpower Activity Planning`.`parent` = `tabActivity Planning`.`name`
			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
			INNER JOIN `tabHuman Resource Request` ON `tabActivity Planning`.`project` = `tabHuman Resource Request`.`parent`
			WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s AND `tabDaily Entry`.`project` = %(project)s) +

			(SELECT IFNULL(SUM(
				CASE
			    	WHEN `tabEquipment Profile`.`owner` = "Beaka" THEN 
			    		(`tabEquipment Cost Entry`.`total_cost_hr` * HOUR(TIMEDIFF(`end_time`, `start_time`))) +
			    		(`range` / `tabEquipment Cost Entry`.`std_fuel_consumption`) +
			    		(`tabEquipment Cost Entry`.`overhead_cost` * HOUR(TIMEDIFF(`end_time`, `start_time`)))
			    	ELSE 
			    		((`tabSupplier Quotation Table`.`total_cost_hr` -  
			    		(`tabSupplier Quotation Table`.`total_cost_hr` * `tabSupplier Quotation Table`.`discount`/100)) *
			    		HOUR(TIMEDIFF(`end_time`, `start_time`))) +
			    		(`range` / `tabSupplier Quotation Table`.`std_fuel_consumption`)
				END) , 0) AS equipment_cost
			FROM `tabEquipment Log`
			LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
			LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
			LEFT JOIN `tabSupplier Quotation Table` ON `tabSupplier Quotation Table`.`equipment` = `tabEquipment Profile`.`name`
			LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
			LEFT JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabEquipment Log Entry Planned`.`activity_planning`
			WHERE `tabEquipment Cost Entry`.`date` = (SELECT `date` FROM `tabEquipment Cost Entry` WHERE `date`<= report_date ORDER BY `date` DESC LIMIT 1)
			AND `tabEquipment Log Entry Planned`.`activity_planning` = plan
			AND `tabEquipment Log`.`report_date` = report_date)

		
		FROM `tabActivity Planning` 
		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
		INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
		INNER JOIN `tabDaily Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
		WHERE `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s AND `tabDaily Entry`.`project` = %(project)s
		GROUP BY `tabActivity Planning`.`name`
		""", {"start_date" : filters.start_date, "end_date" : filters.end_date, "project" : filters.project})

	col = ["Planning", "Activity", "Unit", "Rate",  "Contract Qty", "Planned", "Done Qty", "Activity Cost", ]
	return col, data
