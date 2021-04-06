# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe
import os
import json

from frappe import _
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations
import frappe.desk.reportview
from frappe.permissions import get_role_permissions


def execute(filters=None):
    project = ""
    start_date = ""
    end_date = ""
    material = "%%"

    if(filters.get("start_date")):
        start_date = filters.get("start_date")
    if(filters.get("material")):
        material = filters.get("material")
    if(filters.get("end_date")):
        end_date = filters.get("end_date")

    if(filters.get("project")):
        project = filters.get("project")
    data = []
    if(project != ""):
        data = frappe.db.sql("""
            SELECT`tabMaterial Log Entry`.`activity`,
            `tabItem Price`.`item_name`,
            `tabMaterial Log Entry`.`qty`, 
            `tabItem Price`.`price_list_rate`, 
            `tabMaterial Log Entry`.`qty` * `tabItem Price`.`price_list_rate` AS material_cost
            FROM `tabMaterial Log Entry`
            INNER JOIN `tabActivity Planning` ON `tabMaterial Log Entry`.`activity` = `tabActivity Planning`.`name`
            INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
            INNER JOIN `tabItem Price` ON `tabItem Price`.`item_code` = `tabMaterial Log Entry`.`item`
            WHERE 
            `tabMaterial Log Entry`.`activity` = IFNULL(%(activity_planning)s,  `tabMaterial Log Entry`.`activity` LIKE '') 
            AND `tabMaterial Log`.`project` = IFNULL(%(project)s,  `tabMaterial Log`.`project` LIKE '') 
            AND IF(ISNULL(%(start_date)s), `tabMaterial Log`.`date`  LIKE '', `tabMaterial Log`.`date` BETWEEN %(start_date)s AND %(end_date)s)
            
            """, {"project": filters.project,  "material": material, "activity_planning": filters.activity_planning, "start_date": start_date, "end_date": end_date}, as_list=1)

        col = get_columnsa()
        data = add_total_row(col, data)
        return col, data

    else:
        data = frappe.db.sql("""
            SELECT `tabMaterial Log`.`project`,
            `tabMaterial Log Entry`.`activity` ,
            `tabItem Price`.`item_name`, 
            `tabMaterial Log Entry`.`qty`, 
            `tabItem Price`.`price_list_rate`, 
            `tabMaterial Log Entry`.`qty` * `tabItem Price`.`price_list_rate` AS material_cost
            FROM `tabMaterial Log Entry`
            INNER JOIN `tabActivity Planning` ON `tabMaterial Log Entry`.`activity` = `tabActivity Planning`.`name`
            INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
            INNER JOIN `tabItem Price` ON `tabItem Price`.`item_code` = `tabMaterial Log Entry`.`item`
            WHERE 
            `tabMaterial Log Entry`.`item`  like IFNULL(%(material)s,  `tabMaterial Log Entry`.`item` LIKE '') AND
            `tabMaterial Log Entry`.`activity` = IFNULL(%(activity_planning)s,  `tabMaterial Log`.`project` LIKE '') AND 
            `tabMaterial Log`.`project` = IFNULL(%(project)s,  `tabMaterial Log`.`project` LIKE '') AND 
            IF(ISNULL(%(start_date)s), `tabMaterial Log`.`date`  LIKE '', `tabMaterial Log`.`date` BETWEEN %(start_date)s AND %(end_date)s)
            
            """, {"project": filters.project, "material": material, "activity_planning": filters.activity_planning, "start_date": filters.start_date, "end_date": filters.end_date}, as_list=1)

        col = get_columnsb()
        data = add_total_row(col, data)
        return col, data


def get_columnsa():
    columns = [
        _("Activity      ") + ":Link/Activity Planning:150",
        _("Type      ") + ":Link/Item:150",
        _("Unit       ") + ":Data:100",
        _("Qty       ") + ":Data:150",
        _("Cost       ") + ":Currency:150",
    ]

    return columns


def get_columnsb():
    columns = [
        _("Project      ") + ":Link/Construction Project:150",
        _("Activity      ") + ":Link/Activity Planning:150",
        _("Type      ") + ":Data:150",
        _("Qty       ") + ":Data:150",
        _("Rate       ") + ":Data:120",
        _("Cost       ") + ":Currency:150",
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
