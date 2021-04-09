# -*- coding: utf-8 -*-
# Copyright (c) 2018, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe import _,msgprint
from frappe.model.document import Document

class MaterialLog(Document):
	def run_post_save_methods(self):
		deductables = {}
		self.