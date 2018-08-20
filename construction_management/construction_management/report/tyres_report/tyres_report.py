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

	columns, data = [], []
	columns=get_columns()
	plate_number="%%"
	if(filters.get("plate_number")):
		plate_number = filters.get("plate_number")

	# data  = frappe.db.sql("""
	# 	SELECT `tabEquipment Log`.driver, `tabEquipment Profile`.name, 
	# 	`tabRepair Request`.breakdown_date, `tabRepair Request`.cost_total_13, 
	# 	`tabRepair Request`.plate_number FROM `tabRepair Request` LEFT JOIN `tabEquipment Log` 
	# 	ON  `tabEquipment Log`.equipment = `tabRepair Request`.plate_number 
		# LEFT JOIN `tabEquipment Profile` 
		# ON  `tabEquipment Profile`.equipment = `tabRepair Request`.plate_number 
	# 	WHERE 
	# 	project = IFNULL(%(project)s, project LIKE '') 
	# 	 AND
	# 	plate_number LIKE IFNULL(%(plate_number)s, plate LIKE '')
	# 	 AND
	# 	driver = IFNULL(%(driver)s, driver LIKE'')"""
	# 	,{"project":filters.project, "driver": filters.driver, "plate_number": plate_number }, as_list=1)
		
	return columns, data


def get_columns():
	columns = [
		_("Driver      ") + "width:120" + ":Link/Employee:100" ,
		_("Equipment      ") + "width:120" + ":Link/Construction Project:100" + "width: 120",
		_("Change Date       ") + ":data:50" + "width: 120", 
		_("Qty       ") + ":data:100"+ "width: 120",
		_("Plate       ") + ":data:50"+ "width: 120",
		_("Model       ") + ":data:100"+ "width: 120",
		_("Total Price       ") + ":data:50"+ "width: 120",
		_("Ownership       ") + ":data:100"+ "width: 120",
		_("Note        ") + ":data:50"+ "width: 120"
	]

	
	return columns



def add_total_row(columns, result):
	total_row = [""]*len(columns)
	for row in result:
		for i, col in enumerate(columns):
			if isinstance(row[i], long) or isinstance(row[i], float):
				total_row[i] = flt(total_row[i]) + flt(row[i])

	
	total_row[0] = "Total"

	result.append(total_row)
	return result	