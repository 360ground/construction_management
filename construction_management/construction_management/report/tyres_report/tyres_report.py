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

	data  = frappe.db.sql("""
		SELECT `tabSpare part and Lubricant Used`.`data_1`,`tabEquipment Log`.`driver`, 
		`tabEquipment Profile`.`name`, `tabSpare part and Lubricant Used`.`change_date`, 
		`tabSpare part and Lubricant Used`.`qty`,`tabRepair Request`.`plate_number`, 
		`tabEquipment Profile`.`model`,`tabSpare part and Lubricant Used`.`cost`,
		`tabEquipment Profile`.`owner`,`tabSpare part and Lubricant Used`.`note`
FROM `tabSpare part and Lubricant Used`
		LEFT JOIN `tabRepair Request`
		ON `tabRepair Request`.`name`= `tabSpare part and Lubricant Used`.`parent`
		LEFT JOIN `tabEquipment Log`
		ON `tabEquipment Log`.`equipment` = `tabRepair Request`.`plate_number`	
		LEFT JOIN `tabEquipment Profile`
		ON `tabEquipment Log`.`equipment` = `tabEquipment Profile`.`plate` 
		WHERE `tabSpare part and Lubricant Used`.`data_1`="Tyre"
		AND 
		model = IFNULL(%(model)s, model LIKE '') 
		 AND
		driver = IFNULL(%(driver)s, driver LIKE'')
		AND
		plate_number LIKE IFNULL(%(plate_number)s, plate_number LIKE '')
		 AND
		`tabSpare part and Lubricant Used`.`change_date` between %(from_date)s and %(to_date)s
		
		"""
		,{"model":filters.model, "driver": filters.driver, "plate_number": plate_number,"from_date": filters.from_date, "to_date": filters.to_date }, as_list=1)
	
	col = ["Tyre", "Driver", "Equipment","Change Date", "Qty", ]
	data = add_total_row(col, data)
		
	return columns, data


def get_columns():
	columns = [
		_("Tyre      ") + "width:120" + ":Link/Item:100" ,
		_("Driver      ") + "width:120" + ":Link/Employee:100" ,
		_("Equipment      ") + "width:120" + ":Link/Construction Project:100" + "width: 120",
		_("Change Date       ") + ":data:50" + "width: 120", 
		_("Qty       ") + ":data:100"+ "width: 120",
		_("Plate       ") + ":data:50"+ "width: 120",
		_("Model       ") + "width: 120" + ":Link/Model:100",
		_("Total Price       ") + ":float:100"+ "width: 120",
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