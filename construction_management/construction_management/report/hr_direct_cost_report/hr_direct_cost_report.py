# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

import frappe
import os, json

from frappe import _
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations
import frappe.desk.reportview
from frappe.permissions import get_role_permissions


def execute(filters=None):

    if len(filters.project or "") > 0:
        data = frappe.db.sql("""
            SELECT 
            `tabActivity Planning`.`name` AS `plan`, 
            `tabHR Log`.`date` AS report_date ,
            `tabDesignation`.`name` AS `des`, 
            `tabHR Log Entry`.`qty`,
            (CASE 
                WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
                    (`tabHuman Resource Request`.`monthly_salary`/30)
                ELSE 
                    `tabHuman Resource Request`.`daily_payment`
            END),

            30,

            (CASE 
                WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
                    (`tabHuman Resource Request`.`monthly_salary`) * `tabHR Log Entry`.`qty`
                ELSE 
                    `tabHuman Resource Request`.`monthly_salary` * `tabHR Log Entry`.`qty`
            END)
                
            FROM `tabHR Log Entry`
            INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
            INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
            INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`designation`
            INNER JOIN `tabDesignation` ON `tabHuman Resource Request`.`designation` = `tabDesignation`.`name`
            WHERE 
            IF(ISNULL(%(project)s),`tabHR Log`.`project` LIKE "%%", `tabHR Log`.`project` = %(project)s) 
            AND IF(ISNULL(%(project)s),`tabHuman Resource Request`.`project` = `tabHR Log`.`project`, `tabHuman Resource Request`.`project` = %(project)s)
            AND IF(ISNULL(%(activity_planning)s),`tabHR Log Entry`.`activity` LIKE "%%",`tabHR Log Entry`.`activity` = %(activity_planning)s)
            AND IF(ISNULL(%(start_date)s), `tabHR Log`.`date`  LIKE "%%", `tabHR Log`.`date` BETWEEN %(start_date)s AND %(end_date)s)
            GROUP BY (designation & report_date)
            """, {"project": filters.project, "activity_planning": filters.activity_planning,
                  "start_date": filters.start_date, "end_date": filters.end_date}, as_list=1)

        # col = ["Activty", "Date", "Role", "Qty", "Daily Cost Perperson", "Work Days", "Total Cost" ]
        col = get_columnsa()
        data = add_total_row(col, data)
        return col, data
    else:
        data = frappe.db.sql("""
            SELECT 
            `tabHR Log`.`project`, 
            `tabActivity Planning`.`name` AS `plan` , 
            sum(`tabHR Log Entry`.`qty`),
            SUM((CASE 
                WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
                    (`tabHuman Resource Request`.`monthly_salary`/30)
                ELSE 
                    `tabHuman Resource Request`.`daily_payment`
            END)),

            SUM((CASE 
                WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN  
                    (`tabHuman Resource Request`.`monthly_salary`) * `tabHR Log Entry`.`qty`
                ELSE 
                    `tabHuman Resource Request`.`monthly_salary` * `tabHR Log Entry`.`qty`
            END))
                
            FROM `tabHR Log Entry`
            INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
            INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
            INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`designation`
            INNER JOIN `tabDesignation` ON `tabHuman Resource Request`.`designation` = `tabDesignation`.`name`
            WHERE
            IF(ISNULL(%(project)s),`tabHR Log`.`project` LIKE "%%", `tabHR Log`.`project` = %(project)s)  
            AND IF(ISNULL(%(project)s),`tabHuman Resource Request`.`project` = `tabHR Log`.`project`, `tabHuman Resource Request`.`project` = %(project)s)
            AND IF(ISNULL(%(activity_planning)s),`tabHR Log Entry`.`activity` LIKE "%%",`tabHR Log Entry`.`activity` = %(activity_planning)s)
            AND IF(ISNULL(%(start_date)s), `tabHR Log`.`date`  LIKE "%%", `tabHR Log`.`date` BETWEEN %(start_date)s AND %(end_date)s)
            GROUP BY `tabHR Log`.`name`
            """, {"project": filters.project, "activity_planning": filters.activity_planning,
                  "start_date": filters.start_date, "end_date": filters.end_date}, as_list=1)

        # col = ["Project", "Plan", "Qty", "Daily Cost Perperson", "Total Cost" ]
        print("###############################")
        print(data)
        print("###############################")
        col = get_columnsb()
        data = add_total_row(col, data)
        return col, data


def get_columnsa():
    columns = [
        _("Activity      ") + ":Link/Activity Planning:150",
        _("Date      ") + ":Link/Item:150",
        _("Role       ") + ":Data:100",
        _("Qty       ") + ":Data:150",
        _("Daily Cost Perperson       ") + ":Data:120",
        _("Work Days       ") + ":Data:150",
        _("Total Cost       ") + ":Currency:150"
    ]

    return columns


def get_columnsb():
    columns = [
        _("Project      ") + ":Link/Construction Project:150",
        _("Plan      ") + ":Data:150",
        _("Qty       ") + ":Data:100",
        _("Daily Cost Perperson       ") + ":Data:150",
        _("Total Cost       ") + ":Currency:150"
    ]

    return columns


def add_total_row(columns, result):
    total_row = [""] * len(columns)
    for row in result:
        for i, col in enumerate(columns):
            if isinstance(row[i], int) or isinstance(row[i], float):
                total_row[i] = flt(total_row[i]) + flt(row[i])
    total_row[0] = "<b>Total</b>"
    if (len(result) > 0): result.append(total_row)
    return result
