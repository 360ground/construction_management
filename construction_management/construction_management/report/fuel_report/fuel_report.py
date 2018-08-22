# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
import frappe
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
	equip="%%"
 	if(filters.get("equipment")):
  		equip = filters.get("equipment")
	plate="%%"
	if(filters.get("plate")):
		  plate = filters.get("plate")
	fuletype="%%"
 	if(filters.get("fuel_type")):
 		 fuletype = filters.get("fuel_type")

	data= frappe.db.sql("""
	  	SELECT 
		`tabFuel Log Entry`.`plate`,
		`tabFuel Log Entry`.`qty`,
		`tabMaterial Log`.`date`,
		`tabEquipment Profile`.`plate`,
		`tabEquipment Profile`.`model`,
		`tabEquipment Profile`.`owner`,
		`tabEquipment Profile`.`fuel`,
		ROUND(`tabItem Price`.`price_list_rate`,2),
		ROUND(`tabFuel Log Entry`.`qty`*`tabItem Price`.`price_list_rate`,2) AS total_cost
		FROM 
		(`tabFuel Log Entry` 
		INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`
		INNER JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabFuel Log Entry`.`plate`)
		INNER JOIN `tabItem Price` ON `tabItem Price`.`item_name` = `tabEquipment Profile`.`fuel` 
    WHERE 
	  `tabFuel Log Entry`.`plate` LIKE IFNULL(%(eqp)s, `tabFuel Log Entry`.`plate` LIKE '') 
	   AND
	  `tabEquipment Profile`.`plate` LIKE IFNULL(%(plt)s, `tabEquipment Profile`.`plate` LIKE '')
	   AND
	  `tabEquipment Profile`.`fuel` LIKE IFNULL(%(futyp)s, `tabEquipment Profile`.`fuel` LIKE'')"""
	  ,{"eqp":equip, "plt": plate, "futyp": fuletype }, as_list=1)
 	return columns, data

def get_columns():
 columns = [
  _("Equipment Name") + ":Link/Equipment Contract Table:150",
  _("Amount in Literes") + ":150",
  _("Purchase Date") + ":data:150",
  _("Plate No.") + ":data:100",
  _("Model") + ":data:100",
  _("Owner") + ":data:100",
  _("Fuel Type") + ":data:100",
  _("Unit Price") + ":Currency:100", # _("Maintenance serial number") + ":data:100"
  _("Total Price") + ":Currency:100"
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
