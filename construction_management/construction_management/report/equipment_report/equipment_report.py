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
 proj="%%"
 activ="%%"
 equip="%%"
 if(filters.get("project")):
 		 proj = filters.get("project")
 if(filters.get("activity")):
 		 activ = filters.get("activity")
 if(filters.get("equipment")):
 		 equip = filters.get("equipment")

 data= frappe.db.sql("""
    SELECT 
 `tabEquipment Log`.`project`,
 `tabEquipment Profile`.`plate`,
 `tabEquipment Log`.`equipment`,
 `tabEquipment Log`.`report_date`,
 `tabEquipment Log Entry Planned`.`activity_planning` as activity,
 `tabEquipment Contract Table`.`rate`,
 "-" as idle_hr,
 ROUND((TIMESTAMPDIFF(minute,`tabEquipment Log Entry Planned`.`start_time`,`tabEquipment Log Entry Planned`.`end_time`))/60,2) as working_hr,
 "-" as down_hr,
 ROUND(`tabEquipment Contract Table`.`rate`* (
	((TIMESTAMPDIFF(minute,`tabEquipment Log Entry Planned`.`start_time`,`tabEquipment Log Entry Planned`.`end_time`))/60) ),2)
	  FROM
	((`tabEquipment Log`
	inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
	inner JOIN `tabEquipment Contract Table`      ON  `tabEquipment Contract Table`.`name` = `tabEquipment Log`.`equipment`)
	inner JOIN `tabEquipment Log Entry Planned`   ON  `tabEquipment Log Entry Planned`.`parent` 		  	= `tabEquipment Log`.`name`
	WHERE 
	  `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '') 
	   AND
	  `tabEquipment Log Entry Planned`.`activity_planning` LIKE IFNULL(%(act)s, `tabEquipment Log Entry Planned`.`activity_planning` LIKE '')
	   AND
	  `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
	
	
	
	Union All
   
	SELECT 
   `tabEquipment Log`.`project`,
   `tabEquipment Profile`.`plate`,
   `tabEquipment Log`.`equipment`,
   `tabEquipment Log`.`report_date`,
   "Unplanned" as activity,
   `tabEquipment Contract Table`.`rate`,
   "-" as idle_hr,
   ROUND((TIMESTAMPDIFF(minute,`tabEquipment Log Entry Unplanned`.`start_time`,`tabEquipment Log Entry Unplanned`.`end_time`))/60,2) as working_hr,
   "-" as down_hr,
	ROUND(`tabEquipment Contract Table`.`rate`* (
	((TIMESTAMPDIFF(minute,`tabEquipment Log Entry Unplanned`.`start_time`,`tabEquipment Log Entry Unplanned`.`end_time`))/60) ),2)
	  FROM
	((`tabEquipment Log`
	inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
	inner JOIN `tabEquipment Contract Table`      ON  `tabEquipment Contract Table`.`name` = `tabEquipment Log`.`equipment`)
	inner JOIN `tabEquipment Log Entry Unplanned` ON  `tabEquipment Log Entry Unplanned`.`parent`		 = `tabEquipment Log`.`name`
	WHERE 
	  `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '') 
	   AND
	  `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
	
	
	Union All
	
	SELECT 
   `tabEquipment Log`.`project`,
   `tabEquipment Profile`.`plate`,
   `tabEquipment Log`.`equipment`,
   `tabEquipment Log`.`report_date`,
   "-" as activity,
   `tabEquipment Contract Table`.`rate`,
   IF(  STRCMP(`tabEquipment Status Entry`.`status`,"Payable Idle") = 0,(
	ROUND(TIMESTAMPDIFF(minute,`tabEquipment Status Entry`.`start_time`,`tabEquipment Status Entry`.`end_time`)/60,2)),0) as idle_hr,
	"-" as working_hr,
	IF(  STRCMP(`tabEquipment Status Entry`.`status`,"") = 0,(
	ROUND(TIMESTAMPDIFF(minute,`tabEquipment Status Entry`.`start_time`,`tabEquipment Status Entry`.`end_time`)/60,2)),0) as down_hr,
	`tabEquipment Contract Table`.`rate`* ((IF(  STRCMP(`tabEquipment Status Entry`.`status`,"Payable Idle") = 0,(
	TIMESTAMPDIFF(minute,`tabEquipment Status Entry`.`start_time`,`tabEquipment Status Entry`.`end_time`)/60),0))
	)
   
	  FROM
	((`tabEquipment Log`
	inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
	inner JOIN `tabEquipment Contract Table`      ON  `tabEquipment Contract Table`.`name` = `tabEquipment Log`.`equipment`)
	inner JOIN `tabEquipment Status Entry`        ON  `tabEquipment Status Entry`.`parent` 				 = `tabEquipment Log`.`name`
	WHERE 
	  `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '') 
	   AND
	  `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
	
	
	 """,{"proj":proj, "act": activ, "eqp": equip }, as_list=1)
 return columns, data


def get_columns():
 columns = [
  _("Project") + ":Link/Construction Project:150",
  _("Plate") + ":Data:70",
  _("Equipment") + ":Data:150",
  _("Date") + ":Data:80",
  _("Activity Name") + ":Data:150",
  _("Unit Rate") + ":Data:70" ,
  _("Idle Hr") + ":Data:100" ,
  _("Working Hr") + ":Data:100" ,
  _("Down Hr") + ":Data:100" ,
  _("Total Price") + ":Data:100"
 ]
 return columns
