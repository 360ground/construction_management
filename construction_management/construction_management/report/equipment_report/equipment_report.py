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
 data= frappe.db.sql("""
    SELECT 
    `tabEquipment Log`.`project`,
	`tabEquipment Profile`.`plate`,
    `tabEquipment Log`.`equipment`,
    `tabEquipment Log Entry Planned`.`activity_planning`,
	`tabEquipment Contract Table`.`rate`,
	`tabEquipment Contract Table`.`rate`*6,
	`tabEquipment Log Entry Planned`.`activity_planning`,
	`tabEquipment Contract Table`.`rate`,
	`tabEquipment Contract Table`.`rate`*6
	FROM
	`tabEquipment Log`
	inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`
	left JOIN `tabEquipment Log Entry Unplanned` ON  `tabEquipment Log Entry Unplanned`.`parent`		 = `tabEquipment Log`.`name`
	left JOIN `tabEquipment Status Entry`        ON  `tabEquipment Status Entry`.`parent` 				 = `tabEquipment Log`.`name`
	left JOIN `tabEquipment Contract Table`      ON  `tabEquipment Contract Table`.`equipment_profile` = `tabEquipment Log`.`equipment`
	left JOIN `tabEquipment Log Entry Planned`   ON  `tabEquipment Log Entry Planned`.`parent` 		  	= `tabEquipment Log`.`name`
    """)
 return columns, data


def get_columns():
 columns = [
  _("Project") + ":Data:150",
  _("Plate") + ":Data:70",
  _("Equipment") + ":Data:150",
  _("Activity Name") + ":Data:150",
  _("Unit Rate") + ":Data:70" ,
  _("Idle Hr") + ":Data:100" ,
  _("Working Hr") + ":Data:100" ,
  _("Down Hr") + ":Data:100" ,
  _("Total Price") + ":Data:100"
 ]
 return columns
