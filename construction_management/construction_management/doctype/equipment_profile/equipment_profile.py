# -*- coding: utf-8 -*-
# Copyright (c) 2018, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.model.document import Document

class EquipmentProfile(Document):

	def get_all_equipment_log(self, plate):
		allEntries = []
		entries = frappe.db.get_all('Equipment Log')
		plate = plate + ""
		for d in entries:
			temp = frappe.db.sql("""select name from `tabEquipment Log` where equipment = %(plate)s""",{"plate": plate},as_dict=1)
			if temp:
				# If the task had a timesheet detail associated with it, append it to the array
				allEntries.append(temp)

		return allEntries
	


# @frappe.whitelist()
# def get_all_equipment_log():
#
# 	return "works"
