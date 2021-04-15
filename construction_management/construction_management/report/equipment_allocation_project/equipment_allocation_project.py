# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe
import os, json

from frappe import _
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations
import frappe.desk.reportview
from frappe.permissions import get_role_permissions

def execute(filters=None):
	columns = get_columns()
	data = frappe.db.sql("""
			SELECT 
				`tabEquipment Log`.`project`,
				`tabEquipment Profile`.`equipment_type`,
                                COUNT(DISTINCT `tabEquipment Log`.`equipment_contract`)
			FROM `tabEquipment Log`
			     INNER JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name`=`tabEquipment Log`.`equipment`
				 WHERE `tabEquipment Log`.`project` = IFNULL(%(project)s,  `tabEquipment Log`.`project` LIKE '')
			GROUP BY `tabEquipment Log`.`project`,`tabEquipment Profile`.`equipment_type`

	""", {"project":filters.project , "equipment_type": filters.equipment_type}, as_list=1);
	
	
	return columns, data

def get_columns():
	columns = [
		_("Project          ") + ":Link/Construction Project:150" , 
		_("Type       ") + ":Data:150",
		_("Qty       ") + ":Data:150"
	]
	return columns

def add_total_row(columns, result):
	total_row = [""]*len(columns)
	for row in result:
		for i, col in enumerate(columns):
			if isinstance(row[i], int) or isinstance(row[i], float):
				total_row[i] = flt(total_row[i]) + flt(row[i])

	
	total_row[0] = "<b>Total</b>"
	if(len(result)>0): result.append(total_row)
	return result
