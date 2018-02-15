# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	columns = ["Driver", "Project", "Date", "Status"]
	data = frappe.db.sql("""
		SELECT driver,project, start_date, status  FROM `tabEquipment Movement`
	""")
	return columns, data
