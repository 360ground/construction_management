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
    columns = get_columns()
    data = frappe.db.sql("""
        SELECT 
        `tabHR Log`.`project`,
        `tabHR Log Entry`.`activity`,
        `tabHR Log`.`date`,
        `tabHR Log Entry`.`role`,
        `tabHR Log Entry`.`qty` 
        FROM `tabHR Log` 
        INNER JOIN `tabHR Log Entry`  ON  `tabHR Log`.`name` = `tabHR Log Entry`.`parent`
        WHERE
        IF(%(project)s IS NULL, `tabHR Log`.`project` LIKE "%%" ,`tabHR Log`.`project` = %(project)s)
        AND 
        IF(%(activity)s IS NULL, `tabHR Log Entry`.`activity` LIKE "%%" ,`tabHR Log Entry`.`activity` = %(activity)s)
        AND
        IF(ISNULL(%(start_date)s) OR ISNULL(%(end_date)s), `tabHR Log`.`date`  LIKE "%%", `tabHR Log`.`date` BETWEEN  %(start_date)s AND %(end_date)s)
    """, {"project": filters.project, "start_date": filters.start_date, "end_date": filters.end_date,
          "activity": filters.activity}, as_list=1)

    # data = add_total_row(columns, data)  activity = IFNULL(%(activity)s, activity LIKE'') AND    , "activity": filters.activity,
    return columns, data


def get_columns():
    columns = [
        _("Project          ") + ":Link/Construction Project:150",
        _("Activity Planning       ") + ":Link/Activity Planning:150",
        _("Date       ") + ":Date" + ":150",
        _("Role       ") + ":Link/Role:150",
        _("Qty      ") + ":Data" + ":150"
    ]

    return columns


def add_total_row(columns, result):
    total_row = [""] * len(columns)
    for row in result:
        for i, col in enumerate(columns):
            if isinstance(row[i], int) or isinstance(row[i], float):
                total_row[i] = flt(total_row[i]) + flt(row[i])

    total_row[0] = "<b>Total</b>"
    if len(result) > 0:
        result.append(total_row)
    return result
