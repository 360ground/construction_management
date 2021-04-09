# -*- coding: utf-8 -*-
# Copyright (c) 2018, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe import _,msgprint
from frappe.model.document import Document
import json
class MaterialLog(Document):
	def run_before_save_methods(self):
		deductables = {}
		material_log = self.get_value("materials")
		fuel_log = self.get_value("fuel_log_table")
		frappe.throw(json.dumps([material_log,fuel_log]))

