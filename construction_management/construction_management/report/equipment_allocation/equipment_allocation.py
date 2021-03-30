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
    # columns = ["Project","Equipment Type", "Plate", "Owner", "Maintenance Type"]
    columns = get_columns()
    data = frappe.db.sql("""
		SELECT
		project,
		equipment_type,
		`tabEquipment Profile`.`name`,
		`tabEquipment Profile`.`owner`,
		`tabRepair Request`.`maintenance_type`
		FROM `tabEquipment Movement`

		LEFT JOIN `tabEquipment Profile`
		ON `tabEquipment Profile`.`name` = `tabEquipment Movement`.`equipment_profile`
		LEFT JOIN `tabRepair Request`
		ON `tabRepair Request`.`equipment_profile` = `tabEquipment Movement`.`equipment_profile`
		AND `tabRepair Request`.`document_status` != 'repaired'
		WHERE project = IFNULL(%(project)s, project LIKE '') AND
			  equipment_type = IFNULL(%(equipment_type)s, equipment_type LIKE '')""", {"project": filters.project, "equipment_type": filters.equipment_type}, as_list=1)

    data = add_total_row(columns, data)
    return columns, data


def get_columns():
    columns = [
        _("Project          ") + ":Link/Construction Project:150",
        _("Equipment Type       ") + ":Data:150",
        _("Plate       ") + ":Link/Equipment Profile:150",
        _("Owner      ") + ":Data" + ":150",
        _("Maintenance Type      ") + ":Data" + ":150"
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
