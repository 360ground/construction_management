# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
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
    equip = "%%"
    if(filters.get("equipment")):
        equip = filters.get("equipment")
    ownership = "%%"
    if(filters.get("ownership")):
        ownership = filters.get("ownership")
    plate = "%%"
    if(filters.get("plate")):
        plate = filters.get("plate")
    fuletype = "%%"
    if(filters.get("fuel_type")):
        fuletype = filters.get("fuel_type")
    start_date = "%%"
    if(filters.get("start_date")):
        start_date = filters.get("start_date")
    end_date = "%%"
    if(filters.get("end_date")):
        end_date = filters.get("end_date")

    data = frappe.db.sql("""
    SELECT 
		`tabFuel Log Entry`.`plate`,
		`tabEquipment Profile`.`model`,
		`tabEquipment Profile`.`owner`,
		`tabEquipment Profile`.`unit`,
        `tabFuel Log Entry`.`qty`,
		ROUND((`tabFuel Log Entry`.`qty`/(`tabFuel Log Entry`.`odometer_reading_engine_hour`-`tabFuel Log Entry`.`previous_reading`)),4) as actual,
		`tabEquipment Profile`.`standard_fuel_consumption` as standard,
        `tabMaterial Log`.`date`,
		ROUND(`tabFuel Log Entry`.`unit_price`,2),
		ROUND ( ((`tabEquipment Profile`.`standard_fuel_consumption`)/((`tabFuel Log Entry`.`qty`/(`tabFuel Log Entry`.`odometer_reading_engine_hour`-`tabFuel Log Entry`.`previous_reading`))))*100 , 2),
        ROUND(`tabFuel Log Entry`.`qty`*`tabFuel Log Entry`.`unit_price`,2) AS total_cost
		FROM 
		(`tabFuel Log Entry` 
		INNER JOIN  `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`
		INNER JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabFuel Log Entry`.`plate`)
    WHERE 
	  `tabFuel Log Entry`.`plate` LIKE IFNULL(%(eqp)s, `tabFuel Log Entry`.`plate` LIKE '') 
	   AND
	  `tabEquipment Profile`.`plate` LIKE IFNULL(%(plt)s, `tabEquipment Profile`.`plate` LIKE '')
	   AND
	  `tabEquipment Profile`.`fuel_type` LIKE IFNULL(%(futyp)s, `tabEquipment Profile`.`fuel_type` LIKE'')
	  AND
      `tabEquipment Profile`.`owner` LIKE IFNULL(%(owner)s, `tabEquipment Profile`.`owner` LIKE'')
	  AND
	  IF(ISNULL(%(start_date)s), `tabMaterial Log`.`date`  LIKE "%%", `tabMaterial Log`.`date` BETWEEN %(start_date)s AND %(end_date)s)

    """, {"eqp": equip, "plt": plate, "futyp": fuletype, "owner": ownership, "start_date": start_date, "end_date": end_date}, as_list=1)

    col = ["Plate No.",
           "Model",
           "Owner",
           "Energy Unit",
           "Quantity",
           "Actual Consumption per HR.",
           "Standard Consumption per HR.",
           "Purchase Date",
           "Energy Price (per Unit)",
           "% Energy Efficiency",
           "Total Price"]
    data = add_total_row(col, data)
    return columns, data


def get_columns():
    columns = [
        _("Plate No.") + ":Link/Equipment Profile:150",
        _("Model") + ":Data:100",
        _("Owner") + ":Data:100",
        _("Energy Unit") + ":Data:130",
        _("Quantity") + ":Data:130",
        _("Actual Consumption per HR.") + ":data:180",
        _("Standard Consumption per HR.") + ":data:180",
        _("Purchase Date") + ":Data:100",
        _("Energy Price (per Unit)") + ":Currency:100",
        _("% Energy Efficiency") + ":Data:100",
        _("Total Price") + ":Currency:100"
    ]
    return columns


def add_total_row(columns, result):
    total_row = [""]*len(columns)
    for row in result:
        for i, col in enumerate(columns):
            if (i != 4) & (i != 10):
                continue
            total_row[i] = flt(total_row[i]) + flt(row[i])
    total_row[0] = "<b>Total</b>"
    if(len(result)>0):
    	result.append(total_row)
    return result

