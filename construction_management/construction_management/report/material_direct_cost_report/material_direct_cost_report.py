# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	

	project = ""
	start_date = ""
	end_date = ""

	if(filters.get("start_date")):
		start_date = filters.get("start_date");
	
	if(filters.get("end_date")):
		end_date = filters.get("end_date");

	if(filters.get("project")):
		project = filters.get("project");

	data = []
	if(project!=""):
		data = frappe.db.sql("""
			SELECT `tabMaterial Log Entry`.`activity`,
			`tabItem`.`item_name`, `tabItem`.`stock_uom`, 
			FORMAT(`tabMaterial Log Entry`.`qty`, 0), FORMAT(`tabItem`.`standard_rate`, 2), 
			FORMAT(`tabMaterial Log Entry`.`qty` * `tabItem`.`standard_rate`, 2) AS material_cost
			FROM `tabMaterial Log Entry`
			INNER JOIN `tabActivity Planning` ON `tabMaterial Log Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
			INNER JOIN `tabItem` ON `tabItem`.`name` = `tabMaterial Log Entry`.`item`
			WHERE `tabMaterial Log Entry`.`activity` = IFNULL(%(activity_planning)s,  `tabMaterial Log`.`project` LIKE '') AND 
			`tabMaterial Log`.`project` = IFNULL(%(project)s,  `tabMaterial Log`.`project` LIKE '') AND 
			IF(ISNULL(%(start_date)s), `tabMaterial Log`.`date`  LIKE '', `tabMaterial Log`.`date` BETWEEN %(start_date)s AND %(end_date)s)
			""", {"project" : filters.project, "activity_planning": filters.activity_planning, "start_date": start_date, "end_date": end_date})

		col = ["Activity", "Type", "Unit", "Qty",  "Rate", "Cost" ]

		add_total_row(data, col)
		return col, data
	else:
		data = frappe.db.sql("""
			SELECT `tabMaterial Log`.`project`, `tabItem`.`item_name`, `tabItem`.`stock_uom`, 
			FORMAT(`tabMaterial Log Entry`.`qty`, 0), FORMAT(`tabItem`.`standard_rate`, 2), 
			FORMAT(`tabMaterial Log Entry`.`qty` * `tabItem`.`standard_rate`, 2) AS material_cost
			FROM `tabMaterial Log Entry`
			INNER JOIN `tabActivity Planning` ON `tabMaterial Log Entry`.`activity` = `tabActivity Planning`.`name`
			INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
			INNER JOIN `tabItem` ON `tabItem`.`name` = `tabMaterial Log Entry`.`item`
			WHERE `tabMaterial Log Entry`.`activity` = IFNULL(%(activity_planning)s,  `tabMaterial Log`.`project` LIKE '') AND 
			`tabMaterial Log`.`project` = IFNULL(%(project)s,  `tabMaterial Log`.`project` LIKE '') AND 
			IF(ISNULL(%(start_date)s), `tabMaterial Log`.`date`  LIKE '', `tabMaterial Log`.`date` BETWEEN %(start_date)s AND %(end_date)s)
			""", {"project" : filters.project, "activity_planning": filters.activity_planning, "start_date": filters.start_date, "end_date": filters.end_date})

		col = ["Project", "Type", "Unit", "Qty",  "Rate", "Cost" ]
		return col, data