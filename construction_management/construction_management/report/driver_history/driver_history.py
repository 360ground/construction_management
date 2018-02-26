# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	columns = ["Driver", "Project", "Date", "Status"]
	data = frappe.db.sql("""
		SELECT driver,project, date, status  FROM `tabEquipment Movement`
			where status = IFNULL(%(status)s, status LIKE '') AND
				  project = IFNULL(%(project)s, project LIKE '') AND
				  date >= IFNULL(%(date)s, date LIKE '')
	""", {"project":filters.project, "status": filters.status, "date": filters.date})
	return columns, data
