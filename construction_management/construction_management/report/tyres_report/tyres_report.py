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
	plate_number="%%"
	if(filters.get("plate_number")):
		plate_number = filters.get("plate_number")


	data  = frappe.db.sql("""
		SELECT `tabTyre Replacement`.`tyre`,
		`tabTyre Replacement`.`activity`,
		`tabEquipment Log`.`driver`,
		 IFNULL(`tabEmployee`.`employee_name`,CONCAT(`tabEmployee`.`first_name`," ",IFNULL(`tabEmployee`.`last_name`,""))),
		`tabTyre Replacement`.`tyre_type`, 
		`tabTyre Replacement`.`previous_serial_number`,
		`tabTyre Replacement`.`serial_number`, 
		`tabTyre Replacement`.`previous_reading`,
		`tabTyre Replacement`.`odometer_engine_reading`,
		`tabTyre Replacement`.`previous_tyre_used_for`,
		`tabEquipment Profile`.`name`, 
		`tabTyre Replacement`.`change_date`, 
		`tabRepair Request`.`plate_number`, 
		`tabEquipment Profile`.`model`, ROUND(`tabTyre Replacement`.`cost`,2),
		`tabEquipment Profile`.`owner`,`tabTyre Replacement`.`note`
		FROM `tabTyre Replacement`
		LEFT JOIN `tabRepair Request`
		ON `tabRepair Request`.`name`= `tabTyre Replacement`.`parent`
		LEFT JOIN `tabEquipment Log`
		ON `tabEquipment Log`.`equipment` = `tabRepair Request`.`equipment_profile`	
		LEFT JOIN `tabEquipment Profile`
		ON `tabEquipment Log`.`equipment` = `tabEquipment Profile`.`name` 
		LEFT JOIN `tabEmployee`
		ON `tabEmployee`.`name` = `tabEquipment Log`.`driver`
		WHERE
		
		driver = IFNULL(%(driver)s, driver LIKE'')
		AND
		plate_number LIKE IFNULL(%(plate_number)s, plate_number LIKE '')
		 AND
		`tabTyre Replacement`.`change_date` between %(from_date)s and %(to_date)s
		group by (driver)

		""",{"model":filters.model, "driver": filters.driver, "plate_number": plate_number,"from_date": filters.from_date, "to_date": filters.to_date }, as_list=1)
 
	data = add_total_row(columns, data)
	print(data)

	return columns, data


def get_columns():
	columns = [
		_("Tyre      ")  + ":Link/Item:150" ,
		_("Activity      ")  + ":Link/Activity Planning:150" ,
		_("Driver      ")  + ":Link/Employee:150" ,
		_("Driver Name       ")  + ":data:150" ,
		_("Tyre Type       ")  + ":data:150" ,
		_("Previous Serial Number") + ":data:150",
		_("Serial Number ") + ":data:150",
		_("Previous Reading ") + ":data:150",
		_("Odometer ") + ":data:150",
		_("Previous Tyre Used For ") + ":data:150",
		_("Equipment      ")  + ":Link/Construction Project:150",
		_("Change Date       ") + ":date:100" , 
		_("Plate       ") + ":Link/Equipment Profile:120",
		_("Model       ")  + ":Link/Model:100",
		_("Total Price       ") + ":Currency:150",
		_("Ownership       ") + ":data:100",
		_("Note        ") + ":data:100"
	]

	
	return columns



def add_total_row(columns, result):
	total_row = [""]*len(columns)
	for row in result:
		for i, col in enumerate(columns):
			if isinstance(row[i], int) or isinstance(row[i], float):
				total_row[i] = flt(total_row[i]) + flt(row[i])		
	
	total_row[0] = "<b>Total</b>"
	if(len(result)>0) : result.append(total_row)
	return result	