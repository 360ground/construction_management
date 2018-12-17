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
 #print("\n\n+===============+\n\n")
 #print("intest\n\n")
 #print("+===============+\n\n")
 columns, data = [], []
 columns=get_columns()

 activ="%%"
 equip="%%"
 proj="%%"
 if(filters.get("project")):
 		 proj = filters.get("project")
 if(filters.get("activity")):
 		 activ = filters.get("activity")
 if(filters.get("equipment")):
 		 equip = filters.get("equipment")
 start_date = "%%"
 if(filters.get("start_date")):
        start_date = filters.get("start_date")
 end_date = "%%"
 if(filters.get("end_date")):
        end_date = filters.get("end_date")
 data= frappe.db.sql("""
    SELECT 
    
 `tabEquipment Log`.`equipment`,
 `tabEquipment Log`.`project`,
 `tabEquipment Profile`.`owner`,
 `tabEquipment Log`.`report_date`,
 `cost`.`rate`,
 0 as idle_hr,
 ROUND((TIMESTAMPDIFF(minute,`tabEquipment Log Entry Planned`.`start_time`,`tabEquipment Log Entry Planned`.`end_time`))/60,2) as working_hr,
 0 as down_hr,
 ROUND(`cost`.`rate`* (
	((TIMESTAMPDIFF(minute,`tabEquipment Log Entry Planned`.`start_time`,`tabEquipment Log Entry Planned`.`end_time`))/60) ),2)
	  FROM
	((`tabEquipment Log`
	inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
	left JOIN (select * From `tabEquipment Contract Table` where `tabEquipment Contract Table`.`contract_status`="Active" ) as cost      ON  `cost`.`equipment_profile` = `tabEquipment Log`.`equipment`)
	inner JOIN `tabEquipment Log Entry Planned`   ON  `tabEquipment Log Entry Planned`.`parent` 		  	= `tabEquipment Log`.`name`
	WHERE 
	  `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '') 
	   AND
	  `tabEquipment Log Entry Planned`.`activity_planning` LIKE IFNULL(%(act)s, `tabEquipment Log Entry Planned`.`activity_planning` LIKE '')
	   AND
	  `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
	   AND
	  IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date`  LIKE "%%", `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)


	
	Union All
   
	SELECT 
	
   `tabEquipment Log`.`equipment`,
   `tabEquipment Log`.`project`,
   `tabEquipment Profile`.`owner`,
   `tabEquipment Log`.`report_date`,
   `cost`.`rate`,
   0 as idle_hr,
   ROUND((TIMESTAMPDIFF(minute,`tabEquipment Log Entry Unplanned`.`start_time`,`tabEquipment Log Entry Unplanned`.`end_time`))/60,2) as working_hr,
   0 as down_hr,
	ROUND(`cost`.`rate`* (
	((TIMESTAMPDIFF(minute,`tabEquipment Log Entry Unplanned`.`start_time`,`tabEquipment Log Entry Unplanned`.`end_time`))/60) ),2)
	  FROM
	((`tabEquipment Log`
	inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
	left JOIN (select * From `tabEquipment Contract Table` where `tabEquipment Contract Table`.`contract_status`="Active" ) as cost      ON  `cost`.`equipment_profile` = `tabEquipment Log`.`equipment`)
	inner JOIN `tabEquipment Log Entry Unplanned` ON  `tabEquipment Log Entry Unplanned`.`parent`		 = `tabEquipment Log`.`name`
	WHERE 
	  `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '') 
	   AND
	  `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
	   AND
	  IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date`  LIKE "%%", `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)

	
	Union All
	
	SELECT 
	
   `tabEquipment Log`.`equipment`,
   `tabEquipment Log`.`project`,
   `tabEquipment Profile`.`owner`,
   `tabEquipment Log`.`report_date`,
   `cost`.`rate`,
   IF(  STRCMP(`tabEquipment Status Entry`.`status`,"Payable Idle") = 0,(
	ROUND(TIMESTAMPDIFF(minute,`tabEquipment Status Entry`.`start_time`,`tabEquipment Status Entry`.`end_time`)/60,2)),0) as idle_hr,
	0 as working_hr,
	IF(  STRCMP(`tabEquipment Status Entry`.`status`,"Down") = 0,(
	ROUND(TIMESTAMPDIFF(minute,`tabEquipment Status Entry`.`start_time`,`tabEquipment Status Entry`.`end_time`)/60,2)),0) as down_hr,
	`cost`.`rate`* ((IF(  STRCMP(`tabEquipment Status Entry`.`status`,"Payable Idle") = 0,(
	TIMESTAMPDIFF(minute,`tabEquipment Status Entry`.`start_time`,`tabEquipment Status Entry`.`end_time`)/60),0))
	)
   
	  FROM
	((`tabEquipment Log`
	inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
	left JOIN (select * From `tabEquipment Contract Table` where `tabEquipment Contract Table`.`contract_status`="Active" ) as cost      ON  `cost`.`equipment_profile` = `tabEquipment Log`.`equipment`)
	inner JOIN `tabEquipment Status Entry`        ON  `tabEquipment Status Entry`.`parent` 				 = `tabEquipment Log`.`name`
	WHERE 
	  `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '') 
	   AND
	  `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
	  AND
	  IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date`  LIKE "%%", `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)

        

	
	Union All
   
   
   
   
       SELECT 
    
 `tabEquipment Log`.`equipment`,
 `tabEquipment Log`.`project`,
 `tabEquipment Profile`.`owner`,
 `tabEquipment Log`.`report_date`,
 `cost`.`rate`,
 0 as idle_hr,
 ROUND((TIMESTAMPDIFF(minute,`tabMachine Log Entry Planned`.`start_time`,`tabMachine Log Entry Planned`.`end_time`))/60,2) as working_hr,
 0 as down_hr,
 ROUND(`cost`.`rate`* (
	((TIMESTAMPDIFF(minute,`tabMachine Log Entry Planned`.`start_time`,`tabMachine Log Entry Planned`.`end_time`))/60) ),2)
	  FROM
	((`tabEquipment Log`
	inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
	left JOIN (select * From `tabEquipment Contract Table` where `tabEquipment Contract Table`.`contract_status`="Active" ) as cost      ON  `cost`.`equipment_profile` = `tabEquipment Log`.`equipment`)
	inner JOIN `tabMachine Log Entry Planned`   ON  `tabMachine Log Entry Planned`.`parent` 		  	= `tabEquipment Log`.`name`
	WHERE 
	  `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '') 
	   AND
	  `tabMachine Log Entry Planned`.`activity_planning` LIKE IFNULL(%(act)s, `tabMachine Log Entry Planned`.`activity_planning` LIKE '')
	   AND
	  `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
	   AND
	  IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date`  LIKE "%%", `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)


	
	Union All
   
	SELECT 
	
   `tabEquipment Log`.`equipment`,
   `tabEquipment Log`.`project`,
   `tabEquipment Profile`.`owner`,
   `tabEquipment Log`.`report_date`,
   `cost`.`rate`,
   0 as idle_hr,
   ROUND((TIMESTAMPDIFF(minute,`tabMachine Log Entry Unplanned`.`start_time`,`tabMachine Log Entry Unplanned`.`end_time`))/60,2) as working_hr,
   0 as down_hr,
	ROUND(`cost`.`rate`* (
	((TIMESTAMPDIFF(minute,`tabMachine Log Entry Unplanned`.`start_time`,`tabMachine Log Entry Unplanned`.`end_time`))/60) ),2)
	  FROM
	((`tabEquipment Log`
	inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
	left JOIN (select * From `tabEquipment Contract Table` where `tabEquipment Contract Table`.`contract_status`="Active" ) as cost      ON  `cost`.`equipment_profile` = `tabEquipment Log`.`equipment`)
	inner JOIN `tabMachine Log Entry Unplanned` ON  `tabMachine Log Entry Unplanned`.`parent`		 = `tabEquipment Log`.`name`
	WHERE 
	  `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '') 
	   AND
	  `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
	   AND
	  IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date`  LIKE "%%", `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)

	
	Union All
	
	SELECT 
	
   `tabEquipment Log`.`equipment`,
   `tabEquipment Log`.`project`,
   `tabEquipment Profile`.`owner`,
   `tabEquipment Log`.`report_date`,
   `cost`.`rate`,
   IF(  STRCMP(`tabEquipment Status Entry`.`status`,"Payable Idle") = 0,(
	ROUND(TIMESTAMPDIFF(minute,`tabEquipment Status Entry`.`start_time`,`tabEquipment Status Entry`.`end_time`)/60,2)),0) as idle_hr,
	0 as working_hr,
	IF(  STRCMP(`tabEquipment Status Entry`.`status`,"Down") = 0,(
	ROUND(TIMESTAMPDIFF(minute,`tabEquipment Status Entry`.`start_time`,`tabEquipment Status Entry`.`end_time`)/60,2)),0) as down_hr,
	`cost`.`rate`* ((IF(  STRCMP(`tabEquipment Status Entry`.`status`,"Payable Idle") = 0,(
	TIMESTAMPDIFF(minute,`tabEquipment Status Entry`.`start_time`,`tabEquipment Status Entry`.`end_time`)/60),0))
	)
   
	  FROM
	((`tabEquipment Log`
	inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
	left JOIN (select * From `tabEquipment Contract Table` where `tabEquipment Contract Table`.`contract_status`="Active" ) as cost      ON  `cost`.`equipment_profile` = `tabEquipment Log`.`equipment`)
	inner JOIN `tabEquipment Status Entry`        ON  `tabEquipment Status Entry`.`parent` 				 = `tabEquipment Log`.`name`
	WHERE 
	  `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '') 
	   AND
	  `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
	  AND
	  IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date`  LIKE "%%", `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)


	
	 """,{"proj":proj, "act": activ, "eqp": equip, "start_date": start_date, "end_date": end_date }, as_list=1)
 col = ["Equipment","Project", "Plate",  "Date",   "Unit Rate", "Idle Hr", "Working Hr", "Down Hr", "Total Price" ]
 data = add_total_row(col, data)
 return columns, data


def get_columns():
 columns = [
	_("Equipment") + ":Link/Equipment Profile:150",
	_("Project") + ":Link/Construction Project:150",
	_("Ownership") + ":Data:75",
	_("Date") + ":Data:90",
	_("Unit Rate") + ":Currency:100" ,
	_("Idle Hr") + ":Data:70" ,
	_("Working Hr") + ":Data:100" ,
	_("Down Hr") + ":Data:80" ,
	_("Total Price") + ":Currency:130"
 ]
 return columns

def add_total_row(columns, result):
	total_row = [""]*len(columns)
	for row in result:
		for i, col in enumerate(columns):
			if isinstance(row[i], long) or isinstance(row[i], float):
				total_row[i] = flt(total_row[i]) + flt(row[i])


	total_row[0] = "<b>Total<b>"

	result.append(total_row)
	return result
