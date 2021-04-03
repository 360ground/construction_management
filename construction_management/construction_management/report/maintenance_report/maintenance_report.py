# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
import erpnext
from frappe import _
from frappe.utils import flt, cstr
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations
import frappe.desk.reportview
from frappe.permissions import get_role_permissions


def execute(filters=None):
    columns, data = [], []
    columns = get_columns()
    plate_number = "%%"
    if(filters.get("plate_number")):
        plate_number = filters.get("plate_number")

    data = frappe.db.sql("""
		SELECT
			`tabEquipment Log`.driver,
			`tabEquipment Log`.project, 
			`tabRepair Request`.breakdown_date,
			ROUND(`tabRepair Request`.cost_total,2), 
			`tabRepair Request`.`equipment_profile`
		FROM `tabRepair Request`
		LEFT JOIN `tabEquipment Log` 
		ON  `tabEquipment Log`.equipment = `tabRepair Request`.`equipment_profile` 
		WHERE 
		project = IFNULL(%(project)s, project LIKE '') 
		AND
		plate_number LIKE IFNULL(%(plate_number)s, plate_number LIKE '')
		AND
		`tabRepair Request`.breakdown_date between %(from_date)s and %(to_date)s
		AND
		driver = IFNULL(%(driver)s, driver LIKE'')""", {"project": filters.project, "driver": filters.driver, "plate_number": plate_number, "from_date": filters.from_date, "to_date": filters.to_date}, as_list=1)

    col = ["Driver", "Project", "Issue Date",
           "Maintenance Cost", "Plate Number"]
    data = add_total_row(col, data)

    return columns, data


def get_columns():
    columns = [
        _("Driver      ") + ":Link/Employee:150",
        _("Project      ") + ":Link/Construction Project:150",
        _("Issue Date       ") + ":data:100",
        _("Maintenance Cost       ") + ":Currency:150",
        _("Plate Number       ") + ":Link/Equipment Profile:120"
    ]

    return columns


def add_total_row(columns, result):
    total_row = [""]*len(columns)
    for row in result:
        for i, col in enumerate(columns):
            if isinstance(row[i], int) or isinstance(row[i], float):
                total_row[i] = flt(total_row[i]) + flt(row[i])

    total_row[0] = "<b>Total</b>"
    if(len(result)>0):
    	result.append(total_row)
    return result
