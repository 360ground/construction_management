# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
import erpnext
from frappe import _
from frappe.utils import flt,cstr
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations
import frappe.desk.reportview
from frappe.permissions import get_role_permissions

def execute(filters=None):
	columns, data = [], []
	columns=get_columns()

	data  = frappe.db.sql("""

		
		

		SELECT 
		`tabActivity Planning`.project as proj, `tabActivity Planning`.name  as plan, 
		
		ROUND(`tabActivity Planning`.`contract_amount`,2),
		 
		(
				
				
				
				(SELECT IFNULL((SELECT IFNULL(SUM( (`tabHuman Resource Request`.`monthly_salary`* `tabHR Log Entry`.`qty`) ), 0) AS hr_cost
				FROM `tabHR Log Entry`
				INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
				INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
				INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`designation`
				WHERE   `tabHR Log`.`project` = IFNULL(NULL,  `tabHR Log`.`project` LIKE '')
				And 
				`tabHuman Resource Request`.`parent` = IFNULL(%(project)s,  `tabHuman Resource Request`.`parent` LIKE '')
				AND `tabHuman Resource Request`.`parent` = `tabActivity Planning`.project
				AND `tabHR Log Entry`.`activity` = `tabActivity Planning`.name
				AND `tabHR Log`.`project`=	proj			
				GROUP BY `tabHuman Resource Request`.`parent`
				),0))
				
				
				+
				
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabEquipment Log Entry Planned`.`activity_planning` = plan 
				  ),0))
				
				+
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabEquipment Log Entry Unplanned` ON `tabEquipment Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabEquipment Log Entry Unplanned`.`activity` = plan 
				  ),0))
				+
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabMachine Log Entry Unplanned` ON `tabMachine Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabMachine Log Entry Unplanned`.`activity` = plan 
				 ),0))
				+
			
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabMachine Log Entry Planned` ON `tabMachine Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabMachine Log Entry Planned`.`activity_planning` = plan 
				  ),0))
+
				(SELECT IFNULL((SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabMaterial Log Entry`.`unit_price`), 0) AS material_cost
				FROM `tabMaterial Log Entry`
				INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
				WHERE `tabMaterial Log Entry`.`activity`= plan AND 
				`tabMaterial Log Entry`.`activity` = plan ),0))
				+
				(SELECT IFNULL((SELECT IFNULL(SUM(`tabFuel Log Entry`.`qty` * `tabFuel Log Entry`.`unit_price`), 0) AS fuel_cost
				FROM `tabFuel Log Entry`
				INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`
				WHERE `tabFuel Log Entry`.`activity`= plan AND 
				
				`tabFuel Log Entry`.`activity` = plan ),0))) as expense, 
		
		ROUND((
		
				(SELECT IFNULL((SELECT IFNULL(SUM( (`tabHuman Resource Request`.`monthly_salary`* `tabHR Log Entry`.`qty`) ), 0) AS hr_cost
				FROM `tabHR Log Entry`
				INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
				INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
				INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`designation`
				WHERE   `tabHR Log`.`project` = IFNULL(NULL,  `tabHR Log`.`project` LIKE '')
				And 
				`tabHuman Resource Request`.`parent` = IFNULL(%(project)s,  `tabHuman Resource Request`.`parent` LIKE '')
				AND `tabHuman Resource Request`.`parent` = `tabActivity Planning`.project
				AND `tabHR Log Entry`.`activity` = `tabActivity Planning`.name
				AND `tabHR Log`.`project`=	proj			
				GROUP BY `tabHuman Resource Request`.`parent`
				),0))
				+
				
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabEquipment Log Entry Planned`.`activity_planning` = plan 
				  ),0))
				
				+
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabEquipment Log Entry Unplanned` ON `tabEquipment Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabEquipment Log Entry Unplanned`.`activity` = plan 
				  ),0))
				+
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabMachine Log Entry Unplanned` ON `tabMachine Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabMachine Log Entry Unplanned`.`activity` = plan 
				 ),0))
				+
			
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabMachine Log Entry Planned` ON `tabMachine Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabMachine Log Entry Planned`.`activity_planning` = plan 
				  ),0))
+
				(SELECT IFNULL((SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabMaterial Log Entry`.`unit_price`), 0) AS material_cost
				FROM `tabMaterial Log Entry`
				INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
				WHERE `tabMaterial Log Entry`.`activity`= plan AND 
				`tabMaterial Log Entry`.`activity` = plan ),0))
				+
				(SELECT IFNULL((SELECT IFNULL(SUM(`tabFuel Log Entry`.`qty` * `tabFuel Log Entry`.`unit_price`), 0) AS fuel_cost
				FROM `tabFuel Log Entry`
				INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`
				WHERE `tabFuel Log Entry`.`activity`= plan AND 
				
				`tabFuel Log Entry`.`activity` = plan ),0))) * 0.125 ,2),
				((
				
				
				
				(SELECT IFNULL((SELECT IFNULL(SUM( (`tabHuman Resource Request`.`monthly_salary`* `tabHR Log Entry`.`qty`) ), 0) AS hr_cost
				FROM `tabHR Log Entry`
				INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
				INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
				INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`designation`
				WHERE   `tabHR Log`.`project` = IFNULL(NULL,  `tabHR Log`.`project` LIKE '')
				And 
				`tabHuman Resource Request`.`parent` = IFNULL(%(project)s,  `tabHuman Resource Request`.`parent` LIKE '')
				AND `tabHuman Resource Request`.`parent` = `tabActivity Planning`.project
				AND `tabHR Log Entry`.`activity` = `tabActivity Planning`.name
				AND `tabHR Log`.`project`=	proj			
				GROUP BY `tabHuman Resource Request`.`parent`
				),0))
				
				
				+
				
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabEquipment Log Entry Planned`.`activity_planning` = plan 
				  ),0))
				
				+
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabEquipment Log Entry Unplanned` ON `tabEquipment Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabEquipment Log Entry Unplanned`.`activity` = plan 
				  ),0))
				+
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabMachine Log Entry Unplanned` ON `tabMachine Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabMachine Log Entry Unplanned`.`activity` = plan 
				 ),0))
				+
			
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabMachine Log Entry Planned` ON `tabMachine Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabMachine Log Entry Planned`.`activity_planning` = plan 
				  ),0))
+
				(SELECT IFNULL((SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabMaterial Log Entry`.`unit_price`), 0) AS material_cost
				FROM `tabMaterial Log Entry`
				INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
				WHERE `tabMaterial Log Entry`.`activity`= plan AND 
				`tabMaterial Log Entry`.`activity` = plan ),0))
				+
				(SELECT IFNULL((SELECT IFNULL(SUM(`tabFuel Log Entry`.`qty` * `tabFuel Log Entry`.`unit_price`), 0) AS fuel_cost
				FROM `tabFuel Log Entry`
				INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`
				WHERE `tabFuel Log Entry`.`activity`= plan AND 
				
				`tabFuel Log Entry`.`activity` = plan ),0)))
				+
				(	ROUND((
		
				(SELECT IFNULL((SELECT IFNULL(SUM( (`tabHuman Resource Request`.`monthly_salary`* `tabHR Log Entry`.`qty`) ), 0) AS hr_cost
				FROM `tabHR Log Entry`
				INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
				INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
				INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`designation`
				WHERE   `tabHR Log`.`project` = IFNULL(NULL,  `tabHR Log`.`project` LIKE '')
				And 
				`tabHuman Resource Request`.`parent` = IFNULL(%(project)s,  `tabHuman Resource Request`.`parent` LIKE '')
				AND `tabHuman Resource Request`.`parent` = `tabActivity Planning`.project
				AND `tabHR Log Entry`.`activity` = `tabActivity Planning`.name
				AND `tabHR Log`.`project`=	proj			
				GROUP BY `tabHuman Resource Request`.`parent`
				),0))
				+
				
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabEquipment Log Entry Planned`.`activity_planning` = plan 
				  ),0))
				
				+
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabEquipment Log Entry Unplanned` ON `tabEquipment Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabEquipment Log Entry Unplanned`.`activity` = plan 
				  ),0))
				+
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabMachine Log Entry Unplanned` ON `tabMachine Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabMachine Log Entry Unplanned`.`activity` = plan 
				 ),0))
				+
			
				(SELECT IFNULL((SELECT IFNULL(SUM(
					CASE
				    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN 
				    		( (select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate`=`tabEquipment Profile`.`plate`)) 
							 * HOUR(TIMEDIFF(`end_time`, `start_time`)))
				    	ELSE 
				    		((select rate From `tabEquipment Contract Table` where (`tabEquipment Contract Table`.`contract_status`="Active" And `tabEquipment Contract Table`.`plate` like "%%")) 
							 *
				    		HOUR(TIMEDIFF(`end_time`, `start_time`)))
					END) , 0) AS equipment_cost
				FROM `tabEquipment Log`
				LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
				LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
				LEFT JOIN `tabMachine Log Entry Planned` ON `tabMachine Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
				WHERE 
				
				 `tabMachine Log Entry Planned`.`activity_planning` = plan 
				  ),0))
+
				(SELECT IFNULL((SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabMaterial Log Entry`.`unit_price`), 0) AS material_cost
				FROM `tabMaterial Log Entry`
				INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
				WHERE `tabMaterial Log Entry`.`activity`= plan AND 
				`tabMaterial Log Entry`.`activity` = plan ),0))
				+
				(SELECT IFNULL((SELECT IFNULL(SUM(`tabFuel Log Entry`.`qty` * `tabFuel Log Entry`.`unit_price`), 0) AS fuel_cost
				FROM `tabFuel Log Entry`
				INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`
				WHERE `tabFuel Log Entry`.`activity`= plan AND 
				
				`tabFuel Log Entry`.`activity` = plan ),0))) * 0.125 ,2)))
				,
		
		
		ROUND(`tabActivity Planning`.`contract_amount`,2),
		
		ROUND((select SUM(`tabActivity Planning`.unit_rate * `tabActivity Entry`.`amout` )
		from 
		`tabActivity Planning`
		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
		WHERE `tabActivity Entry`.`activity`= plan
		),2)
		
		FROM `tabActivity Planning`  
		WHERE 
			project = IFNULL(%(project)s, project LIKE '') 
		 AND
			name = IFNULL(%(name)s, name LIKE'')
		
		"""
						  ,{"project":filters.project, "name": filters.name}, as_list=1)

	col = ["Project", "Activity Planning", "Contract Amount","Actual Expense","Overhead Cost","Total Expense",
		   "Estimated Income", "Actual Income" ]
	data = add_total_row(col, data)

	return columns, data


def get_columns():
	columns = [
		_("Project          ") + ":Link/Construction Project:150" ,
		_("Activity Planning       ") +  ":Link/Activity Planning:150" ,
		_("Planned Amounts       ") + ":Currency" + ":150",
		_("Actual Expense      ") + ":Currency" + ":150",

		_("Overhead Cost       ") + ":Currency" + ":150",
		_("Total Expense       ") + ":Currency" + ":150",
		_("Estimated Income     ") + ":Currency" + ":150",
		_("Actual Income        ") + ":Currency" + ":150"

	]

	return columns



def add_total_row(columns, result):
	total_row = [""]*len(columns)
	for row in result:
		for i, col in enumerate(columns):
			total_row[i] = flt(total_row[i]) + flt(row[i])


	total_row[0] = "<b>Total"


	result.append(total_row)
	return result	