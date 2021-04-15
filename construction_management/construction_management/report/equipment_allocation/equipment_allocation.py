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
		project as `prj`,
		equipment_type as `eq_type`,
		COUNT(DISTINCT `tabEquipment Profile`.`name` )
		FROM `tabEquipment Movement`
		INNER JOIN `tabEquipment Profile`
		ON `tabEquipment Profile`.`name` = `tabEquipment Movement`.`equipment_profile`
		WHERE project = IFNULL(%(project)s, project LIKE '') AND
			  equipment_type = IFNULL(%(equipment_type)s, equipment_type LIKE '')
		GROUP BY project, equipment_type  
			  """, {"project": filters.project, "equipment_type": filters.equipment_type}, as_list=1)
    return columns, data


def get_columns():
    columns = [
        _("Project          ") + ":Link/Construction Project:150",
        _("Equipment Type       ") + ":Data:150",
        _("Qty   ") + ":Int:150"
    ]
    return columns



