# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe
import os, json

from frappe import _
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations
import frappe.desk.reportview
from frappe.permissions import get_role_permissions

def execute(filters=None):
	columns = ["Driver", "Project", "Date", "Status"]
	data = frappe.db.sql("""
		SELECT driver,project, date, status  FROM `tabEquipment Movement`
			where status = IFNULL(%(status)s, status LIKE '') AND
				  project = IFNULL(%(project)s, project LIKE '') AND
				  date >= IFNULL(%(date)s, date LIKE '')
	""", {"project":filters.project, "status": filters.status, "date": filters.date}, as_list=1)
	
	data = add_total_row(columns, data)
	return columns, data

	
def add_total_row(columns, result):
	total_row = [""]*len(columns)
	for row in result:
		for i, col in enumerate(columns):
			if isinstance(row[i], long) or isinstance(row[i], float):
				total_row[i] = flt(total_row[i]) + flt(row[i])

	
	total_row[0] = "Total"

	result.append(total_row)
	return result

